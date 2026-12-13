# EU 2026 Digital Compliance Suite API (AI Act Art. 50 + EmpCo Anti-Greenwashing)

Unified REST API by **F Labs** for automated pre-screening against two major 2026 EU digital enforcement waves:

1. **EU AI Act Article 50** *(enforced August 2, 2026 — penalties up to €15M or 3% worldwide turnover)*
   - Detects 20+ AI chatbot SDKs, upfront multilingual disclosures, the Privacy Policy Fallacy, synthetic avatar embeds (Synthesia, HeyGen, D-ID), C2PA/IPTC markings, and emotion/biometric scripts.
2. **EU EmpCo / ECGT Directive (EU) 2024/825** *(enforced September 27, 2026 — penalties at least 4% turnover)*
   - Flags blacklisted offset-based "carbon neutral" claims, generic green terms without recognized certifications, self-created eco badges, unverified net-zero pledges, and legal baselines marketed as green advantages.

---

## Endpoints

| Method | Path | Purpose |
| --- | --- | --- |
| `GET` | `/` | Interactive landing page & documentation links |
| `GET` | `/health` | Health check |
| `GET` | `/openapi.json` | OpenAPI 3.1 spec (1-click import into RapidAPI Studio) |
| `POST` | `/v1/audit/ai-act` | EU AI Act Article 50 website audit |
| `POST` | `/v1/audit/greenwashing` | EU EmpCo / ECGT anti-greenwashing website audit |
| `POST` | `/v1/audit/full` | **Combined single-pass audit** covering both EU frameworks |

---

## Deployment (Zero Cost on Vercel + RapidAPI Hub)

1. Deploy this repository directly to **Vercel** (zero configuration via `vercel.json`).
2. Import `https://<your-vercel-domain>/openapi.json` into **RapidAPI Studio**.
3. Copy RapidAPI's **Proxy Secret** into Vercel Environment Variable `RAPIDAPI_PROXY_SECRET` so only paid RapidAPI requests can invoke `/v1/*`.
4. Recommended RapidAPI Pricing Tiers:
   - **Basic**: `\$0 / mo` (25 requests/month — free trial)
   - **Pro**: `\$19 / mo` (1,000 requests/month)
   - **Ultra**: `\$49 / mo` (10,000 requests/month)

---

## Also Available as Bulk / MCP Actors on Apify Store

- [EU AI Act Article 50 Website Compliance Auditor](https://apify.com/deft_pumice/eu-ai-act-article50-auditor)
- [EU Anti-Greenwashing (EmpCo / ECGT) Website Compliance Auditor](https://apify.com/deft_pumice/eu-empco-greenwashing-auditor)
