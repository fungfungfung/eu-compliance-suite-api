"""FastAPI entrypoint for Vercel Serverless + RapidAPI Hub deployment."""

from __future__ import annotations

from typing import Any
import json
from pathlib import Path

import httpx
from fastapi import Depends, FastAPI, Header, HTTPException, Request, Response
from fastapi.responses import HTMLResponse, JSONResponse, PlainTextResponse
from pydantic import BaseModel, Field

from core.cron_lab_page import CRON_LAB_HTML
from core.utm_builder_page import UTM_BUILDER_HTML
from core.json_format_page import JSON_FORMAT_HTML
from core.regex_lab_page import REGEX_LAB_HTML
from core.meta_preview_page import META_PREVIEW_HTML
from core.contrast_lab_page import CONTRAST_LAB_HTML
from core.jwt_decode_page import JWT_DECODE_HTML
from core.llms_generator import generate_llms_txt
from core.llms_gen_page import LLMS_GEN_HTML
from core.backtest_auditor import audit_backtest_csv
from core.backtest_audit_page import BACKTEST_AUDIT_HTML
from core.eu_checker_page import EU_CHECKER_HTML
from core.chat_to_md_page import CHAT_TO_MD_HTML
from core.mcp_config_page import MCP_CONFIG_HTML
from core.ai_pricing_page import AI_PRICING_HTML
from core.prompt_shield_page import PROMPT_SHIELD_HTML
from core.robots_gen_page import ROBOTS_GEN_HTML
from core.position_size_page import POSITION_SIZE_HTML
from core.cat_pomodoro_page import CAT_POMODORO_HTML
from core.cat_habit_page import CAT_HABIT_HTML
from core.hash_lab_page import HASH_LAB_HTML
from core.md_table_page import MD_TABLE_HTML
from core.seo_discovery import LLMS_TXT, ROBOTS_TXT, SITEMAP_XML, WELL_KNOWN_MCP
from core.helper_toolkit_page import HELPER_TOOLKIT_HTML
from core.ledgermint_page import LEDGERMINT_HTML
from core.llms_audit_page import LLMS_AUDIT_HTML
from core.llms_auditor import audit_site as audit_llms_site
from core.mcp_audit_page import MCP_AUDIT_HTML
from core.mcp_security_auditor import audit_mcp_endpoint
from core.mcp_handler import SERVER_INFO, check_mcp_rate_limit, handle_mcp_request
from core.parenting_guide_page import PARENTING_GUIDE_HTML
from core.polyquant_page import POLYQUANT_HTML
from core.pricing_diff_page import PRICING_DIFF_HTML
from core.pricing_extractor import extract_pricing
from core.schema_audit_page import SCHEMA_AUDIT_HTML
from core.schema_auditor import audit_schema_url
from core.robots_audit_page import ROBOTS_AUDIT_HTML
from core.robots_auditor import audit_robots_and_sitemap
from core.headers_audit_page import HEADERS_AUDIT_HTML
from core.headers_auditor import audit_headers_url
from core.openapi_audit_page import OPENAPI_AUDIT_HTML
from core.openapi_auditor import audit_openapi_url
from core.a11y_audit_page import A11Y_AUDIT_HTML
from core.a11y_auditor import audit_a11y_url
from core.site_audit_engine import run_site_audit_5in1
from core.site_audit_page import SITE_AUDIT_HTML
from core.security import validate_public_url, verify_rapidapi_secret
from core.stories_page import STORIES_HTML
from core.token_lab_page import TOKEN_LAB_HTML
from core.withdraw_sim_page import WITHDRAW_SIM_HTML
from core.suite import (
    audit_ai_act_html,
    audit_empco_html,
    audit_full_suite_html,
    discover_policy_links,
    discover_sustainability_links,
    normalize_url,
)

USER_AGENT = "Mozilla/5.0 (compatible; FLabs-EU-Compliance-API/1.0; +https://apify.com/deft_pumice)"

app = FastAPI(
    title="EU 2026 Digital Compliance Suite API (AI Act Art. 50 + EmpCo Anti-Greenwashing)",
    description=(
        "Automated EU regulatory pre-screening API covering **EU AI Act Article 50** "
        "(enforced Aug 2, 2026 — AI chatbots, synthetic avatars, C2PA/IPTC markings, Privacy Policy Fallacy) "
        "and **EU EmpCo / ECGT Directive (EU) 2024/825** (enforced Sept 27, 2026 — banned generic green claims, "
        "offset-based carbon neutrality, unverified eco badges, and net-zero pledges). Built by F Labs."
    ),
    version="1.0.0",
)


