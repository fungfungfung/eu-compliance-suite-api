"""Pure-stdlib robots.txt AI Crawler Matrix & sitemap.xml health auditor."""

from __future__ import annotations

import re
import ssl
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from typing import Any

USER_AGENT = "Mozilla/5.0 (compatible; FLabs-Robots-Auditor/1.0; +https://apify.com/deft_pumice/ai-search-llms-auditor)"

AI_BOTS = [
    "GPTBot",
    "OAI-SearchBot",
    "ClaudeBot",
    "PerplexityBot",
    "Google-Extended",
    "Googlebot",
]


def _fetch_text(url: str, timeout: int = 8) -> tuple[int, str, str]:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "text/plain,application/xml,*/*"})
    ctx = ssl.create_default_context()
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
            return resp.status, str(resp.url), resp.read(1_000_000).decode("utf-8", errors="ignore")
    except urllib.error.HTTPError as exc:
        return exc.code, url, ""
    except Exception:
        return 0, url, ""


def _head_status(url: str, timeout: int = 5) -> tuple[int, str]:
    ctx = ssl.create_default_context()
    for method in ("HEAD", "GET"):
        req = urllib.request.Request(url, method=method, headers={"User-Agent": USER_AGENT})
        try:
            with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
                return resp.status, resp.headers.get("X-Robots-Tag", "")
        except urllib.error.HTTPError as exc:
            if method == "HEAD" and exc.code in (405, 403):
                continue
            return exc.code, exc.headers.get("X-Robots-Tag", "") if exc.headers else ""
        except Exception:
            return 0, ""
    return 0, ""


def parse_robots_txt(robots_text: str) -> dict[str, Any]:
    """Parse robots.txt groups into an AI crawler allow/disallow matrix + sitemap URLs."""
    groups: list[tuple[list[str], list[tuple[str, str]]]] = []
    sitemaps: list[str] = []
    cur_agents: list[str] = []
    cur_rules: list[tuple[str, str]] = []

    for raw_line in robots_text.splitlines():
        line = raw_line.split("#", 1)[0].strip()
        if not line or ":" not in line:
            continue
        k, v = line.split(":", 1)
        key, val = k.strip().lower(), v.strip()
        if key == "sitemap":
            if val and val not in sitemaps:
                sitemaps.append(val)
        elif key == "user-agent":
            if cur_agents and cur_rules:
                groups.append((cur_agents, cur_rules))
                cur_agents = []
                cur_rules = []
            cur_agents.append(val.lower())
        elif key in ("allow", "disallow") and cur_agents:
            cur_rules.append((key, val))
    if cur_agents:
        groups.append((cur_agents, cur_rules))

    def _status_for_bot(bot: str) -> str:
        bl = bot.lower()
        exact = [r for agents, rules in groups if bl in agents for r in rules]
        rules = exact if exact else [r for agents, rlist in groups if "*" in agents for r in rlist]
        if not rules:
            return "allowed"
        best_len = -1
        best_action = "allowed"
        for action, path in rules:
            if path == "" and action == "disallow":
                continue
            if path == "/" or path == "":
                if len(path) >= best_len:
                    best_len = len(path)
                    best_action = "disallowed" if action == "disallow" else "allowed"
        return best_action

    matrix = {bot: _status_for_bot(bot) for bot in AI_BOTS}
    return {"aiCrawlerMatrix": matrix, "sitemaps": sitemaps, "groupCount": len(groups)}


def parse_sitemap_xml(xml_text: str) -> dict[str, Any]:
    """Extract sitemap type and up to 5 sample URLs from XML."""
    try:
        root = ET.fromstring(xml_text.strip())
    except ET.ParseError as exc:
        return {"validXml": False, "kind": "invalid", "urlCount": 0, "sampleUrls": [], "error": str(exc)}
    tag = root.tag.split("}")[-1].lower()
    locs = [el.text.strip() for el in root.iter() if el.tag.split("}")[-1].lower() == "loc" and el.text]
    return {
        "validXml": True,
        "kind": tag,
        "urlCount": len(locs),
        "sampleUrls": locs[:5],
        "error": "",
    }


