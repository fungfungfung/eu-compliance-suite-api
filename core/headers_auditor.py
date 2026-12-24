"""Pure-stdlib defensive HTTP Security Headers & CSP auditor with fix snippets."""

from __future__ import annotations

import re
import ssl
import urllib.error
import urllib.request
from typing import Any

USER_AGENT = "Mozilla/5.0 (compatible; FLabs-Headers-Auditor/1.0; +https://apify.com/deft_pumice/mcp-server-security-auditor)"

HEADER_WEIGHTS: list[tuple[str, int, str]] = [
    ("strict-transport-security", 20, "Add HSTS: max-age=31536000; includeSubDomains; preload"),
    ("content-security-policy", 25, "Add Content-Security-Policy restricting script-src and default-src"),
    ("x-content-type-options", 15, "Add X-Content-Type-Options: nosniff"),
    ("x-frame-options", 10, "Add X-Frame-Options: DENY (or CSP frame-ancestors 'none')"),
    ("referrer-policy", 10, "Add Referrer-Policy: strict-origin-when-cross-origin"),
    ("permissions-policy", 10, "Add Permissions-Policy: camera=(), microphone=(), geolocation=()"),
]


def score_security_headers(url: str, status: int, headers_dict: dict[str, str], set_cookies: list[str] | None = None) -> dict[str, Any]:
    """Evaluate defensive HTTP response headers and produce A-F grade + remediation snippets."""
    low = {k.lower(): v for k, v in headers_dict.items()}
    issues: list[str] = []
    checks: list[dict[str, Any]] = []
    score = 0

    for hname, weight, fix in HEADER_WEIGHTS:
        val = low.get(hname, "")
        present = bool(val)
        ok = present
        if hname == "x-content-type-options" and present and "nosniff" not in val.lower():
            ok = False
            issues.append("X-Content-Type-Options is present but not set to 'nosniff'.")
        elif hname == "content-security-policy" and present and ("'unsafe-eval'" in val.lower()):
            score += weight - 8
            ok = False
            issues.append("CSP contains 'unsafe-eval', weakening XSS protection.")
            checks.append({"header": hname, "status": "warn", "value": val[:200], "fix": "Remove 'unsafe-eval' from CSP."})
            continue
        elif not present:
            issues.append(fix)
        if ok:
            score += weight
        checks.append({"header": hname, "status": "pass" if ok else "fail", "value": val[:200], "fix": "" if ok else fix})

    # CORS wildcard + cookies check (10 points)
    cors = low.get("access-control-allow-origin", "")
    creds = low.get("access-control-allow-credentials", "")
    cookies = set_cookies or ([low["set-cookie"]] if "set-cookie" in low else [])
    bonus_ok = True
    if cors.strip() == "*" and creds.strip().lower() == "true":
        bonus_ok = False
        issues.append("CRITICAL: CORS allows wildcard '*' together with Allow-Credentials: true.")
    for c in cookies:
        cl = c.lower()
        missing = [f for f in ("secure", "httponly", "samesite") if f not in cl]
        if missing:
            bonus_ok = False
            issues.append(f"Set-Cookie missing flags: {', '.join(missing)}.")
            break
    if bonus_ok:
        score += 10
    checks.append({"header": "cors-and-cookies", "status": "pass" if bonus_ok else "warn", "value": cors or "(default)", "fix": "" if bonus_ok else "Tighten CORS/Cookie flags."})

    if low.get("x-powered-by"):
        issues.append(f"Info disclosure: remove X-Powered-By ({low['x-powered-by']}).")
    if url.startswith("http://"):
        issues.append("Site responded over plain HTTP instead of HTTPS.")
        score = max(0, score - 20)

    score = min(100, score)
    grade = "A" if score >= 90 else "B" if score >= 75 else "C" if score >= 60 else "D" if score >= 45 else "F"
    vercel_snippet = '{"headers":[{"source":"/(.*)","headers":[{"key":"Strict-Transport-Security","value":"max-age=31536000; includeSubDomains"},{"key":"X-Content-Type-Options","value":"nosniff"},{"key":"X-Frame-Options","value":"DENY"},{"key":"Referrer-Policy","value":"strict-origin-when-cross-origin"},{"key":"Permissions-Policy","value":"camera=(), microphone=(), geolocation=()"}]}]}'
    nginx_snippet = 'add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;\nadd_header X-Content-Type-Options "nosniff" always;\nadd_header X-Frame-Options "DENY" always;\nadd_header Referrer-Policy "strict-origin-when-cross-origin" always;\nadd_header Permissions-Policy "camera=(), microphone=(), geolocation=()" always;'
    return {
        "url": url, "httpStatus": status, "score": score, "grade": grade,
        "checks": checks, "issues": issues[:20],
        "snippets": {"vercelJson": vercel_snippet, "nginx": nginx_snippet},
    }


def audit_headers_url(url: str, *, timeout: int = 8) -> dict[str, Any]:
    """Fetch a public URL and audit its HTTP security response headers."""
    req = urllib.request.Request(url, method="GET", headers={"User-Agent": USER_AGENT})
    ctx = ssl.create_default_context()
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
            hdrs = {k: v for k, v in resp.headers.items()}
            cookies = resp.headers.get_all("Set-Cookie") or []
            return score_security_headers(str(resp.url), resp.status, hdrs, cookies)
    except urllib.error.HTTPError as exc:
        hdrs = {k: v for k, v in exc.headers.items()} if exc.headers else {}
        cookies = exc.headers.get_all("Set-Cookie") if exc.headers else []
        return score_security_headers(url, exc.code, hdrs, cookies or [])
    except Exception as exc:
        return {"url": url, "httpStatus": 0, "score": 0, "grade": "F", "checks": [], "issues": [f"Fetch failed: {type(exc).__name__}: {exc}"], "snippets": {}}
