"""Lightweight Model Context Protocol (MCP) JSON-RPC 2.0 handler for Streamable HTTP.

Implements standard MCP lifecycle & tool methods:
  - initialize
  - notifications/initialized
  - ping
  - tools/list
  - tools/call

Zero extra runtime dependencies; directly reuses the core EU 2026 compliance engines.
"""

from __future__ import annotations

import json
import time
from collections import deque
from typing import Any, Awaitable, Callable

from .suite import audit_ai_act_html, audit_empco_html, audit_full_suite_html
from .schema_auditor import audit_schema_url
from .robots_auditor import audit_robots_and_sitemap
from .headers_auditor import audit_headers_url
from .openapi_auditor import audit_openapi_url
from .a11y_auditor import audit_a11y_url
from .site_audit_engine import run_site_audit_5in1
from .llms_generator import generate_llms_txt
from .backtest_auditor import audit_backtest_csv

SUPPORTED_PROTOCOL_VERSIONS = ("2025-03-26", "2024-11-05")
SERVER_INFO = {
    "name": "eu-2026-digital-compliance-mcp",
    "version": "1.1.0",
}

UPGRADE_OPTIONS = {
    "bulk_and_scheduled_audits_apify": "https://apify.com/deft_pumice",
    "ai_act_actor": "https://apify.com/deft_pumice/eu-ai-act-article50-auditor",
    "greenwashing_actor": "https://apify.com/deft_pumice/eu-empco-greenwashing-auditor",
    "production_rest_api_rapidapi": "https://rapidapi.com/fungfungfung/api/eu-ai-act-and-anti-greenwashing-compliance-api",
}