@app.middleware("http")
async def _security_headers_mw(request: Request, call_next: Any) -> Response:
    resp = await call_next(request)
    resp.headers.setdefault("Strict-Transport-Security", "max-age=31536000; includeSubDomains")
    resp.headers.setdefault("X-Content-Type-Options", "nosniff")
    if not request.url.path.startswith(("/cat-pomodoro", "/cat-habit")):
        resp.headers.setdefault("X-Frame-Options", "DENY")
    resp.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    resp.headers.setdefault("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
    return resp


class AuditRequest(BaseModel):
    url: str | None = Field(
        default=None,
        description="Public website URL to fetch and audit (e.g., https://example.com).",
        examples=["https://example.com"],
    )
    html: str | None = Field(
        default=None,
        description="Optional raw HTML string to audit directly without remote fetching.",
    )
    check_linked_pages: bool = Field(
        default=True,
        description="Also inspect linked Privacy/AI Policy or Sustainability/ESG pages.",
    )
    compact_output: bool = Field(
        default=True,
        description="Return concise low-token JSON ideal for AI agents & MCP workflows.",
    )
    timeout_seconds: int = Field(
        default=12,
        ge=3,
        le=25,
        description="HTTP fetch timeout in seconds.",
    )


def _require_proxy_secret(
    x_rapidapi_proxy_secret: str | None = Header(default=None, alias="X-RapidAPI-Proxy-Secret"),
) -> None:
    if not verify_rapidapi_secret(x_rapidapi_proxy_secret):
        raise HTTPException(status_code=403, detail="Unauthorized: invalid RapidAPI proxy secret.")


async def _fetch_target(
    url: str,
    timeout_seconds: int,
    *,
    discover_policy: bool = False,
    discover_esg: bool = False,
) -> tuple[int, str, str, list[dict[str, str]], list[dict[str, str]]]:
    norm_url = normalize_url(url)
    ok, reason = validate_public_url(norm_url, resolve_dns=True)
    if not ok:
        raise HTTPException(status_code=400, detail=f"Invalid URL: {reason}")

    headers = {
        "User-Agent": USER_AGENT,
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9,de;q=0.8,fr;q=0.7",
    }
    try:
        async with httpx.AsyncClient(
            headers=headers,
            timeout=httpx.Timeout(timeout_seconds),
            follow_redirects=True,
        ) as client:
            resp = await client.get(norm_url)
            final_url = str(resp.url)
            # Re-validate final redirect destination against SSRF
            ok_final, reason_final = validate_public_url(final_url, resolve_dns=False)
            if not ok_final:
                raise HTTPException(status_code=400, detail=f"Blocked redirect target: {reason_final}")
            html = resp.text

            policy_pages: list[dict[str, str]] = []
            esg_pages: list[dict[str, str]] = []

            if discover_policy and html:
                for p_url in discover_policy_links(final_url, html, max_links=2):
                    if not validate_public_url(p_url, resolve_dns=False)[0]:
                        continue
                    try:
                        pr = await client.get(p_url)
                        if 200 <= pr.status_code < 400 and pr.text:
                            policy_pages.append({"url": str(pr.url), "html": pr.text})
                    except httpx.HTTPError:
                        continue

            if discover_esg and html:
                for s_url in discover_sustainability_links(final_url, html, max_links=2):
                    if not validate_public_url(s_url, resolve_dns=False)[0]:
                        continue
                    try:
                        sr = await client.get(s_url)
                        if 200 <= sr.status_code < 400 and sr.text:
                            esg_pages.append({"url": str(sr.url), "html": sr.text})
                    except httpx.HTTPError:
                        continue

            return resp.status_code, final_url, html, policy_pages, esg_pages
    except httpx.HTTPError as exc:
        raise HTTPException(status_code=502, detail=f"Failed to fetch target URL: {type(exc).__name__}: {exc}")


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
async def landing_page() -> str:
    return """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width,initial-scale=1" />
  <title>F Labs — EU 2026 Digital Compliance Suite API</title>
  <meta name="description" content="Free online developer, SEO, AI-agent, and EU 2026 compliance tools: AI Act Art. 50, EmpCo anti-greenwashing, /llms.txt auditor, JSON-LD validator, security headers, OpenAPI linter, and an 8-tool remote MCP server." />
  <link rel="canonical" href="https://eu-compliance-suite-api-w9d7.vercel.app/" />
  <meta property="og:title" content="F Labs — Free Developer, SEO, AI Search &amp; EU Compliance Tools" />
  <meta property="og:description" content="15+ free online tools, 8-tool Streamable HTTP MCP server, and pay-per-event Apify Store actors by F Labs." />
  <meta property="og:image" content="https://eu-compliance-suite-api-w9d7.vercel.app/favicon.ico" />
  <meta name="twitter:card" content="summary_large_image" />
  <script type="application/ld+json">
  {"@context":"https://schema.org","@graph":[{"@type":"Organization","name":"F Labs","url":"https://eu-compliance-suite-api-w9d7.vercel.app/"},{"@type":"WebSite","name":"F Labs Developer & Compliance Suite","url":"https://eu-compliance-suite-api-w9d7.vercel.app/"}]}
  </script>
  <style>
    body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; margin: 0; background: #081833; color: #f4f7fb; line-height: 1.6; }
    .wrap { max-width: 860px; margin: 0 auto; padding: 48px 24px; }
    .badge { display: inline-block; background: rgba(245,194,66,0.16); color: #f7c948; border: 1px solid rgba(245,194,66,0.4); padding: 4px 12px; border-radius: 999px; font-size: 13px; font-weight: 600; }
    h1 { font-size: 34px; margin: 16px 0 12px; line-height: 1.2; }
    p.lead { color: #b9c8e4; font-size: 17px; max-width: 720px; }
    .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 18px; margin: 32px 0; }
    .card { background: #10254a; border: 1px solid #1e3b70; border-radius: 12px; padding: 20px; }
    .card h2 { margin-top: 0; font-size: 18px; color: #fff; }
    .card.green { background: #0c3329; border-color: #1c5c4a; }
    code, pre { background: #061024; border: 1px solid #1a315a; border-radius: 8px; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 13px; }
    pre { padding: 16px; overflow-x: auto; color: #cde2ff; }
    .links { display: flex; flex-wrap: wrap; gap: 12px; margin-top: 24px; }
    .btn { display: inline-block; padding: 10px 18px; border-radius: 8px; text-decoration: none; font-weight: 600; font-size: 14px; }
    .btn-primary { background: #f5c242; color: #081833; }
    .btn-secondary { background: #193566; color: #ffffff; border: 1px solid #2d5191; }
    footer { margin-top: 48px; font-size: 13px; color: #7e94bc; border-top: 1px solid #162d57; padding-top: 18px; }
  </style>
</head>
<body>
  <div class="wrap">
    <span class="badge">F Labs · EU 2026 Regulatory API</span>
    <h1>EU 2026 Digital Compliance Suite API</h1>
    <p class="lead">Automated website &amp; e-commerce compliance pre-screening for two major 2026 EU enforcement waves — built for legal/ESG agencies, SaaS teams, and AI Agents.</p>
    <div class="grid">
      <div class="card">
        <h2>EU AI Act Article 50</h2>
        <p>Enforced Aug 2, 2026 (up to €15M / 3% turnover). Detects 20+ AI chatbot SDKs, Privacy Policy Fallacy, Synthesia/HeyGen deepfakes, C2PA/IPTC markings, and emotion AI scripts.</p>
        <code>POST /v1/audit/ai-act</code>
      </div>
      <div class="card green">
        <h2>EU EmpCo Anti-Greenwashing</h2>
        <p>Enforced Sept 27, 2026 (at least 4% turnover). Flags blacklisted offset-based "carbon neutral" claims, vague eco terms without certifications, self-created badges, and unverified net-zero pledges.</p>
        <code>POST /v1/audit/greenwashing</code>
      </div>
    </div>
    <h3>Free Remote MCP Server (Claude / Cursor / Windsurf)</h3>
    <pre>Streamable HTTP MCP Endpoint:
https://eu-compliance-suite-api-w9d7.vercel.app/mcp

Tools: audit_website_full_report · generate_llms_txt · audit_backtest_realism
       audit_eu_ai_act · audit_eu_greenwashing · audit_eu_compliance_full
       audit_jsonld_schema · audit_robots_sitemap · audit_security_headers
       audit_openapi_spec · audit_wcag_a11y</pre>
    <h3>Combined Single-Pass REST API</h3>
    <pre>POST /v1/audit/full
Content-Type: application/json

{"url": "https://example.com", "check_linked_pages": true, "compact_output": true}</pre>
    <div class="links">
      <a class="btn btn-primary" href="/site-audit">Free 5-in-1 Site Audit Report →</a>
      <a class="btn btn-secondary" href="https://rapidapi.com/fungfungfung/api/eu-ai-act-and-anti-greenwashing-compliance-api">Subscribe on RapidAPI ($19/mo)</a>
      <a class="btn btn-secondary" href="https://apify.com/deft_pumice">Bulk Actors on Apify Store</a>
      <a class="btn btn-secondary" href="/docs">OpenAPI Docs</a>
    </div>
    <h3 style="margin-top:34px;">More Free Live Tools by F Labs</h3>
    <div class="links" style="margin-top:10px;">
      <a class="btn btn-secondary" href="/llms-audit">AI Search &amp; /llms.txt Auditor</a>
      <a class="btn btn-secondary" href="/llms-gen">/llms.txt Generator</a>
      <a class="btn btn-secondary" href="/schema-check">JSON-LD Schema Validator</a>
      <a class="btn btn-secondary" href="/robots-audit">robots.txt AI Crawler Matrix</a>
      <a class="btn btn-secondary" href="/headers-audit">Security Headers Auditor</a>
      <a class="btn btn-secondary" href="/openapi-audit">OpenAPI Linter &amp; Tokens</a>
      <a class="btn btn-secondary" href="/a11y-audit">WCAG A11y Quick Auditor</a>
      <a class="btn btn-secondary" href="/mcp-audit">MCP Security Auditor</a>
      <a class="btn btn-secondary" href="/token-lab">Token Cost Calculator</a>
      <a class="btn btn-secondary" href="/pricing-diff">SaaS Pricing Extractor</a>
      <a class="btn btn-secondary" href="/cron-lab">Cron Explainer</a>
      <a class="btn btn-secondary" href="/utm-builder">Bulk UTM Builder</a>
      <a class="btn btn-secondary" href="/json-format">JSON Formatter &amp; Minifier</a>
      <a class="btn btn-secondary" href="/regex-lab">Regex Tester</a>
      <a class="btn btn-secondary" href="/meta-preview">SERP &amp; Social Preview</a>
      <a class="btn btn-secondary" href="/contrast-lab">WCAG Contrast Checker</a>
      <a class="btn btn-secondary" href="/jwt-decode">Local JWT Decoder</a>
      <a class="btn btn-secondary" href="/hash-lab">SHA-256 / UUID / Password</a>
      <a class="btn btn-secondary" href="/md-table">CSV to Markdown Table</a>
      <a class="btn btn-secondary" href="/chat-to-md">AI Chat to Obsidian MD</a>
      <a class="btn btn-secondary" href="/mcp-config">MCP Config Generator</a>
      <a class="btn btn-secondary" href="/ai-pricing">LLM Cost Comparator</a>
      <a class="btn btn-secondary" href="/prompt-shield">PromptShield Redactor</a>
      <a class="btn btn-secondary" href="/robots-gen">AI robots.txt Generator</a>
      <a class="btn btn-secondary" href="/position-size">ATR Position Sizer</a>
      <a class="btn btn-secondary" href="/cat-pomodoro">Koneko Cat Pomodoro</a>
      <a class="btn btn-secondary" href="/cat-habit">Koneko Habit Tracker</a>
      <a class="btn btn-secondary" href="/withdraw-sim">WithdrawSim Stress-Tester</a>
      <a class="btn btn-secondary" href="/backtest-audit">AI Backtest BS Detector</a>
      <a class="btn btn-secondary" href="/eu-ai-act-checker">EU AI Act &amp; EmpCo Checker</a>
      <a class="btn btn-secondary" href="/polyquant">PolyEdge Lab</a>
      <a class="btn btn-secondary" href="/ledgermint?demo=1">LedgerMint Local Pro</a>
      <a class="btn btn-secondary" href="/helper-toolkit">Helper AI Toolkit</a>
      <a class="btn btn-secondary" href="/parenting-guide">45-Day Parenting Guide</a>
      <a class="btn btn-secondary" href="/stories">12 Micro-Stories</a>
    </div>
    <footer>Crafted by F Labs · Automated technical pre-screening (not formal legal advice).</footer>
  </div>
</body>
</html>"""


@app.get("/helper-toolkit", response_class=HTMLResponse, include_in_schema=False)
@app.get("/helper-toolkit/", response_class=HTMLResponse, include_in_schema=False)
async def helper_toolkit_page() -> str:
    return HELPER_TOOLKIT_HTML


@app.get("/parenting-guide", response_class=HTMLResponse, include_in_schema=False)
@app.get("/parenting-guide/", response_class=HTMLResponse, include_in_schema=False)
async def parenting_guide_page() -> str:
    return PARENTING_GUIDE_HTML


@app.get("/ledgermint", response_class=HTMLResponse, include_in_schema=False)
@app.get("/ledgermint/", response_class=HTMLResponse, include_in_schema=False)
async def ledgermint_preview_page() -> str:
    return LEDGERMINT_HTML


@app.get("/stories", response_class=HTMLResponse, include_in_schema=False)
@app.get("/stories/", response_class=HTMLResponse, include_in_schema=False)
async def stories_preview_page() -> str:
    return STORIES_HTML


@app.get("/polyquant", response_class=HTMLResponse, include_in_schema=False)
@app.get("/polyquant/", response_class=HTMLResponse, include_in_schema=False)
async def polyquant_preview_page() -> str:
    return POLYQUANT_HTML


@app.get("/withdraw-sim", response_class=HTMLResponse, include_in_schema=False)
@app.get("/withdraw-sim/", response_class=HTMLResponse, include_in_schema=False)
async def withdraw_sim_preview_page() -> str:
    return WITHDRAW_SIM_HTML


@app.get("/llms-audit", response_class=HTMLResponse, include_in_schema=False)
@app.get("/llms-audit/", response_class=HTMLResponse, include_in_schema=False)
async def llms_audit_preview_page() -> str:
    return LLMS_AUDIT_HTML


@app.post("/v1/free/llms-audit")
async def free_llms_audit_endpoint(request: Request, payload: AuditRequest) -> dict[str, Any]:
    """Free rate-limited single-URL AI Search / llms.txt / MCP readiness audit."""
    client_ip = (
        request.headers.get("x-forwarded-for", "").split(",")[0].strip()
        or (request.client.host if request.client else "unknown")
    )
    if not check_mcp_rate_limit(client_ip):
        raise HTTPException(
            status_code=429,
            detail="Free hourly limit reached (30 audits/hr). Batch-audit via Apify Store: https://apify.com/deft_pumice/ai-search-llms-auditor",
        )
    if not payload.url:
        raise HTTPException(status_code=400, detail="Provide 'url'.")
    ok, reason = validate_public_url(normalize_url(payload.url), resolve_dns=True)
    if not ok:
        raise HTTPException(status_code=400, detail=f"Invalid URL: {reason}")
    return audit_llms_site(payload.url, check_llms_full=True, check_mcp_discovery=True, timeout=8)


@app.get("/mcp-audit", response_class=HTMLResponse, include_in_schema=False)
@app.get("/mcp-audit/", response_class=HTMLResponse, include_in_schema=False)
async def mcp_audit_preview_page() -> str:
    return MCP_AUDIT_HTML


@app.get("/token-lab", response_class=HTMLResponse, include_in_schema=False)
@app.get("/token-lab/", response_class=HTMLResponse, include_in_schema=False)
async def token_lab_page() -> str:
    return TOKEN_LAB_HTML


@app.get("/pricing-diff", response_class=HTMLResponse, include_in_schema=False)
@app.get("/pricing-diff/", response_class=HTMLResponse, include_in_schema=False)
async def pricing_diff_page() -> str:
    return PRICING_DIFF_HTML


@app.get("/schema-check", response_class=HTMLResponse, include_in_schema=False)
@app.get("/schema-check/", response_class=HTMLResponse, include_in_schema=False)
async def schema_check_page() -> str:
    return SCHEMA_AUDIT_HTML


@app.post("/v1/free/schema-check")
async def free_schema_check_endpoint(request: Request, payload: AuditRequest) -> dict[str, Any]:
    """Free rate-limited JSON-LD Schema, OpenGraph & canonical validator."""
    client_ip = (
        request.headers.get("x-forwarded-for", "").split(",")[0].strip()
        or (request.client.host if request.client else "unknown")
    )
    if not check_mcp_rate_limit(client_ip):
        raise HTTPException(
            status_code=429,
            detail="Free hourly limit reached (30 req/hr). Batch-audit via Apify Store: https://apify.com/deft_pumice/ai-search-llms-auditor",
        )
    if not payload.url:
        raise HTTPException(status_code=400, detail="Provide 'url'.")
    ok, reason = validate_public_url(normalize_url(payload.url), resolve_dns=True)
    if not ok:
        raise HTTPException(status_code=400, detail=f"Invalid URL: {reason}")
    return audit_schema_url(normalize_url(payload.url), timeout=8)


@app.get("/robots-audit", response_class=HTMLResponse, include_in_schema=False)
@app.get("/robots-audit/", response_class=HTMLResponse, include_in_schema=False)
async def robots_audit_page() -> str:
    return ROBOTS_AUDIT_HTML


@app.post("/v1/free/robots-audit")
async def free_robots_audit_endpoint(request: Request, payload: AuditRequest) -> dict[str, Any]:
    """Free rate-limited /robots.txt AI Crawler Matrix & sitemap.xml health audit."""
    client_ip = (
        request.headers.get("x-forwarded-for", "").split(",")[0].strip()
        or (request.client.host if request.client else "unknown")
    )
    if not check_mcp_rate_limit(client_ip):
        raise HTTPException(
            status_code=429,
            detail="Free hourly limit reached (30 req/hr). Batch-audit via Apify Store: https://apify.com/deft_pumice/ai-search-llms-auditor",
        )
    if not payload.url:
        raise HTTPException(status_code=400, detail="Provide 'url'.")
    ok, reason = validate_public_url(normalize_url(payload.url), resolve_dns=True)
    if not ok:
        raise HTTPException(status_code=400, detail=f"Invalid URL: {reason}")
    return audit_robots_and_sitemap(normalize_url(payload.url), timeout=8)


@app.get("/headers-audit", response_class=HTMLResponse, include_in_schema=False)
@app.get("/headers-audit/", response_class=HTMLResponse, include_in_schema=False)
async def headers_audit_page() -> str:
    return HEADERS_AUDIT_HTML


@app.post("/v1/free/headers-audit")
async def free_headers_audit_endpoint(request: Request, payload: AuditRequest) -> dict[str, Any]:
    """Free rate-limited defensive HTTP security headers & CSP audit."""
    client_ip = (
        request.headers.get("x-forwarded-for", "").split(",")[0].strip()
        or (request.client.host if request.client else "unknown")
    )
    if not check_mcp_rate_limit(client_ip):
        raise HTTPException(
            status_code=429,
            detail="Free hourly limit reached (30 req/hr). Audit MCP endpoints via Apify Store: https://apify.com/deft_pumice/mcp-server-security-auditor",
        )
    if not payload.url:
        raise HTTPException(status_code=400, detail="Provide 'url'.")
    ok, reason = validate_public_url(normalize_url(payload.url), resolve_dns=True)
    if not ok:
        raise HTTPException(status_code=400, detail=f"Invalid URL: {reason}")
    return audit_headers_url(normalize_url(payload.url), timeout=8)


@app.get("/openapi-audit", response_class=HTMLResponse, include_in_schema=False)
@app.get("/openapi-audit/", response_class=HTMLResponse, include_in_schema=False)
async def openapi_audit_page() -> str:
    return OPENAPI_AUDIT_HTML


@app.post("/v1/free/openapi-audit")
async def free_openapi_audit_endpoint(request: Request, payload: AuditRequest) -> dict[str, Any]:
    """Free rate-limited OpenAPI 3.x / Swagger 2.0 linter & token-cost estimator."""
    client_ip = (
        request.headers.get("x-forwarded-for", "").split(",")[0].strip()
        or (request.client.host if request.client else "unknown")
    )
    if not check_mcp_rate_limit(client_ip):
        raise HTTPException(
            status_code=429,
            detail="Free hourly limit reached (30 req/hr). Audit MCP endpoints via Apify Store: https://apify.com/deft_pumice/mcp-server-security-auditor",
        )
    if not payload.url:
        raise HTTPException(status_code=400, detail="Provide 'url'.")
    ok, reason = validate_public_url(normalize_url(payload.url), resolve_dns=True)
    if not ok:
        raise HTTPException(status_code=400, detail=f"Invalid URL: {reason}")
    return audit_openapi_url(normalize_url(payload.url), timeout=8)


@app.get("/a11y-audit", response_class=HTMLResponse, include_in_schema=False)
@app.get("/a11y-audit/", response_class=HTMLResponse, include_in_schema=False)
async def a11y_audit_page() -> str:
    return A11Y_AUDIT_HTML


@app.post("/v1/free/a11y-audit")
async def free_a11y_audit_endpoint(request: Request, payload: AuditRequest) -> dict[str, Any]:
    """Free rate-limited static HTML WCAG accessibility quick audit."""
    client_ip = (
        request.headers.get("x-forwarded-for", "").split(",")[0].strip()
        or (request.client.host if request.client else "unknown")
    )
    if not check_mcp_rate_limit(client_ip):
        raise HTTPException(
            status_code=429,
            detail="Free hourly limit reached (30 req/hr). Batch EU compliance checks via Apify Store: https://apify.com/deft_pumice/eu-ai-act-article50-auditor",
        )
    if not payload.url:
        raise HTTPException(status_code=400, detail="Provide 'url'.")
    ok, reason = validate_public_url(normalize_url(payload.url), resolve_dns=True)
    if not ok:
        raise HTTPException(status_code=400, detail=f"Invalid URL: {reason}")
    return audit_a11y_url(normalize_url(payload.url), timeout=8)


@app.get("/site-audit", response_class=HTMLResponse, include_in_schema=False)
@app.get("/site-audit/", response_class=HTMLResponse, include_in_schema=False)
async def site_audit_page() -> str:
    return SITE_AUDIT_HTML


@app.post("/v1/free/site-audit")
async def free_site_audit_endpoint(request: Request, payload: AuditRequest) -> dict[str, Any]:
    """Flagship 5-in-1 website audit returning dimension scores & white-label Markdown report."""
    client_ip = (
        request.headers.get("x-forwarded-for", "").split(",")[0].strip()
        or (request.client.host if request.client else "unknown")
    )
    if not check_mcp_rate_limit(client_ip):
        raise HTTPException(
            status_code=429,
            detail="Free hourly limit reached (30 req/hr). Batch-audit via Apify Store: https://apify.com/deft_pumice",
        )
    if not payload.url:
        raise HTTPException(status_code=400, detail="Provide 'url'.")
    ok, reason = validate_public_url(normalize_url(payload.url), resolve_dns=True)
    if not ok:
        raise HTTPException(status_code=400, detail=f"Invalid URL: {reason}")
    return run_site_audit_5in1(normalize_url(payload.url), timeout=6)


@app.get("/llms-gen", response_class=HTMLResponse, include_in_schema=False)
@app.get("/llms-gen/", response_class=HTMLResponse, include_in_schema=False)
async def llms_gen_page() -> str:
    return LLMS_GEN_HTML


@app.post("/v1/free/llms-gen")
async def free_llms_gen_endpoint(request: Request, payload: AuditRequest) -> dict[str, Any]:
    """Generate an llmstxt.org-compliant /llms.txt from homepage metadata + sitemap.xml."""
    client_ip = (
        request.headers.get("x-forwarded-for", "").split(",")[0].strip()
        or (request.client.host if request.client else "unknown")
    )
    if not check_mcp_rate_limit(client_ip):
        raise HTTPException(
            status_code=429,
            detail="Free hourly limit reached (30 req/hr). Automate via Apify Store: https://apify.com/deft_pumice/ai-search-llms-auditor",
        )
    if not payload.url:
        raise HTTPException(status_code=400, detail="Provide 'url'.")
    ok, reason = validate_public_url(normalize_url(payload.url), resolve_dns=True)
    if not ok:
        raise HTTPException(status_code=400, detail=f"Invalid URL: {reason}")
    return generate_llms_txt(normalize_url(payload.url), timeout=8)


@app.get("/hash-lab", response_class=HTMLResponse, include_in_schema=False)
@app.get("/hash-lab/", response_class=HTMLResponse, include_in_schema=False)
async def hash_lab_page() -> str:
    return HASH_LAB_HTML


class BacktestAuditRequest(BaseModel):
    csv_text: str = Field(..., description="CSV or newline-separated percentage trade returns.")
    initial_capital: float = Field(default=6000.0, ge=100.0)
    monthly_withdrawal: float = Field(default=0.0, ge=0.0)


@app.get("/backtest-audit", response_class=HTMLResponse, include_in_schema=False)
@app.get("/backtest-audit/", response_class=HTMLResponse, include_in_schema=False)
async def backtest_audit_page() -> str:
    return BACKTEST_AUDIT_HTML


@app.get("/eu-ai-act-checker", response_class=HTMLResponse, include_in_schema=False)
@app.get("/eu-ai-act-checker/", response_class=HTMLResponse, include_in_schema=False)
async def eu_ai_act_checker_page() -> str:
    return EU_CHECKER_HTML


@app.post("/v1/free/eu-audit")
async def free_eu_audit_endpoint(request: Request, payload: AuditRequest) -> dict[str, Any]:
    """Free rate-limited EU AI Act Art. 50 + EmpCo anti-greenwashing website checker."""
    client_ip = (
        request.headers.get("x-forwarded-for", "").split(",")[0].strip()
        or (request.client.host if request.client else "unknown")
    )
    if not check_mcp_rate_limit(client_ip):
        raise HTTPException(
            status_code=429,
            detail="Free hourly limit reached (30 req/hr). Batch scan via Apify: https://apify.com/deft_pumice/eu-ai-act-article50-auditor",
        )
    if payload.html is not None:
        return audit_full_suite_html(
            payload.url or "inline://html",
            payload.html,
            http_status=200,
            policy_pages=[],
            sustainability_pages=[],
            compact_output=True,
        )
    if not payload.url:
        raise HTTPException(status_code=400, detail="Provide 'url' or 'html'.")
    ok, reason = validate_public_url(normalize_url(payload.url), resolve_dns=True)
    if not ok:
        raise HTTPException(status_code=400, detail=f"Invalid URL: {reason}")
    status_code, final_url, html, policy_pages, esg_pages = await _fetch_target(
        payload.url, 10, discover_policy=payload.check_linked_pages, discover_esg=payload.check_linked_pages
    )
    return audit_full_suite_html(
        final_url, html, http_status=status_code, policy_pages=policy_pages, sustainability_pages=esg_pages, compact_output=True
    )


@app.post("/v1/free/backtest-audit")
async def free_backtest_audit_endpoint(request: Request, payload: BacktestAuditRequest) -> dict[str, Any]:
    """Free rate-limited AI Backtest Realism & Friction Stress-Tester."""
    client_ip = (
        request.headers.get("x-forwarded-for", "").split(",")[0].strip()
        or (request.client.host if request.client else "unknown")
    )
    if not check_mcp_rate_limit(client_ip):
        raise HTTPException(
            status_code=429,
            detail="Free hourly limit reached (30 req/hr). Get offline WithdrawSim Pro ($19): https://nelsonite756.gumroad.com/l/ckhuakb",
        )
    try:
        return audit_backtest_csv(
            payload.csv_text,
            initial_capital=payload.initial_capital,
            monthly_withdrawal=payload.monthly_withdrawal,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.get("/md-table", response_class=HTMLResponse, include_in_schema=False)
@app.get("/md-table/", response_class=HTMLResponse, include_in_schema=False)
async def md_table_page() -> str:
    return MD_TABLE_HTML


@app.get("/chat-to-md", response_class=HTMLResponse, include_in_schema=False)
@app.get("/chat-to-md/", response_class=HTMLResponse, include_in_schema=False)
async def chat_to_md_page() -> str:
    return CHAT_TO_MD_HTML


@app.get("/mcp-config", response_class=HTMLResponse, include_in_schema=False)
@app.get("/mcp-config/", response_class=HTMLResponse, include_in_schema=False)
async def mcp_config_page() -> str:
    return MCP_CONFIG_HTML


@app.get("/ai-pricing", response_class=HTMLResponse, include_in_schema=False)
@app.get("/ai-pricing/", response_class=HTMLResponse, include_in_schema=False)
async def ai_pricing_page() -> str:
    return AI_PRICING_HTML


@app.get("/prompt-shield", response_class=HTMLResponse, include_in_schema=False)
@app.get("/prompt-shield/", response_class=HTMLResponse, include_in_schema=False)
async def prompt_shield_page() -> str:
    return PROMPT_SHIELD_HTML


@app.get("/robots-gen", response_class=HTMLResponse, include_in_schema=False)
@app.get("/robots-gen/", response_class=HTMLResponse, include_in_schema=False)
async def robots_gen_page() -> str:
    return ROBOTS_GEN_HTML


@app.get("/position-size", response_class=HTMLResponse, include_in_schema=False)
@app.get("/position-size/", response_class=HTMLResponse, include_in_schema=False)
async def position_size_page() -> str:
    return POSITION_SIZE_HTML


@app.get("/cat-pomodoro", response_class=HTMLResponse, include_in_schema=False)
@app.get("/cat-pomodoro/", response_class=HTMLResponse, include_in_schema=False)
async def cat_pomodoro_page() -> str:
    return CAT_POMODORO_HTML


@app.get("/cat-habit", response_class=HTMLResponse, include_in_schema=False)
@app.get("/cat-habit/", response_class=HTMLResponse, include_in_schema=False)
async def cat_habit_page() -> str:
    return CAT_HABIT_HTML


@app.post("/v1/free/pricing-diff")
async def free_pricing_diff_endpoint(request: Request, payload: AuditRequest) -> dict[str, Any]:
    """Free rate-limited SaaS pricing page extractor & SHA-256 diff hasher."""
    client_ip = (
        request.headers.get("x-forwarded-for", "").split(",")[0].strip()
        or (request.client.host if request.client else "unknown")
    )
    if not check_mcp_rate_limit(client_ip):
        raise HTTPException(
            status_code=429,
            detail="Free hourly limit reached (30 req/hr). Automate via Apify Store: https://apify.com/deft_pumice/saas-pricing-page-extractor",
        )
    if not payload.url:
        raise HTTPException(status_code=400, detail="Provide 'url'.")
    ok, reason = validate_public_url(normalize_url(payload.url), resolve_dns=True)
    if not ok:
        raise HTTPException(status_code=400, detail=f"Invalid URL: {reason}")
    return extract_pricing(normalize_url(payload.url), timeout=8)


@app.post("/v1/free/mcp-audit")
async def free_mcp_audit_endpoint(request: Request, payload: AuditRequest) -> dict[str, Any]:
    """Free rate-limited read-only MCP Server security & token-cost audit."""
    client_ip = (
        request.headers.get("x-forwarded-for", "").split(",")[0].strip()
        or (request.client.host if request.client else "unknown")
    )
    if not check_mcp_rate_limit(client_ip):
        raise HTTPException(
            status_code=429,
            detail="Free hourly limit reached (30 audits/hr). Batch-audit via Apify Store: https://apify.com/deft_pumice/mcp-server-security-auditor",
        )
    if not payload.url:
        raise HTTPException(status_code=400, detail="Provide 'url'.")
    ok, reason = validate_public_url(normalize_url(payload.url), resolve_dns=True)
    if not ok:
        raise HTTPException(status_code=400, detail=f"Invalid URL: {reason}")
    return audit_mcp_endpoint(normalize_url(payload.url), timeout=8)


@app.get("/health")
async def health_check() -> dict[str, str]:
    return {"status": "ok", "service": "eu-2026-digital-compliance-suite", "version": "1.2.0"}


@app.get("/cron-lab", response_class=HTMLResponse, include_in_schema=False)
@app.get("/cron-lab/", response_class=HTMLResponse, include_in_schema=False)
async def cron_lab_page() -> str:
    return CRON_LAB_HTML


@app.get("/utm-builder", response_class=HTMLResponse, include_in_schema=False)
@app.get("/utm-builder/", response_class=HTMLResponse, include_in_schema=False)
async def utm_builder_page() -> str:
    return UTM_BUILDER_HTML


@app.get("/json-format", response_class=HTMLResponse, include_in_schema=False)
@app.get("/json-format/", response_class=HTMLResponse, include_in_schema=False)
async def json_format_page() -> str:
    return JSON_FORMAT_HTML


@app.get("/regex-lab", response_class=HTMLResponse, include_in_schema=False)
@app.get("/regex-lab/", response_class=HTMLResponse, include_in_schema=False)
async def regex_lab_page() -> str:
    return REGEX_LAB_HTML


@app.get("/meta-preview", response_class=HTMLResponse, include_in_schema=False)
@app.get("/meta-preview/", response_class=HTMLResponse, include_in_schema=False)
async def meta_preview_page() -> str:
    return META_PREVIEW_HTML


@app.get("/contrast-lab", response_class=HTMLResponse, include_in_schema=False)
@app.get("/contrast-lab/", response_class=HTMLResponse, include_in_schema=False)
async def contrast_lab_page() -> str:
    return CONTRAST_LAB_HTML


@app.get("/jwt-decode", response_class=HTMLResponse, include_in_schema=False)
@app.get("/jwt-decode/", response_class=HTMLResponse, include_in_schema=False)
async def jwt_decode_page() -> str:
    return JWT_DECODE_HTML


@app.get("/robots.txt", response_class=PlainTextResponse, include_in_schema=False)
async def robots_txt_route() -> str:
    return ROBOTS_TXT


@app.get("/sitemap.xml", include_in_schema=False)
async def sitemap_xml_route() -> Response:
    return Response(content=SITEMAP_XML, media_type="application/xml")


@app.get("/llms.txt", response_class=PlainTextResponse, include_in_schema=False)
@app.get("/llms-full.txt", response_class=PlainTextResponse, include_in_schema=False)
async def llms_txt_route() -> str:
    return LLMS_TXT


_SERVER_JSON_PATH = Path(__file__).resolve().parent.parent / "server.json"
_SERVER_JSON_DATA: dict[str, Any] = json.loads(_SERVER_JSON_PATH.read_text(encoding="utf-8"))


@app.get("/.well-known/mcp.json", include_in_schema=False)
async def well_known_mcp_route() -> dict[str, Any]:
    return WELL_KNOWN_MCP


@app.get("/server.json", include_in_schema=False)
async def server_json_route() -> JSONResponse:
    return JSONResponse(_SERVER_JSON_DATA)


@app.get("/mcp")
async def mcp_info() -> dict[str, Any]:
    """Discovery metadata for Streamable HTTP MCP clients and registries."""
    return {
        "protocol": "MCP Streamable HTTP (JSON-RPC 2.0)",
        "serverInfo": SERVER_INFO,
        "endpoint": "/mcp",
        "method": "POST",
        "tools": [
            "audit_website_full_report",
            "generate_llms_txt",
            "audit_eu_ai_act",
            "audit_eu_greenwashing",
            "audit_eu_compliance_full",
            "audit_jsonld_schema",
            "audit_robots_sitemap",
            "audit_security_headers",
            "audit_openapi_spec",
            "audit_wcag_a11y",
        ],
        "upgrade": {
            "rapidapi": "https://rapidapi.com/fungfungfung/api/eu-ai-act-and-anti-greenwashing-compliance-api",
            "apify": "https://apify.com/deft_pumice",
        },
    }


@app.post("/mcp")
async def mcp_rpc_endpoint(request: Request) -> Response:
    """Standard Streamable HTTP MCP JSON-RPC 2.0 endpoint (free rate-limited tier)."""
    client_ip = (
        request.headers.get("x-forwarded-for", "").split(",")[0].strip()
        or (request.client.host if request.client else "unknown")
    )
    try:
        payload = await request.json()
    except Exception:
        return JSONResponse(
            {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Parse error: invalid JSON."}},
            status_code=400,
        )

    # Apply rate limiting only to billable tool executions (never block initialize / tools/list)
    if isinstance(payload, dict) and payload.get("method") == "tools/call":
        if not check_mcp_rate_limit(client_ip):
            return JSONResponse(
                {
                    "jsonrpc": "2.0",
                    "id": payload.get("id"),
                    "result": {
                        "isError": True,
                        "content": [
                            {
                                "type": "text",
                                "text": (
                                    "Free MCP hourly rate limit reached (30 audits/hour). "
                                    "For high-volume production or bulk audits, upgrade via RapidAPI "
                                    "(https://rapidapi.com/fungfungfung/api/eu-ai-act-and-anti-greenwashing-compliance-api) "
                                    "or Apify Store (https://apify.com/deft_pumice)."
                                ),
                            }
                        ],
                    },
                },
                status_code=200,
            )

    async def _fetch_adapter(
        url: str,
        timeout_s: int,
        need_policy: bool,
        need_esg: bool,
    ) -> tuple[int, str, str, list[dict[str, str]], list[dict[str, str]]]:
        return await _fetch_target(
            url,
            timeout_s,
            discover_policy=need_policy,
            discover_esg=need_esg,
        )

    result = await handle_mcp_request(payload, fetch_fn=_fetch_adapter)
    if result is None:
        return Response(status_code=202)
    return JSONResponse(result, status_code=200)


@app.post("/v1/audit/ai-act", dependencies=[Depends(_require_proxy_secret)])
async def audit_ai_act_endpoint(payload: AuditRequest) -> dict[str, Any]:
    """Audit a URL or HTML snippet for EU AI Act Article 50 transparency compliance."""
    if payload.html is not None:
        return audit_ai_act_html(
            payload.url or "inline://html",
            payload.html,
            http_status=200,
            policy_pages=[],
            compact_output=payload.compact_output,
        )
    if not payload.url:
        raise HTTPException(status_code=400, detail="Provide either 'url' or 'html'.")

    status_code, final_url, html, policy_pages, _ = await _fetch_target(
        payload.url,
        payload.timeout_seconds,
        discover_policy=payload.check_linked_pages,
        discover_esg=False,
    )
    return audit_ai_act_html(
        final_url,
        html,
        http_status=status_code,
        policy_pages=policy_pages,
        compact_output=payload.compact_output,
    )


@app.post("/v1/audit/greenwashing", dependencies=[Depends(_require_proxy_secret)])
async def audit_greenwashing_endpoint(payload: AuditRequest) -> dict[str, Any]:
    """Audit a URL or HTML snippet for EU EmpCo / ECGT Directive (EU) 2024/825 anti-greenwashing compliance."""
    if payload.html is not None:
        return audit_empco_html(
            payload.url or "inline://html",
            payload.html,
            http_status=200,
            sustainability_pages=[],
            compact_output=payload.compact_output,
        )
    if not payload.url:
        raise HTTPException(status_code=400, detail="Provide either 'url' or 'html'.")

    status_code, final_url, html, _, esg_pages = await _fetch_target(
        payload.url,
        payload.timeout_seconds,
        discover_policy=False,
        discover_esg=payload.check_linked_pages,
    )
    return audit_empco_html(
        final_url,
        html,
        http_status=status_code,
        sustainability_pages=esg_pages,
        compact_output=payload.compact_output,
    )


@app.post("/v1/audit/full", dependencies=[Depends(_require_proxy_secret)])
async def audit_full_suite_endpoint(payload: AuditRequest) -> dict[str, Any]:
    """Run BOTH EU AI Act Article 50 and EU EmpCo Anti-Greenwashing audits in a single request."""
    if payload.html is not None:
        return audit_full_suite_html(
            payload.url or "inline://html",
            payload.html,
            http_status=200,
            policy_pages=[],
            sustainability_pages=[],
            compact_output=payload.compact_output,
        )
    if not payload.url:
        raise HTTPException(status_code=400, detail="Provide either 'url' or 'html'.")

    status_code, final_url, html, policy_pages, esg_pages = await _fetch_target(
        payload.url,
        payload.timeout_seconds,
        discover_policy=payload.check_linked_pages,
        discover_esg=payload.check_linked_pages,
    )
    return audit_full_suite_html(
        final_url,
        html,
        http_status=status_code,
        policy_pages=policy_pages,
        sustainability_pages=esg_pages,
        compact_output=payload.compact_output,
    )
