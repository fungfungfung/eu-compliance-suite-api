"""AI Search / SEO discovery files for F Labs Vercel Hub (/robots.txt, /sitemap.xml, /llms.txt, /.well-known/mcp.json)."""

from __future__ import annotations

BASE_URL = "https://eu-compliance-suite-api-w9d7.vercel.app"

PUBLIC_PATHS = [
    "/",
    "/site-audit",
    "/llms-audit",
    "/llms-gen",
    "/schema-check",
    "/robots-audit",
    "/headers-audit",
    "/openapi-audit",
    "/a11y-audit",
    "/mcp-audit",
    "/token-lab",
    "/pricing-diff",
    "/cron-lab",
    "/utm-builder",
    "/json-format",
    "/regex-lab",
    "/meta-preview",
    "/contrast-lab",
    "/jwt-decode",
    "/hash-lab",
    "/md-table",
    "/chat-to-md",
    "/mcp-config",
    "/ai-pricing",
    "/prompt-shield",
    "/robots-gen",
    "/position-size",
    "/cat-pomodoro",
    "/cat-habit",
    "/withdraw-sim",
    "/backtest-audit",
    "/eu-ai-act-checker",
    "/polyquant",
    "/ledgermint",
    "/helper-toolkit",
    "/parenting-guide",
    "/stories",
]

ROBOTS_TXT = f"""User-agent: *
Allow: /

User-agent: Googlebot
Allow: /

User-agent: GPTBot
Allow: /

User-agent: OAI-SearchBot
Allow: /

User-agent: ClaudeBot
Allow: /

User-agent: PerplexityBot
Allow: /

User-agent: Google-Extended
Allow: /

Sitemap: {BASE_URL}/sitemap.xml
"""

SITEMAP_XML = (
    '<?xml version="1.0" encoding="UTF-8"?>\n'
    '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + "\n".join(
        f"  <url><loc>{BASE_URL}{p}</loc><changefreq>weekly</changefreq><priority>{'1.0' if p == '/' else '0.8'}</priority></url>"
        for p in PUBLIC_PATHS
    )
    + "\n</urlset>\n"
)

