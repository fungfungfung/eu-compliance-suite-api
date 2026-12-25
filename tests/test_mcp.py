"""Unit tests for the Streamable HTTP MCP JSON-RPC 2.0 handler."""

from __future__ import annotations

import asyncio
import json
import unittest

from core.mcp_handler import check_mcp_rate_limit, handle_mcp_request


class TestMcpHandler(unittest.TestCase):
    def test_initialize_and_tools_list(self) -> None:
        init_res = asyncio.run(
            handle_mcp_request(
                {
                    "jsonrpc": "2.0",
                    "id": 1,
                    "method": "initialize",
                    "params": {"protocolVersion": "2025-03-26"},
                }
            )
        )
        self.assertIsNotNone(init_res)
        self.assertEqual(init_res["result"]["protocolVersion"], "2025-03-26")
        self.assertEqual(init_res["result"]["serverInfo"]["name"], "eu-2026-digital-compliance-mcp")

        notif_res = asyncio.run(
            handle_mcp_request({"jsonrpc": "2.0", "method": "notifications/initialized"})
        )
        self.assertIsNone(notif_res)

        list_res = asyncio.run(
            handle_mcp_request({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
        )
        tool_names = [t["name"] for t in list_res["result"]["tools"]]
        self.assertEqual(
            tool_names,
            [
                "audit_eu_ai_act",
                "audit_eu_greenwashing",
                "audit_eu_compliance_full",
                "audit_jsonld_schema",
                "audit_robots_sitemap",
                "audit_security_headers",
                "audit_openapi_spec",
                "audit_wcag_a11y",
                "audit_website_full_report",
                "generate_llms_txt",
                "audit_backtest_realism",
            ],
        )

    def test_tools_call_full_audit_inline_html(self) -> None:
        html = """
        <html>
          <head><script src="https://www.chatbase.co/embed.min.js"></script></head>
          <body>
            <h1>100% Carbon Neutral Eco-Friendly Store</h1>
            <p>All shipping is climate neutral via tree planting carbon offsets.</p>
          </body>
        </html>
        """
        res = asyncio.run(
            handle_mcp_request(
                {
                    "jsonrpc": "2.0",
                    "id": 3,
                    "method": "tools/call",
                    "params": {
                        "name": "audit_eu_compliance_full",
                        "arguments": {"url": "https://demo.example.eu", "html": html},
                    },
                }
            )
        )
        self.assertFalse(res["result"]["isError"])
        payload = json.loads(res["result"]["content"][0]["text"])
        self.assertIn("upgrade_options", payload)
        self.assertLess(payload["overall_compliance_score"], 60)
        self.assertEqual(payload["ai_act_article50"]["ai_chatbots_detected"], ["Chatbase AI Chatbot"])
        self.assertTrue(payload["empco_anti_greenwashing"]["offset_neutrality_risk"])

    def test_unknown_method_and_rate_limit(self) -> None:
        err = asyncio.run(
            handle_mcp_request({"jsonrpc": "2.0", "id": 9, "method": "nonexistent/method"})
        )
        self.assertEqual(err["error"]["code"], -32601)

        key = "test-client-limit-key"
        self.assertTrue(check_mcp_rate_limit(key, limit_per_hour=2))
        self.assertTrue(check_mcp_rate_limit(key, limit_per_hour=2))
        self.assertFalse(check_mcp_rate_limit(key, limit_per_hour=2))


if __name__ == "__main__":
    unittest.main()
