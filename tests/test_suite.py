"""Unit tests for the unified EU 2026 Digital Compliance Suite API core & security guards."""

from __future__ import annotations

import os
import unittest
from unittest.mock import patch

from core.security import validate_public_url, verify_rapidapi_secret
from core.suite import audit_full_suite_html


class TestComplianceSuiteAndSecurity(unittest.TestCase):
    def test_ssrf_blocks_private_and_metadata_urls(self) -> None:
        blocked = [
            "http://localhost:8000/admin",
            "http://127.0.0.1/secret",
            "http://169.254.169.254/latest/meta-data/",
            "http://10.0.0.1/internal",
            "http://192.168.1.1/",
            "ftp://example.com/file",
            "http://metadata.google.internal/",
        ]
        for url in blocked:
            ok, _ = validate_public_url(url, resolve_dns=False)
            self.assertFalse(ok, f"Expected SSRF block for {url}")

        ok_pub, _ = validate_public_url("https://example.com/products", resolve_dns=False)
        self.assertTrue(ok_pub)

    def test_rapidapi_proxy_secret_verification(self) -> None:
        with patch.dict(os.environ, {}, clear=True):
            self.assertTrue(verify_rapidapi_secret(None))

        with patch.dict(os.environ, {"RAPIDAPI_PROXY_SECRET": "super-secret-token"}, clear=True):
            self.assertFalse(verify_rapidapi_secret(None))
            self.assertFalse(verify_rapidapi_secret("wrong-token"))
            self.assertTrue(verify_rapidapi_secret("super-secret-token"))

    def test_full_suite_dual_audit_catches_both_regulations(self) -> None:
        html = """
        <html>
          <head><script src="https://www.chatbase.co/embed.min.js"></script></head>
          <body>
            <h1>Eco-Friendly Smart Store</h1>
            <p>All orders are 100% carbon neutral thanks to carbon offsets and tree planting!</p>
            <p>Need help? Open the chat icon below.</p>
          </body>
        </html>
        """
        report = audit_full_suite_html("https://dual-risk.example.eu", html)
        self.assertEqual(report["status"], "ok")
        self.assertLess(report["overall_compliance_score"], 60)
        self.assertIn(report["overall_grade"], ("D", "F"))
        self.assertGreaterEqual(report["total_actionable_issues"], 3)
        self.assertGreaterEqual(len(report["critical_flags"]), 2)
        self.assertEqual(report["ai_act_article50"]["ai_chatbots_detected"], ["Chatbase AI Chatbot"])
        self.assertTrue(report["empco_anti_greenwashing"]["offset_neutrality_risk"])

    def test_full_suite_clean_website_scores_100(self) -> None:
        html = """
        <html><body>
          <h1>Vienna Artisan Watchmaker</h1>
          <p>Mechanical wristwatches assembled by hand in Vienna since 1984. Two-year warranty.</p>
        </body></html>
        """
        report = audit_full_suite_html("https://watches.example.at", html)
        self.assertEqual(report["overall_compliance_score"], 100)
        self.assertEqual(report["overall_grade"], "A")
        self.assertEqual(report["total_actionable_issues"], 0)
        self.assertEqual(report["critical_flags"], [])


if __name__ == "__main__":
    unittest.main()