LLMS_TXT = f"""# F Labs — Free Developer, SEO, AI-Agent & EU Compliance Tools

> Free browser tools, an 11-tool Streamable HTTP MCP server, and pay-per-event Apify Store actors built by F Labs.

## Free Online Web Tools
- [5-in-1 Site Audit Report]({BASE_URL}/site-audit): Combined Schema, AI Crawlers, Security Headers, WCAG & EU Compliance + Markdown export.
- [EU 2026 Compliance Hub]({BASE_URL}/): Overview of EU AI Act Article 50 & EmpCo anti-greenwashing compliance tools.
- [EU AI Act & EmpCo Checker]({BASE_URL}/eu-ai-act-checker): Free interactive website pre-screener for EU AI Act Art. 50 & Directive 2024/825.
- [AI Search & /llms.txt Auditor]({BASE_URL}/llms-audit): Score /llms.txt, AI bot robots.txt, JSON-LD, and MCP discovery.
- [/llms.txt Generator]({BASE_URL}/llms-gen): Auto-generate llmstxt.org-compliant /llms.txt from any website.
- [JSON-LD Schema Validator]({BASE_URL}/schema-check): Validate application/ld+json, Rich Results, OpenGraph, Twitter Cards & canonical.
- [robots.txt AI Crawler Matrix]({BASE_URL}/robots-audit): Inspect GPTBot, OAI-SearchBot, ClaudeBot, PerplexityBot & sitemap.xml health.
- [HTTP Security Headers Auditor]({BASE_URL}/headers-audit): Audit HSTS, CSP, X-Frame-Options, CORS & cookies with Nginx/Vercel snippets.
- [OpenAPI / Swagger Linter]({BASE_URL}/openapi-audit): Check agent-readiness & LLM tool-calling token cost of OpenAPI JSON specs.
- [WCAG A11y Quick Auditor]({BASE_URL}/a11y-audit): Static HTML accessibility pre-check for alt tags, lang, headings & form labels.
- [MCP Server Security Auditor]({BASE_URL}/mcp-audit): Security & token-bloat audit for remote Streamable HTTP MCP endpoints.
- [Token Cost Calculator]({BASE_URL}/token-lab): Prompt & MCP JSON schema token estimator + one-click minifier.
- [SaaS Pricing Extractor]({BASE_URL}/pricing-diff): Extract pricing tiers and SHA-256 diff hash from public pricing pages.
- [Cron Expression Explainer]({BASE_URL}/cron-lab): Plain-English 5-field cron preview & GitHub/Vercel snippets.
- [Bulk UTM Link Builder]({BASE_URL}/utm-builder): Generate standardized GA4 UTM URLs & CSV locally.
- [JSON Formatter & Token Minifier]({BASE_URL}/json-format): Format, validate, sort keys & minify JSON locally.
- [Online Regex Tester]({BASE_URL}/regex-lab): Client-side regex highlighter & dev/SEO presets.
- [SERP & Social Share Card Previewer]({BASE_URL}/meta-preview): Preview Google, X/LinkedIn & Slack link cards.
- [WCAG Color Contrast Checker]({BASE_URL}/contrast-lab): AA/AAA luminance contrast ratio tester.
- [Local JWT Decoder]({BASE_URL}/jwt-decode): Zero-upload browser-local JWT header/payload inspector.
- [SHA-256 / UUID / Password Lab]({BASE_URL}/hash-lab): Web Crypto local hash, batch UUID v4 & password generator.
- [CSV to Markdown Table]({BASE_URL}/md-table): Convert CSV/TSV/Excel to aligned Markdown tables.
- [AI Chat to Obsidian MD]({BASE_URL}/chat-to-md): Convert ChatGPT/Claude/Gemini chats to Obsidian YAML Markdown locally.
- [MCP Server Config Generator]({BASE_URL}/mcp-config): One-click JSON & CLI configs for Cursor, Claude Desktop, VS Code, Windsurf & Claude Code.
- [LLM API Cost Comparator]({BASE_URL}/ai-pricing): Editable monthly token cost calculator with prompt-cache savings & PNG comparison card.
- [PromptShield PII & Secret Redactor]({BASE_URL}/prompt-shield): Zero-upload browser-local redactor for emails, phones, HKID/SSN, API keys, JWTs, cards & IPs.
- [AI Crawler robots.txt Policy Generator]({BASE_URL}/robots-gen): Browser-local 2026 robots.txt policy builder for 11 AI search and training crawlers.
- [Whole-Share Position Sizer & ATR Stop Calculator]({BASE_URL}/position-size): Small-account whole-share sizing, 2x/3x/5x ATR stop math, 2R/3R targets & PNG risk card.
- [Koneko Focus Cat Pomodoro Widget]({BASE_URL}/cat-pomodoro): Free Japanese picture-book Charcoal Cat Pomodoro embeddable in Notion, Obsidian, and transparent OBS overlays.
- [Koneko 2027 Paw Habit Tracker]({BASE_URL}/cat-habit): Free trilingual weekly habit tracker with Charcoal Cat paw stamps, Notion/Obsidian embed & PNG share card.
- [LedgerMint Local Pro Demo]({BASE_URL}/ledgermint?demo=1): Offline CSV reconciliation & tax-prep tool.
- [WithdrawSim Stress-Tester]({BASE_URL}/withdraw-sim): Small-account withdrawal stress-tester & P4 research preview.
- [AI Backtest BS Detector]({BASE_URL}/backtest-audit): Detect look-ahead bias, slippage collapse & drawdown ruin risk in trade return CSVs.
- [PolyEdge Lab]({BASE_URL}/polyquant): Binomial / barrier pricing & friction simulator.

## Remote MCP Server (11 Read-Only Tools)
- Endpoint: {BASE_URL}/mcp
- Discovery: {BASE_URL}/.well-known/mcp.json
- Tools: audit_eu_ai_act, audit_eu_greenwashing, audit_eu_compliance_full, audit_jsonld_schema, audit_robots_sitemap, audit_security_headers, audit_openapi_spec, audit_wcag_a11y, audit_website_full_report, generate_llms_txt, audit_backtest_realism

## Public Apify Store Actors (Pay-Per-Event)
- [EU AI Act Article 50 Auditor](https://apify.com/deft_pumice/eu-ai-act-article50-auditor) ($0.02/URL)
- [EU EmpCo Anti-Greenwashing Auditor](https://apify.com/deft_pumice/eu-empco-greenwashing-auditor) ($0.02/URL)
- [Polymarket Edge & Friction Scanner](https://apify.com/deft_pumice/polymarket-edge-friction-scanner) ($0.01/market)
- [AI Search & /llms.txt Auditor](https://apify.com/deft_pumice/ai-search-llms-auditor) ($0.01/site)
- [MCP Server Security Auditor](https://apify.com/deft_pumice/mcp-server-security-auditor) ($0.01/endpoint)
"""

WELL_KNOWN_MCP = {
    "name": "eu-2026-digital-compliance-mcp",
    "version": "1.3.0",
    "description": "F Labs read-only Streamable HTTP MCP server for EU AI Act Art. 50, EmpCo anti-greenwashing, JSON-LD schema, robots.txt AI crawler matrix, security headers, OpenAPI linting, and WCAG quick checks.",
    "endpoint": f"{BASE_URL}/mcp",
    "transport": "streamable-http",
    "auth": "none (free rate-limited tier: 30 tool calls/hour/IP)",
    "tools": [
        "audit_website_full_report",
        "generate_llms_txt",
        "audit_backtest_realism",
        "audit_eu_ai_act",
        "audit_eu_greenwashing",
        "audit_eu_compliance_full",
        "audit_jsonld_schema",
        "audit_robots_sitemap",
        "audit_security_headers",
        "audit_openapi_spec",
        "audit_wcag_a11y",
    ],
    "apifyStore": "https://apify.com/deft_pumice",
}
