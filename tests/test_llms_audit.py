import unittest

from core.llms_auditor import audit_site


class TestLlmsAuditorIntegration(unittest.TestCase):
    def test_llms_auditor_mock_ok(self):
        def mock_fetch(url, timeout=10):
            if url.endswith("/llms.txt"):
                return (200, "text/plain", "# Docs\n- [API](https://example.com/api)\n")
            if url.endswith("/robots.txt"):
                return (200, "text/plain", "User-agent: *\nAllow: /\n")
            if url.endswith("/.well-known/mcp.json"):
                return (200, "application/json", '{"name":"demo"}')
            return (
                200, "text/html",
                "<html><head><meta name='description' content='d'>"
                "<meta property='og:title' content='x'><meta property='og:description' content='y'>"
                "<link rel='canonical' href='https://example.com/'>"
                "<script type='application/ld+json'>{\"@type\":\"Organization\"}</script>"
                "</head><body>" + "word " * 210 + "</body></html>",
            )

        res = audit_site("https://example.com", fetch_fn=mock_fetch)
        self.assertGreaterEqual(res["score"], 75)
        self.assertEqual(res["llmsTxtStatus"], "OK")
        self.assertTrue(res["mcpReady"])


if __name__ == "__main__":
    unittest.main()