MCP_TOOLS: list[dict[str, Any]] = [
    {
        "name": "audit_eu_ai_act",
        "annotations": {"readOnlyHint": True, "destructiveHint": False, "openWorldHint": True},
        "description": (
            "Audit a website URL or raw HTML snippet for EU AI Act Article 50 transparency compliance "
            "(enforced Aug 2, 2026; fines up to EUR 15M or 3% turnover). Detects 20+ AI chatbot SDKs, "
            "upfront multilingual disclosures, Privacy Policy Fallacy, Synthesia/HeyGen/D-ID synthetic "
            "avatars, C2PA/IPTC markings, and emotion/biometric scripts."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "url": {
                    "type": "string",
                    "description": "Public website URL to audit (e.g., https://example.com).",
                },
                "html": {
                    "type": "string",
                    "description": "Optional raw HTML string to audit directly without remote fetching.",
                },
                "check_linked_pages": {
                    "type": "boolean",
                    "description": "Also inspect linked Privacy/AI Policy pages for the Privacy Policy Fallacy.",
                    "default": True,
                },
            },
        },
    },
    {
        "name": "audit_eu_greenwashing",
        "annotations": {"readOnlyHint": True, "destructiveHint": False, "openWorldHint": True},
        "description": (
            "Audit a website or e-commerce product page for EU Anti-Greenwashing compliance under "
            "EmpCo / ECGT Directive (EU) 2024/825 (enforced Sept 27, 2026; fines at least 4% turnover). "
            "Flags blacklisted offset-based 'carbon neutral' claims, generic eco claims without recognized "
            "certifications (EU Ecolabel, Blue Angel, GOTS, FSC), self-created eco badges, and unverified net-zero pledges."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "url": {
                    "type": "string",
                    "description": "Public website or product page URL to audit (e.g., https://example.com).",
                },
                "html": {
                    "type": "string",
                    "description": "Optional raw HTML string to audit directly without remote fetching.",
                },
                "check_linked_pages": {
                    "type": "boolean",
                    "description": "Also inspect linked Sustainability/ESG pages for recognized certifications.",
                    "default": True,
                },
            },
        },
    },
    {
        "name": "audit_eu_compliance_full",
        "annotations": {"readOnlyHint": True, "destructiveHint": False, "openWorldHint": True},
        "description": (
            "Run BOTH EU AI Act Article 50 and EU EmpCo Anti-Greenwashing audits in a single pass. "
            "Returns a combined 0-100 compliance score, overall grade (A-F), critical risk flags, "
            "and actionable remediation guidance."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "url": {
                    "type": "string",
                    "description": "Public website URL to audit (e.g., https://example.com).",
                },
                "html": {
                    "type": "string",
                    "description": "Optional raw HTML string to audit directly without remote fetching.",
                },
                "check_linked_pages": {
                    "type": "boolean",
                    "description": "Inspect linked Privacy Policy and Sustainability/ESG pages.",
                    "default": True,
                },
            },
        },
    },
    {
        "name": "audit_jsonld_schema",
        "annotations": {"readOnlyHint": True, "destructiveHint": False, "openWorldHint": True},
        "description": (
            "Validate application/ld+json structured data, Google Rich Results fields "
            "(Article, Product, FAQPage, Organization, SoftwareApplication), OpenGraph, Twitter Card, "
            "and canonical tags for any public URL."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "url": {"type": "string", "description": "Public URL to validate JSON-LD schema on."},
            },
            "required": ["url"],
        },
    },
    {
        "name": "audit_robots_sitemap",
        "annotations": {"readOnlyHint": True, "destructiveHint": False, "openWorldHint": True},
        "description": (
            "Audit /robots.txt AI Crawler Matrix (GPTBot, OAI-SearchBot, ClaudeBot, PerplexityBot, "
            "Google-Extended, Googlebot) and validate sitemap.xml plus sample URL HTTP health."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "url": {"type": "string", "description": "Public origin or page URL to check robots.txt & sitemap."},
            },
            "required": ["url"],
        },
    },
    {
        "name": "audit_security_headers",
        "annotations": {"readOnlyHint": True, "destructiveHint": False, "openWorldHint": True},
        "description": (
            "Passive defensive audit of HTTP security response headers (HSTS, CSP, X-Content-Type-Options, "
            "X-Frame-Options, Referrer-Policy, Permissions-Policy, CORS, Set-Cookie flags) with Nginx/Vercel fixes."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "url": {"type": "string", "description": "Public URL to inspect HTTP security headers on."},
            },
            "required": ["url"],
        },
    },
    {
        "name": "audit_openapi_spec",
        "annotations": {"readOnlyHint": True, "destructiveHint": False, "openWorldHint": True},
        "description": (
            "Lint an OpenAPI 3.x / Swagger 2.0 JSON spec for missing descriptions, operationIds, "
            "responses, and securitySchemes, and estimate LLM tool-calling token cost."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "url": {"type": "string", "description": "Public OpenAPI JSON URL or API origin."},
            },
            "required": ["url"],
        },
    },
    {
        "name": "audit_wcag_a11y",
        "annotations": {"readOnlyHint": True, "destructiveHint": False, "openWorldHint": True},
        "description": (
            "Static HTML WCAG accessibility quick audit checking img alt, html lang, heading skips, "
            "unlabeled inputs, empty links/buttons, and main landmarks."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "url": {"type": "string", "description": "Public page URL to run WCAG quick checks on."},
            },
            "required": ["url"],
        },
    },
    {
        "name": "audit_website_full_report",
        "annotations": {"readOnlyHint": True, "destructiveHint": False, "openWorldHint": True},
        "description": (
            "5-in-1 website audit combining JSON-LD/OG SEO, AI Crawler robots.txt & sitemap, "
            "HTTP security headers, WCAG quick a11y, and EU AI Act/EmpCo screening, returning "
            "overall 0-100 score and a client-ready Markdown report."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "url": {"type": "string", "description": "Public website URL to run 5-in-1 audit on."},
            },
            "required": ["url"],
        },
    },
    {
        "name": "generate_llms_txt",
        "annotations": {"readOnlyHint": True, "destructiveHint": False, "openWorldHint": True},
        "description": (
            "Generate an llmstxt.org-compliant /llms.txt Markdown file from a public website's "
            "homepage metadata and sitemap.xml (or navigation links fallback)."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "url": {"type": "string", "description": "Public website origin or URL to generate llms.txt for."},
            },
            "required": ["url"],
        },
    },
    {
        "name": "audit_backtest_realism",
        "annotations": {"readOnlyHint": True, "destructiveHint": False, "idempotentHint": True, "openWorldHint": False},
        "description": (
            "Audit a trading strategy backtest CSV of percentage trade returns for look-ahead/overfitting "
            "signatures, slippage/fee friction collapse (0% to 0.50% RT), small-sample bias, lucky outlier "
            "dependency, and drawdown ruin risk. Educational stress-test only."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "csv_text": {"type": "string", "description": "CSV or newline-separated trade return percentages (e.g., return_pct column)."},
                "initial_capital": {"type": "number", "description": "Starting equity in USD (default 6000).", "default": 6000},
                "monthly_withdrawal": {"type": "number", "description": "Optional withdrawal every 4 trades (default 0).", "default": 0},
            },
            "required": ["csv_text"],
        },
    },
]

