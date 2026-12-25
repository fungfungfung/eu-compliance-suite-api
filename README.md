# EU 2026 Digital Compliance Suite — Remote MCP Server & REST API

Hosted **Model Context Protocol (MCP)** server (Streamable HTTP) and REST API by **F Labs** for automated website pre-screening against two major 2026 EU regulatory enforcement waves:

1. **EU AI Act Article 50** *(enforced August 2, 2026 — penalties up to €15M or 3% worldwide turnover)*
   - Detects 20+ AI chatbot SDKs, upfront multilingual disclosures (EN/DE/FR/ES/IT/NL), the Privacy Policy Fallacy, synthetic avatar embeds (Synthesia, HeyGen, D-ID), C2PA/IPTC markings, and emotion/biometric scripts.
2. **EU EmpCo / ECGT Directive (EU) 2024/825** *(enforced September 27, 2026 — penalties at least 4% turnover)*
   - Flags blacklisted offset-based "carbon neutral" claims, generic green terms without recognized certifications (EU Ecolabel, Blue Angel, GOTS, FSC, etc.), self-created eco badges, unverified net-zero pledges, and legal baselines marketed as green advantages.

---

## Connect via Remote MCP (Free Tier — Streamable HTTP)

Point any Streamable HTTP MCP client (Claude, Cursor, Windsurf, VS Code, n8n) directly to:

```text
https://eu-compliance-suite-api-w9d7.vercel.app/mcp
```

### Example MCP Client Config
```json
{
  "mcpServers": {
    "eu-2026-compliance": {
      "type": "streamable-http",
      "url": "https://eu-compliance-suite-api-w9d7.vercel.app/mcp"
    }
  }
}
```

### Available MCP Tools (10 Read-Only Tools)
- **`audit_website_full_report`** — 5-in-1 website audit (Schema, AI Crawlers, Security Headers, WCAG, EU Compliance) + client-ready Markdown report.
- **`generate_llms_txt`** — Auto-generate an `llmstxt.org`-compliant `/llms.txt` from homepage metadata & `sitemap.xml`.
- **`audit_eu_ai_act`** — Audit a URL or raw HTML snippet for EU AI Act Article 50 compliance.
- **`audit_eu_greenwashing`** — Audit a URL or product page for EU EmpCo / ECGT anti-greenwashing compliance.
- **`audit_eu_compliance_full`** — Combined single-pass audit covering both EU frameworks with an overall 0–100 score and critical risk flags.
- **`audit_jsonld_schema`** — Validate JSON-LD structured data, Rich Results fields, OpenGraph, Twitter Card & canonical tags.
- **`audit_robots_sitemap`** — Audit `/robots.txt` AI Crawler Matrix (`GPTBot`, `ClaudeBot`, `PerplexityBot`, `OAI-SearchBot`) & `sitemap.xml`.
- **`audit_security_headers`** — Passive HTTP security header & CSP audit with Nginx/Vercel fix snippets.
- **`audit_openapi_spec`** — Lint OpenAPI 3.x / Swagger 2.0 JSON and estimate LLM tool-calling token cost.
- **`audit_wcag_a11y`** — Static HTML WCAG quick accessibility audit.

### Free Online Web Tools (27 Public Routes)
Explore the full suite at [eu-compliance-suite-api-w9d7.vercel.app](https://eu-compliance-suite-api-w9d7.vercel.app/):
`/site-audit` · `/llms-audit` · `/llms-gen` · `/schema-check` · `/robots-audit` · `/headers-audit` · `/openapi-audit` · `/a11y-audit` · `/mcp-audit` · `/token-lab` · `/pricing-diff` · `/cron-lab` · `/utm-builder` · `/json-format` · `/regex-lab` · `/meta-preview` · `/contrast-lab` · `/jwt-decode` · `/hash-lab` · `/md-table`

### Companion Zero-Dependency CLIs
- [`flabs-site-audit`](https://github.com/fungfungfung/flabs-site-audit) — 4-in-1 website audit CLI (Markdown report)
- [`flabs-llms-txt-gen`](https://github.com/fungfungfung/flabs-llms-txt-gen) — Generate `/llms.txt` from live URL or local `docs/` directory

---

## Production REST API & Bulk Agency Plans

- **RapidAPI Hub (Monthly Plans — Free / \$19 Pro / \$49 Ultra)**: [EU AI Act & Anti-Greenwashing Compliance API](https://rapidapi.com/fungfungfung/api/eu-ai-act-and-anti-greenwashing-compliance-api)
- **Apify Store (5 Public Pay-Per-Event Actors — \$0.01–\$0.02 / event)**:
  - [EU AI Act Article 50 Website Compliance Auditor](https://apify.com/deft_pumice/eu-ai-act-article50-auditor) (\$0.02/URL)
  - [EU Anti-Greenwashing (EmpCo / ECGT) Website Compliance Auditor](https://apify.com/deft_pumice/eu-empco-greenwashing-auditor) (\$0.02/URL)
  - [AI Search & /llms.txt Readiness Auditor](https://apify.com/deft_pumice/ai-search-llms-auditor) (\$0.01/site)
  - [MCP Server Security & Token Auditor](https://apify.com/deft_pumice/mcp-server-security-auditor) (\$0.01/endpoint)
  - [Polymarket Edge & Friction Scanner](https://apify.com/deft_pumice/polymarket-edge-friction-scanner) (\$0.01/market)

---

## License & Disclaimer

Automated technical pre-screening based on publicly observable HTML, embedded scripts, and linked legal/sustainability pages. Does not constitute formal legal advice.
