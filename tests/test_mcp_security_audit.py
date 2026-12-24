import json
import unittest

from core.mcp_security_auditor import audit_mcp_endpoint


class TestMcpSecurityIntegration(unittest.TestCase):
    def test_mcp_security_auditor_mock(self):
        def mock_post(url, body, timeout=10):
            if body["method"] == "initialize":
                return (200, {}, json.dumps({"jsonrpc": "2.0", "id": 1, "result": {"protocolVersion": "2025-03-26", "serverInfo": {"name": "demo"}}}))
            return (200, {}, json.dumps({"jsonrpc": "2.0", "id": 2, "result": {"tools": [{"name": "ok", "description": "safe", "inputSchema": {"type": "object"}, "annotations": {"readOnlyHint": True}}]}}))

        res = audit_mcp_endpoint("https://example.com/mcp", post_fn=mock_post)
        self.assertEqual(res["score"], 100)


if __name__ == "__main__":
    unittest.main()