def audit_robots_and_sitemap(url: str, *, sample_limit: int = 3, timeout: int = 8) -> dict[str, Any]:
    """Audit origin /robots.txt, AI crawler matrix, sitemap.xml & sample URL health."""
    parsed = urllib.parse.urlparse(url if "://" in url else f"https://{url}")
    origin = f"{parsed.scheme}://{parsed.netloc}"
    robots_url = f"{origin}/robots.txt"
    r_status, _, r_text = _fetch_text(robots_url, timeout=timeout)
    issues: list[str] = []
    score = 0

    if r_status == 200 and r_text.strip():
        score += 25
        rp = parse_robots_txt(r_text)
    else:
        issues.append(f"/robots.txt returned HTTP {r_status or 'error'}.")
        rp = {"aiCrawlerMatrix": {b: "allowed" for b in AI_BOTS}, "sitemaps": [], "groupCount": 0}

    matrix = rp["aiCrawlerMatrix"]
    allowed_ai = sum(1 for b in ("GPTBot", "OAI-SearchBot", "ClaudeBot", "PerplexityBot") if matrix.get(b) == "allowed")
    score += allowed_ai * 10  # up to 40
    if matrix.get("Googlebot") == "disallowed":
        issues.append("CRITICAL: Googlebot is disallowed on /.")
    else:
        score += 10
    for b in ("GPTBot", "OAI-SearchBot", "ClaudeBot", "PerplexityBot", "Google-Extended"):
        if matrix.get(b) == "disallowed":
            issues.append(f"AI crawler blocked: {b} disallowed on /.")

    sitemap_candidates = list(rp["sitemaps"]) or [f"{origin}/sitemap.xml"]
    sitemap_url = sitemap_candidates[0]
    s_status, _, s_text = _fetch_text(sitemap_url, timeout=timeout)
    s_info: dict[str, Any] = {"validXml": False, "kind": "missing", "urlCount": 0, "sampleUrls": []}
    if s_status == 200 and s_text.strip():
        s_info = parse_sitemap_xml(s_text)
        if s_info["validXml"]:
            score += 15
            if not rp["sitemaps"]:
                issues.append("Sitemap found at /sitemap.xml, but not declared in /robots.txt.")
        else:
            issues.append(f"Sitemap XML parse error at {sitemap_url}: {s_info.get('error', '')}")
    else:
        issues.append(f"Sitemap unreachable at {sitemap_url} (HTTP {s_status or 'error'}).")

    sample_checks: list[dict[str, Any]] = []
    if s_info["validXml"] and s_info["kind"] == "urlset":
        ok_count = 0
        for su in s_info["sampleUrls"][:sample_limit]:
            st, xrt = _head_status(su, timeout=5)
            noindex = bool(re.search(r"\bnoindex\b", xrt or "", re.I))
            if st == 200 and not noindex:
                ok_count += 1
            elif noindex:
                issues.append(f"Sitemap URL has X-Robots-Tag noindex conflict: {su}")
            elif st >= 400 or st == 0:
                issues.append(f"Sitemap sample URL returned HTTP {st or 'error'}: {su}")
            sample_checks.append({"url": su, "status": st, "xRobotsTag": xrt})
        if s_info["sampleUrls"][:sample_limit]:
            score += round(10 * ok_count / len(s_info["sampleUrls"][:sample_limit]))
    elif s_info["validXml"] and s_info["kind"] == "sitemapindex":
        score += 10

    score = min(100, score)
    grade = "A" if score >= 90 else "B" if score >= 75 else "C" if score >= 60 else "D" if score >= 45 else "F"
    return {
        "origin": origin,
        "score": score,
        "grade": grade,
        "robotsStatus": r_status,
        "aiCrawlerMatrix": matrix,
        "declaredSitemaps": rp["sitemaps"],
        "sitemapChecked": sitemap_url,
        "sitemapStatus": s_status,
        "sitemapKind": s_info["kind"],
        "sitemapUrlCount": s_info["urlCount"],
        "sampleChecks": sample_checks,
        "issues": issues[:20],
    }
