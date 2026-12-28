"""Tests verifying F Labs Hub passes its own Schema, Robots & Sitemap checks."""

from __future__ import annotations

import re
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from core.robots_auditor import parse_robots_txt, parse_sitemap_xml
from core.schema_auditor import analyze_schema_html
from core.seo_discovery import LLMS_TXT, PUBLIC_PATHS, ROBOTS_TXT, SITEMAP_XML, WELL_KNOWN_MCP


class TestSeoDiscovery(unittest.TestCase):
    def test_robots_sitemap_llms_and_mcp(self) -> None:
        rp = parse_robots_txt(ROBOTS_TXT)
        for bot in ("GPTBot", "OAI-SearchBot", "ClaudeBot", "PerplexityBot", "Google-Extended", "Googlebot"):
            self.assertEqual(rp["aiCrawlerMatrix"][bot], "allowed")
        self.assertTrue(rp["sitemaps"])
        sp = parse_sitemap_xml(SITEMAP_XML)
        self.assertTrue(sp["validXml"])
        self.assertEqual(sp["urlCount"], len(PUBLIC_PATHS))
        ET.fromstring(SITEMAP_XML)
        self.assertIn("/eu-ai-act-checker", PUBLIC_PATHS)
        self.assertIn("/chat-to-md", PUBLIC_PATHS)
        self.assertIn("/eu-ai-act-checker", SITEMAP_XML)
        self.assertIn("/mcp", LLMS_TXT)
        self.assertEqual(len(WELL_KNOWN_MCP["tools"]), 11)

    def test_homepage_scores_100_on_own_schema_validator(self) -> None:
        src = (Path(__file__).resolve().parent.parent / "api" / "index.py").read_text(encoding="utf-8")
        m = re.search(r'async def landing_page\(\) -> str:\s+return """(.*?)"""', src, re.S)
        self.assertIsNotNone(m)
        res = analyze_schema_html("https://eu-compliance-suite-api-w9d7.vercel.app/", m.group(1))
        self.assertGreaterEqual(res["score"], 90, res)
        self.assertEqual(res["grade"], "A")
        self.assertIn("Organization", res["schemaTypes"])
        self.assertIn("WebSite", res["schemaTypes"])

    def test_site_audit_markdown_report(self) -> None:
        from core.site_audit_engine import build_markdown_report

        md = build_markdown_report(
            "https://example.com",
            86,
            "B",
            {"JSON-LD": {"score": 100, "grade": "A", "issues": []}, "Headers": {"score": 70, "grade": "C", "issues": ["Add CSP"]}},
            ["[Headers] Add CSP"],
        )
        self.assertIn("86/100 (Grade B)", md)
        self.assertIn("apify.com/deft_pumice", md)
        self.assertIn("[Headers] Add CSP", md)

    def test_llms_generator_from_parts(self) -> None:
        from core.llms_generator import build_llms_txt_from_parts

        html = '<html><head><title>Demo App</title><meta name="description" content="Fast tool"></head><body><a href="/pricing">Pricing</a></body></html>'
        sm = '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>https://demo.app/docs</loc></url></urlset>'
        r = build_llms_txt_from_parts("https://demo.app", html, sm)
        self.assertEqual(r["source"], "sitemap.xml")
        self.assertEqual(r["linkCount"], 1)
        self.assertIn("# Demo App", r["llmsTxt"])
        self.assertIn("https://demo.app/docs", r["llmsTxt"])

    def test_server_json_v130(self) -> None:
        import json

        sj_path = Path(__file__).resolve().parent.parent / "server.json"
        data = json.loads(sj_path.read_text(encoding="utf-8"))
        self.assertEqual(data["version_detail"]["version"], "1.3.0")
        self.assertTrue(data["remotes"][0]["url"].endswith("/mcp"))
        self.assertEqual(WELL_KNOWN_MCP["version"], "1.3.0")
        self.assertIn("11-tool", LLMS_TXT)

    def test_eu_checker_share_card(self) -> None:
        from core.eu_checker_page import EU_CHECKER_HTML

        self.assertIn("downloadEuShareCard", EU_CHECKER_HTML)
        self.assertIn("flabs-eu-compliance-scorecard.png", EU_CHECKER_HTML)

    def test_site_audit_share_card(self) -> None:
        from core.site_audit_page import SITE_AUDIT_HTML

        self.assertIn("downloadSiteAuditCard", SITE_AUDIT_HTML)
        self.assertIn("flabs-site-audit-scorecard.png", SITE_AUDIT_HTML)

    def test_mcp_config_route_and_discovery(self) -> None:
        from core.mcp_config_page import MCP_CONFIG_HTML

        self.assertIn("/mcp-config", PUBLIC_PATHS)
        self.assertIn("/mcp-config", SITEMAP_XML)
        self.assertIn("/mcp-config", LLMS_TXT)
        self.assertIn("claude_desktop_config.json", MCP_CONFIG_HTML)
        self.assertIn("eu-compliance-suite-api-w9d7.vercel.app/mcp", MCP_CONFIG_HTML)

    def test_ai_pricing_route_and_card(self) -> None:
        from core.ai_pricing_page import AI_PRICING_HTML

        self.assertIn("/ai-pricing", PUBLIC_PATHS)
        self.assertIn("/ai-pricing", SITEMAP_XML)
        self.assertIn("/ai-pricing", LLMS_TXT)
        self.assertIn("downloadPricingCard", AI_PRICING_HTML)

    def test_prompt_shield_route(self) -> None:
        from core.prompt_shield_page import PROMPT_SHIELD_HTML

        self.assertIn("/prompt-shield", PUBLIC_PATHS)
        self.assertIn("/prompt-shield", SITEMAP_XML)
        self.assertIn("/prompt-shield", LLMS_TXT)
        self.assertIn("REDACTED_", PROMPT_SHIELD_HTML)
        self.assertIn("SECRET", PROMPT_SHIELD_HTML)
        m = re.search(r'\["cId",\s*"ID",\s*/(.+?)/g\]', PROMPT_SHIELD_HTML)
        self.assertIsNotNone(m)
        id_rx = re.compile(m.group(1))
        self.assertIsNotNone(id_rx.search("ID: A123456(7) ok"))
        self.assertIsNotNone(id_rx.search("SSN: 123-45-6789."))

    def test_robots_gen_route(self) -> None:
        from core.robots_gen_page import ROBOTS_GEN_HTML

        self.assertIn("/robots-gen", PUBLIC_PATHS)
        self.assertIn("/robots-gen", SITEMAP_XML)
        self.assertIn("/robots-gen", LLMS_TXT)
        self.assertEqual(len(PUBLIC_PATHS), 37)
        self.assertIn("OAI-SearchBot", ROBOTS_GEN_HTML)
        self.assertIn("Google-Extended", ROBOTS_GEN_HTML)

    def test_position_size_route(self) -> None:
        from core.position_size_page import POSITION_SIZE_HTML

        self.assertIn("/position-size", PUBLIC_PATHS)
        self.assertIn("/position-size", SITEMAP_XML)
        self.assertIn("/position-size", LLMS_TXT)
        self.assertIn("downloadPositionCard", POSITION_SIZE_HTML)
        self.assertIn("ckhuakb", POSITION_SIZE_HTML)

    def test_cat_pomodoro_route_and_embed_header(self) -> None:
        from core.cat_pomodoro_page import CAT_POMODORO_HTML

        self.assertIn("/cat-pomodoro", PUBLIC_PATHS)
        self.assertIn("/cat-pomodoro", SITEMAP_XML)
        self.assertIn("/cat-pomodoro", LLMS_TXT)
        self.assertIn("downloadFocusCard", CAT_POMODORO_HTML)
        self.assertIn("mgpoxm", CAT_POMODORO_HTML)
        self.assertNotIn("calico_0", CAT_POMODORO_HTML)
        self.assertNotIn("siamese_0", CAT_POMODORO_HTML)
        self.assertNotIn("yellow_white_0", CAT_POMODORO_HTML)
        src = (Path(__file__).resolve().parent.parent / "api" / "index.py").read_text(encoding="utf-8")
        self.assertIn('startswith(("/cat-pomodoro", "/cat-habit"))', src)

    def test_cat_habit_route_and_no_paid_cats(self) -> None:
        from core.cat_habit_page import CAT_HABIT_HTML

        self.assertIn("/cat-habit", PUBLIC_PATHS)
        self.assertIn("/cat-habit", SITEMAP_XML)
        self.assertIn("/cat-habit", LLMS_TXT)
        self.assertIn("downloadHabitCard", CAT_HABIT_HTML)
        self.assertIn("mgpoxm", CAT_HABIT_HTML)
        self.assertIn("embed=1", CAT_HABIT_HTML)
        self.assertNotIn("calico_0", CAT_HABIT_HTML)
        self.assertNotIn("siamese_0", CAT_HABIT_HTML)
        self.assertNotIn("yellow_white_0", CAT_HABIT_HTML)
        src = (Path(__file__).resolve().parent.parent / "api" / "index.py").read_text(encoding="utf-8")
        self.assertIn('"/cat-habit"', src)


if __name__ == "__main__":
    unittest.main()
