"""Pure-stdlib JSON-LD Schema, OpenGraph, Twitter Card & Canonical SEO validator."""

from __future__ import annotations

import html as html_lib
import json
import re
import ssl
import urllib.error
import urllib.request
from typing import Any

USER_AGENT = "Mozilla/5.0 (compatible; FLabs-Schema-Validator/1.0; +https://apify.com/deft_pumice/ai-search-llms-auditor)"

RICH_RESULT_RULES: dict[str, list[str]] = {
    "Article": ["headline", "author", "datePublished"],
    "NewsArticle": ["headline", "author", "datePublished"],
    "BlogPosting": ["headline", "author", "datePublished"],
    "Product": ["name", "offers"],
    "FAQPage": ["mainEntity"],
    "Organization": ["name", "url"],
    "BreadcrumbList": ["itemListElement"],
    "SoftwareApplication": ["name", "applicationCategory"],
    "WebSite": ["name", "url"],
}

_LD_RE = re.compile(r'<script[^>]+type=["\']application/ld\+json["\'][^>]*>(.*?)</script>', re.I | re.S)
_META_RE = re.compile(r"<meta\b[^>]*>", re.I)
_ATTR_RE = re.compile(r'([a-zA-Z_:][-a-zA-Z0-9_:.]*)\s*=\s*(?:"([^"]*)"|\'([^\']*)\'|([^\s"\'>]+))')
_CANON_RE = re.compile(r'<link\b[^>]*rel=["\']canonical["\'][^>]*>', re.I)
_TITLE_RE = re.compile(r"<title[^>]*>(.*?)</title>", re.I | re.S)


def _parse_attrs(tag: str) -> dict[str, str]:
    out: dict[str, str] = {}
    for m in _ATTR_RE.finditer(tag):
        k = m.group(1).lower()
        v = m.group(2) if m.group(2) is not None else (m.group(3) if m.group(3) is not None else m.group(4) or "")
        out[k] = html_lib.unescape(v.strip())
    return out


def _flatten_nodes(obj: Any) -> list[dict[str, Any]]:
    nodes: list[dict[str, Any]] = []
    if isinstance(obj, list):
        for item in obj:
            nodes.extend(_flatten_nodes(item))
    elif isinstance(obj, dict):
        if "@graph" in obj and isinstance(obj["@graph"], list):
            nodes.extend(_flatten_nodes(obj["@graph"]))
        else:
            nodes.append(obj)
    return nodes


def analyze_schema_html(url: str, raw_html: str) -> dict[str, Any]:
    """Validate JSON-LD blocks, Rich Result fields, OpenGraph, Twitter Card & canonical."""
    issues: list[str] = []
    blocks_valid = 0
    blocks_invalid = 0
    types_found: list[str] = []
    missing_fields: list[dict[str, Any]] = []

    for idx, m in enumerate(_LD_RE.finditer(raw_html), start=1):
        body = m.group(1).strip()
        if not body:
            blocks_invalid += 1
            issues.append(f"JSON-LD block #{idx} is empty.")
            continue
        try:
            parsed = json.loads(body)
        except json.JSONDecodeError as exc:
            blocks_invalid += 1
            issues.append(f"JSON-LD block #{idx} syntax error: {exc.msg} (line {exc.lineno}).")
            continue
        blocks_valid += 1
        nodes = _flatten_nodes(parsed)
        has_root_ctx = isinstance(parsed, dict) and "@context" in parsed
        for node in nodes:
            if not has_root_ctx and "@context" not in node:
                issues.append(f"JSON-LD block #{idx} missing @context.")
            ntype = node.get("@type")
            ntypes = ntype if isinstance(ntype, list) else ([ntype] if ntype else [])
            for t in ntypes:
                if not isinstance(t, str):
                    continue
                if t not in types_found:
                    types_found.append(t)
                req = RICH_RESULT_RULES.get(t)
                if req:
                    miss = [f for f in req if not node.get(f)]
                    if miss:
                        missing_fields.append({"type": t, "missing": miss})
                        issues.append(f"{t} schema missing recommended fields: {', '.join(miss)}.")

    metas: dict[str, str] = {}
    for mt in _META_RE.finditer(raw_html):
        attrs = _parse_attrs(mt.group(0))
        key = (attrs.get("property") or attrs.get("name") or "").lower()
        if key and "content" in attrs:
            metas[key] = attrs["content"]

    canonical = ""
    cm = _CANON_RE.search(raw_html)
    if cm:
        canonical = _parse_attrs(cm.group(0)).get("href", "")
    tm = _TITLE_RE.search(raw_html)
    title = html_lib.unescape(re.sub(r"\s+", " ", tm.group(1)).strip()) if tm else ""

    og_keys = ["og:title", "og:description", "og:image"]
    og_present = [k for k in og_keys if metas.get(k)]
    tw_card = metas.get("twitter:card", "")
    meta_desc = metas.get("description", "")

    # Scoring (0-100)
    score = 0
    if blocks_valid > 0 and blocks_invalid == 0:
        score += 35
    elif blocks_valid > 0:
        score += 20
    else:
        issues.append("No valid application/ld+json structured data found.")
    if types_found and not missing_fields:
        score += 20
    elif types_found:
        score += 10
    score += len(og_present) * 7  # up to 21
    for k in og_keys:
        if k not in og_present:
            issues.append(f"Missing OpenGraph tag: {k}.")
    if tw_card:
        score += 8
    else:
        issues.append("Missing twitter:card meta tag.")
    if canonical:
        score += 8
    else:
        issues.append("Missing <link rel='canonical'> tag.")
    if title and meta_desc:
        score += 8
    elif title or meta_desc:
        score += 4
        issues.append("Missing HTML <title> or meta description.")
    else:
        issues.append("Missing both HTML <title> and meta description.")

    score = min(100, score)
    grade = "A" if score >= 90 else "B" if score >= 75 else "C" if score >= 60 else "D" if score >= 45 else "F"
    return {
        "url": url,
        "score": score,
        "grade": grade,
        "title": title[:160],
        "canonical": canonical,
        "jsonldValidBlocks": blocks_valid,
        "jsonldInvalidBlocks": blocks_invalid,
        "schemaTypes": types_found,
        "missingRichResultFields": missing_fields,
        "openGraphPresent": og_present,
        "twitterCard": tw_card,
        "hasMetaDescription": bool(meta_desc),
        "issues": issues[:20],
    }


def audit_schema_url(url: str, *, timeout: int = 8) -> dict[str, Any]:
    """Fetch a public URL and validate its JSON-LD schema and social meta tags."""
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "text/html,*/*"})
    ctx = ssl.create_default_context()
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
            raw = resp.read(1_500_000).decode("utf-8", errors="ignore")
            res = analyze_schema_html(str(resp.url), raw)
            res["httpStatus"] = resp.status
            return res
    except urllib.error.HTTPError as exc:
        body = exc.read(500_000).decode("utf-8", errors="ignore")
        res = analyze_schema_html(url, body)
        res["httpStatus"] = exc.code
        res["issues"].insert(0, f"HTTP error {exc.code} fetching page.")
        return res
    except Exception as exc:
        return {
            "url": url,
            "httpStatus": 0,
            "score": 0,
            "grade": "F",
            "schemaTypes": [],
            "issues": [f"Fetch failed: {type(exc).__name__}: {exc}"],
        }
