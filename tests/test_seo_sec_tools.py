"""Unit tests for JSON-LD schema, robots.txt/sitemap, and HTTP security headers auditors."""

from __future__ import annotations

import unittest

from core.headers_auditor import score_security_headers
from core.robots_auditor import parse_robots_txt, parse_sitemap_xml
from core.schema_auditor import analyze_schema_html


class TestSeoSecAuditors(unittest.TestCase):
    def test_schema_valid_and_missing(self) -> None:
        good_html = """
        <html><head>
          <title>Demo Tool</title>
          <meta name="description" content="Helpful tool" />
          <meta property="og:title" content="Demo Tool" />
          <meta property="og:description" content="Helpful tool" />
          <meta property="og:image" content="https://example.com/img.png" />
          <meta name="twitter:card" content="summary_large_image" />
          <link rel="canonical" href="https://example.com/" />
          <script type="application/ld+json">
          {"@context":"https://schema.org","@type":"SoftwareApplication","name":"Demo","applicationCategory":"DeveloperApplication"}
          </script>
        </head><body></body></html>
        """
        r = analyze_schema_html("https://example.com/", good_html)
        self.assertEqual(r["score"], 100)
        self.assertEqual(r["grade"], "A")
        self.assertIn("SoftwareApplication", r["schemaTypes"])

        bad_html = '<script type="application/ld+json">{bad json</script>'
        r2 = analyze_schema_html("https://example.com/", bad_html)
        self.assertEqual(r2["jsonldInvalidBlocks"], 1)
        self.assertLess(r2["score"], 30)

    def test_robots_matrix_and_sitemap(self) -> None:
        robots = """
        User-agent: *
        Allow: /
        User-agent: GPTBot
        Disallow: /
        Sitemap: https://example.com/sitemap.xml
        """
        rp = parse_robots_txt(robots)
        self.assertEqual(rp["aiCrawlerMatrix"]["GPTBot"], "disallowed")
        self.assertEqual(rp["aiCrawlerMatrix"]["ClaudeBot"], "allowed")
        self.assertEqual(rp["sitemaps"], ["https://example.com/sitemap.xml"])

        xml = '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>https://example.com/a</loc></url></urlset>'
        sp = parse_sitemap_xml(xml)
        self.assertTrue(sp["validXml"])
        self.assertEqual(sp["urlCount"], 1)

    def test_security_headers_scoring(self) -> None:
        strong = {
            "Strict-Transport-Security": "max-age=31536000",
            "Content-Security-Policy": "default-src 'self'",
            "X-Content-Type-Options": "nosniff",
            "X-Frame-Options": "DENY",
            "Referrer-Policy": "strict-origin-when-cross-origin",
            "Permissions-Policy": "camera=()",
        }
        r = score_security_headers("https://example.com", 200, strong)
        self.assertEqual(r["score"], 100)
        self.assertEqual(r["grade"], "A")

        weak = {"Access-Control-Allow-Origin": "*", "Access-Control-Allow-Credentials": "true"}
        r2 = score_security_headers("http://example.com", 200, weak, ["sid=1"])
        self.assertEqual(r2["grade"], "F")
        self.assertTrue(any("CORS" in i for i in r2["issues"]))


if __name__ == "__main__":
    unittest.main()