# Simple in-memory per-IP sliding window rate limiter for free MCP traffic
_RATE_BUCKETS: dict[str, deque[float]] = {}
FREE_MCP_LIMIT_PER_HOUR = 30


def check_mcp_rate_limit(client_key: str, *, limit_per_hour: int = FREE_MCP_LIMIT_PER_HOUR) -> bool:
    """Return True if request is within free MCP rate limit, False if exceeded."""
    now = time.monotonic()
    cutoff = now - 3600.0
    bucket = _RATE_BUCKETS.setdefault(client_key, deque())
    while bucket and bucket[0] < cutoff:
        bucket.popleft()
    if len(bucket) >= limit_per_hour:
        return False
    bucket.append(now)
    return True


def _jsonrpc_ok(req_id: Any, result: dict[str, Any]) -> dict[str, Any]:
    return {"jsonrpc": "2.0", "id": req_id, "result": result}


def _jsonrpc_error(req_id: Any, code: int, message: str) -> dict[str, Any]:
    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": code, "message": message}}


FetchFn = Callable[
    [str, int, bool, bool],
    Awaitable[tuple[int, str, str, list[dict[str, str]], list[dict[str, str]]]],
]


async def handle_mcp_request(
    payload: dict[str, Any],
    *,
    fetch_fn: FetchFn | None = None,
) -> dict[str, Any] | None:
    """Process a single MCP JSON-RPC 2.0 request and return a response dict (or None for notifications)."""
    if not isinstance(payload, dict) or payload.get("jsonrpc") != "2.0":
        return _jsonrpc_error(None, -32600, "Invalid Request: expected JSON-RPC 2.0 object.")

    method = payload.get("method")
    req_id = payload.get("id")
    params = payload.get("params") or {}

    if not isinstance(method, str):
        return _jsonrpc_error(req_id, -32600, "Invalid Request: missing method string.")

    # Notifications do not expect a JSON-RPC response body
    if method.startswith("notifications/"):
        return None

    if method == "initialize":
        requested = params.get("protocolVersion") if isinstance(params, dict) else None
        negotiated = requested if requested in SUPPORTED_PROTOCOL_VERSIONS else SUPPORTED_PROTOCOL_VERSIONS[0]
        return _jsonrpc_ok(
            req_id,
            {
                "protocolVersion": negotiated,
                "capabilities": {"tools": {"listChanged": False}},
                "serverInfo": SERVER_INFO,
                "instructions": (
                    "F Labs EU 2026 Digital Compliance MCP Server. Use these tools to pre-screen websites "
                    "for EU AI Act Article 50 and EU EmpCo Anti-Greenwashing compliance."
                ),
            },
        )

    if method == "ping":
        return _jsonrpc_ok(req_id, {})

    if method == "tools/list":
        return _jsonrpc_ok(req_id, {"tools": MCP_TOOLS})

    if method == "tools/call":
        if not isinstance(params, dict):
            return _jsonrpc_error(req_id, -32602, "Invalid params for tools/call.")

        tool_name = params.get("name")
        arguments = params.get("arguments") or {}
        valid_tools = (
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
        )
        if tool_name not in valid_tools:
            return _jsonrpc_error(req_id, -32602, f"Unknown tool: {tool_name}")

        if not isinstance(arguments, dict):
            return _jsonrpc_error(req_id, -32602, "Tool arguments must be an object.")

        if tool_name == "audit_backtest_realism":
            csv_text = arguments.get("csv_text")
            if not isinstance(csv_text, str) or not csv_text.strip():
                return _jsonrpc_ok(req_id, {"isError": True, "content": [{"type": "text", "text": "Error: Provide 'csv_text'."}]})
            try:
                report = audit_backtest_csv(
                    csv_text,
                    initial_capital=float(arguments.get("initial_capital") or 6000.0),
                    monthly_withdrawal=float(arguments.get("monthly_withdrawal") or 0.0),
                )
                return _jsonrpc_ok(req_id, {"content": [{"type": "text", "text": json.dumps(report, ensure_ascii=False, indent=2)}], "structuredContent": report, "isError": False})
            except Exception as exc:
                return _jsonrpc_ok(req_id, {"isError": True, "content": [{"type": "text", "text": f"Backtest audit failed: {exc}"}]})

        if tool_name in ("audit_jsonld_schema", "audit_robots_sitemap", "audit_security_headers", "audit_openapi_spec", "audit_wcag_a11y", "audit_website_full_report", "generate_llms_txt"):
            target_url = arguments.get("url")
            if not isinstance(target_url, str) or not target_url.strip():
                return _jsonrpc_ok(req_id, {"isError": True, "content": [{"type": "text", "text": "Error: Provide 'url'."}]})
            try:
                from .security import validate_public_url
                norm = target_url.strip() if "://" in target_url else f"https://{target_url.strip()}"
                ok, reason = validate_public_url(norm, resolve_dns=True)
                if not ok:
                    return _jsonrpc_ok(req_id, {"isError": True, "content": [{"type": "text", "text": f"Invalid URL: {reason}"}]})
                if tool_name == "audit_jsonld_schema":
                    report = audit_schema_url(norm, timeout=8)
                elif tool_name == "audit_robots_sitemap":
                    report = audit_robots_and_sitemap(norm, timeout=8)
                elif tool_name == "audit_security_headers":
                    report = audit_headers_url(norm, timeout=8)
                elif tool_name == "audit_openapi_spec":
                    report = audit_openapi_url(norm, timeout=8)
                elif tool_name == "audit_website_full_report":
                    report = run_site_audit_5in1(norm, timeout=6)
                elif tool_name == "generate_llms_txt":
                    report = generate_llms_txt(norm, timeout=8)
                else:
                    report = audit_a11y_url(norm, timeout=8)
                report["upgrade_options"] = UPGRADE_OPTIONS
                return _jsonrpc_ok(req_id, {"content": [{"type": "text", "text": json.dumps(report, ensure_ascii=False, indent=2)}], "structuredContent": report, "isError": False})
            except Exception as exc:
                return _jsonrpc_ok(req_id, {"isError": True, "content": [{"type": "text", "text": f"Audit failed: {exc}"}]})

        url = arguments.get("url")
        html = arguments.get("html")
        check_linked = bool(arguments.get("check_linked_pages", True))

        if html is None and (not isinstance(url, str) or not url.strip()):
            return _jsonrpc_ok(
                req_id,
                {
                    "isError": True,
                    "content": [{"type": "text", "text": "Error: Provide either 'url' or 'html'."}],
                },
            )

        try:
            policy_pages: list[dict[str, str]] = []
            esg_pages: list[dict[str, str]] = []
            status_code = 200
            final_url = url or "inline://html"

            if html is None:
                if fetch_fn is None:
                    raise RuntimeError("Remote fetching is not configured.")
                need_policy = check_linked and tool_name in ("audit_eu_ai_act", "audit_eu_compliance_full")
                need_esg = check_linked and tool_name in ("audit_eu_greenwashing", "audit_eu_compliance_full")
                status_code, final_url, html, policy_pages, esg_pages = await fetch_fn(
                    str(url), 12, need_policy, need_esg
                )

            if tool_name == "audit_eu_ai_act":
                report = audit_ai_act_html(
                    final_url, html, http_status=status_code, policy_pages=policy_pages, compact_output=True
                )
            elif tool_name == "audit_eu_greenwashing":
                report = audit_empco_html(
                    final_url, html, http_status=status_code, sustainability_pages=esg_pages, compact_output=True
                )
            else:
                report = audit_full_suite_html(
                    final_url,
                    html,
                    http_status=status_code,
                    policy_pages=policy_pages,
                    sustainability_pages=esg_pages,
                    compact_output=True,
                )

            report["upgrade_options"] = UPGRADE_OPTIONS
            return _jsonrpc_ok(
                req_id,
                {
                    "content": [
                        {
                            "type": "text",
                            "text": json.dumps(report, ensure_ascii=False, indent=2),
                        }
                    ],
                    "structuredContent": report,
                    "isError": False,
                },
            )
        except Exception as exc:
            return _jsonrpc_ok(
                req_id,
                {
                    "isError": True,
                    "content": [{"type": "text", "text": f"Audit failed: {exc}"}],
                },
            )

    return _jsonrpc_error(req_id, -32601, f"Method not found: {method}")
