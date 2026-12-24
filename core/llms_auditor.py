"""Pure-stdlib AI Search (GEO/AEO), llms.txt, AI-Bot & MCP Readiness Auditor.

Zero external dependencies; strict SSRF guard blocking private/loopback IPs.
"""
from __future__ import annotations

import ipaddress
import json
import re
import socket
import urllib.error
import urllib.parse
import urllib.request
from html.parser import HTMLParser
from typing import Any, Callable, Dict, List, Optional, Tuple

AI_BOTS = [
    "GPTBot",
    "OAI-SearchBot",
    "ClaudeBot",
    "anthropic-ai",
    "PerplexityBot",
    "Google-Extended",
    "Applebot-Extended",
    "CCBot",
]
USER_AGENT = "FLabs-AI-Search-Auditor/1.0 (+https://apify.com/deft_pumice)"


def normalize_url(raw: str) -> str:
    s = (raw or "").strip()
    if not s:
        return ""
    if not re.match(r"^https?://", s, re.I):
        s = "https://" + s
    return s


def validate_public_url(url: str, resolve_dns: bool = True) -> Tuple[bool, str]:
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme not in ("http", "https"):
        return False, "Only http/https schemes allowed."
    host = (parsed.hostname or "").strip().lower()
    if not host:
        return False, "Missing hostname."
    if host in ("localhost", "localhost.localdomain") or host.endswith(".local"):
        return False, "Localhost/local domains blocked."
    try:
        ip = ipaddress.ip_address(host)
        if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved or ip.is_multicast:
            return False, "Private/reserved IP blocked."
        return True, "ok"
    except ValueError:
        pass
    if resolve_dns:
        try:
            infos = socket.getaddrinfo(host, None)
            for info in infos:
                addr = info[4][0]
                ip = ipaddress.ip_address(addr)
                if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved or ip.is_multicast:
                    return False, f"Hostname resolves to blocked IP {addr}."
        except socket.gaierror:
            return False, "DNS resolution failed."
    return True, "ok"


def _fetch_text(url: str, timeout: int = 10, max_bytes: int = 250_000) -> Tuple[int, str, str]:
    ok, reason = validate_public_url(url, resolve_dns=True)
    if not ok:
        raise ValueError(f"Blocked URL: {reason}")
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "text/html,text/plain,application/json,*/*;q=0.8"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            final_url = resp.geturl()
            ctype = resp.headers.get("Content-Type", "")
            raw = resp.read(max_bytes)
            text = raw.decode("utf-8", errors="replace")
            return resp.status, ctype, text
    except urllib.error.HTTPError as exc:
        ctype = exc.headers.get("Content-Type", "") if exc.headers else ""
        try:
            text = exc.read(16_384).decode("utf-8", errors="replace")
        except Exception:
            text = ""
        return exc.code, ctype, text
    except Exception:
        return 0, "", ""


class _SignalParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self._skip_depth = 0
        self._in_ld = False
        self._ld_buf: List[str] = []
        self.json_ld_raw: List[str] = []
        self.og_tags: Dict[str, str] = {}
        self.meta_desc = ""
        self.canonical = ""
        self.md_alt = ""
        self.text_chunks: List[str] = []
        self.has_spa_root = False
        self.title = ""
        self._in_title = False

    def handle_starttag(self, tag: str, attrs: List[Tuple[str, Optional[str]]]) -> None:
        t = tag.lower()
        ad = {k.lower(): (v or "") for k, v in attrs}
        if t in ("script", "style", "noscript", "svg"):
            self._skip_depth += 1
            if t == "script" and "ld+json" in ad.get("type", "").lower():
                self._in_ld = True
                self._ld_buf = []
        elif t == "title":
            self._in_title = True
        elif t == "meta":
            name = ad.get("name", "").lower()
            prop = ad.get("property", "").lower()
            content = ad.get("content", "").strip()
            if name == "description" and content:
                self.meta_desc = content
            if prop.startswith("og:") and content:
                self.og_tags[prop] = content
        elif t == "link":
            rel = ad.get("rel", "").lower()
            href = ad.get("href", "").strip()
            ltype = ad.get("type", "").lower()
            if "canonical" in rel and href:
                self.canonical = href
            if "alternate" in rel and "markdown" in ltype and href:
                self.md_alt = href
        elif t == "div" and ad.get("id", "").lower() in ("root", "app", "__next", "__nuxt"):
            self.has_spa_root = True

    def handle_endtag(self, tag: str) -> None:
        t = tag.lower()
        if t in ("script", "style", "noscript", "svg"):
            if t == "script" and self._in_ld:
                self.json_ld_raw.append("".join(self._ld_buf).strip())
                self._in_ld = False
            self._skip_depth = max(0, self._skip_depth - 1)
        elif t == "title":
            self._in_title = False

    def handle_data(self, data: str) -> None:
        if self._in_ld:
            self._ld_buf.append(data)
            return
        if self._in_title:
            self.title += data
        if self._skip_depth == 0:
            s = data.strip()
            if s:
                self.text_chunks.append(s)


def parse_ai_bots_robots(robots_text: str) -> Dict[str, str]:
    """Parse robots.txt for AI crawlers. Specific user-agent overrides '*'."""
    groups: Dict[str, List[Tuple[str, str]]] = {}
    current_agents: List[str] = []
    for raw_line in (robots_text or "").splitlines():
        line = raw_line.split("#", 1)[0].strip()
        if not line or ":" not in line:
            continue
        k, v = line.split(":", 1)
        key = k.strip().lower()
        val = v.strip()
        if key == "user-agent":
            if current_agents and groups.get(current_agents[-1]):
                current_agents = []
            ag = val.lower()
            current_agents.append(ag)
            groups.setdefault(ag, [])
        elif key in ("allow", "disallow") and current_agents:
            for ag in current_agents:
                groups.setdefault(ag, []).append((key, val))

    def eval_rules(rules: List[Tuple[str, str]]) -> Optional[str]:
        if not rules:
            return None
        # Check root path '/' rule precedence (Allow: / vs Disallow: /)
        dis_root = any(k == "disallow" and v == "/" for k, v in rules)
        allow_root = any(k == "allow" and v == "/" for k, v in rules)
        if allow_root and not dis_root:
            return "ALLOWED"
        if dis_root and not allow_root:
            return "DISALLOWED"
        if any(k == "disallow" and v == "" for k, v in rules):
            return "ALLOWED"
        if dis_root and allow_root:
            return "ALLOWED"
        return "ALLOWED"

    wildcard_status = eval_rules(groups.get("*", []))
    result: Dict[str, str] = {}
    for bot in AI_BOTS:
        bl = bot.lower()
        if bl in groups:
            st = eval_rules(groups[bl])
            result[bot] = st or "ALLOWED"
        elif wildcard_status is not None:
            result[bot] = wildcard_status
        else:
            result[bot] = "UNSPECIFIED"
    return result


def _is_html_fallback(ctype: str, text: str) -> bool:
    cl = (ctype or "").lower()
    tl = (text or "").lstrip()[:200].lower()
    return ("text/html" in cl) or tl.startswith("<!doctype html") or tl.startswith("<html")


def _extract_schema_types(ld_list: List[str]) -> List[str]:
    types: List[str] = []
    for raw in ld_list:
        try:
            obj = json.loads(raw)
        except Exception:
            continue
        nodes = obj if isinstance(obj, list) else (obj.get("@graph", [obj]) if isinstance(obj, dict) else [])
        if not isinstance(nodes, list):
            nodes = [obj]
        for node in nodes:
            if isinstance(node, dict) and "@type" in node:
                t = node["@type"]
                if isinstance(t, list):
                    types.extend(str(x) for x in t)
                else:
                    types.append(str(t))
    return sorted(set(types))


def _grade(score: int) -> str:
    if score >= 90:
        return "A"
    if score >= 75:
        return "B"
    if score >= 60:
        return "C"
    if score >= 40:
        return "D"
    return "F"


def audit_site(
    raw_url: str,
    *,
    check_llms_full: bool = True,
    check_mcp_discovery: bool = True,
    timeout: int = 10,
    fetch_fn: Optional[Callable[[str, int], Tuple[int, str, str]]] = None,
) -> Dict[str, Any]:
    url = normalize_url(raw_url)
    ok, reason = validate_public_url(url, resolve_dns=(fetch_fn is None))
    if not ok:
        return {
            "url": url,
            "score": 0,
            "grade": "F",
            "error": f"Blocked URL: {reason}",
            "llmsTxtStatus": "BLOCKED",
            "aiBotsAllowed": 0,
            "aiBotsBlocked": 0,
            "jsonLdCount": 0,
            "wordCount": 0,
            "mcpReady": False,
            "issuesCount": 1,
            "issues": [f"URL rejected: {reason}"],
        }

    fetcher = fetch_fn or _fetch_text
    parsed = urllib.parse.urlparse(url)
    origin = f"{parsed.scheme}://{parsed.netloc}"

    issues: List[str] = []
    # 1. Fetch homepage
    home_code, home_ctype, home_html = fetcher(url, timeout)
    parser = _SignalParser()
    if home_code and 200 <= home_code < 400 and home_html:
        try:
            parser.feed(home_html)
        except Exception:
            pass
    else:
        issues.append(f"Homepage returned HTTP {home_code}.")

    # 2. /llms.txt & /llms-full.txt (25 pts)
    p_llms = 0
    l_code, l_ctype, l_text = fetcher(f"{origin}/llms.txt", timeout)
    llms_status = "MISSING"
    llms_tokens = 0
    llms_links = 0
    if l_code == 200 and l_text.strip():
        if _is_html_fallback(l_ctype, l_text):
            llms_status = "HTML_FALLBACK_TRAP"
            issues.append("/llms.txt returns HTTP 200 HTML instead of plain Markdown (SPA fallback trap).")
        else:
            llms_status = "OK"
            llms_tokens = max(1, len(l_text) // 4)
            llms_links = len(re.findall(r"\[[^\]]+\]\(https?://", l_text))
            p_llms += 12
            if re.search(r"^#\s+\S+", l_text, re.M):
                p_llms += 4
            if llms_links >= 1:
                p_llms += 4
    else:
        issues.append("Missing /llms.txt file (HTTP 200 Markdown recommended for LLM discovery).")

    llms_full_ok = False
    if check_llms_full:
        lf_code, lf_ctype, lf_text = fetcher(f"{origin}/llms-full.txt", timeout)
        if lf_code == 200 and lf_text.strip() and not _is_html_fallback(lf_ctype, lf_text):
            llms_full_ok = True
            p_llms += 5
        else:
            issues.append("Optional /llms-full.txt not found (recommended for deep docs grounding).")
    else:
        p_llms = min(25, int(round(p_llms * 1.25)))

    # 3. AI-Bot robots.txt (25 pts)
    r_code, _, r_text = fetcher(f"{origin}/robots.txt", timeout)
    bot_matrix = parse_ai_bots_robots(r_text if r_code == 200 else "")
    allowed_cnt = sum(1 for v in bot_matrix.values() if v == "ALLOWED")
    blocked_cnt = sum(1 for v in bot_matrix.values() if v == "DISALLOWED")
    unspec_cnt = sum(1 for v in bot_matrix.values() if v == "UNSPECIFIED")
    if blocked_cnt == 0:
        p_bots = 25 if allowed_cnt > 0 else 20
    else:
        ratio = (allowed_cnt + unspec_cnt) / max(len(AI_BOTS), 1)
        p_bots = int(round(25 * ratio))
        blocked_names = [b for b, st in bot_matrix.items() if st == "DISALLOWED"]
        issues.append(f"robots.txt blocks AI crawler(s): {', '.join(blocked_names[:5])}.")

    # 4. Structured Data & Citation Signals (20 pts)
    schema_types = _extract_schema_types(parser.json_ld_raw)
    p_struct = 0
    if schema_types:
        p_struct += 10
    else:
        issues.append("No valid JSON-LD structured data (application/ld+json) detected.")
    if len(parser.og_tags) >= 2:
        p_struct += 4
    if parser.meta_desc:
        p_struct += 3
    if parser.canonical:
        p_struct += 3

    # 5. Static Crawler Readability (15 pts)
    visible_text = " ".join(parser.text_chunks)
    words = len(re.findall(r"[A-Za-z0-9\u4e00-\u9fff]+", visible_text))
    empty_spa = parser.has_spa_root and words < 120
    if words >= 200:
        p_read = 15
    elif words >= 80:
        p_read = 10
    elif words >= 20:
        p_read = 5
    else:
        p_read = 0
    if empty_spa:
        issues.append("Empty SPA shell detected (<120 static words); AI crawlers that skip JS may see blank content.")

    # 6. Agent & MCP Discovery (15 pts)
    mcp_endpoints: List[str] = []
    p_mcp = 0
    if check_mcp_discovery:
        for ep in ("/.well-known/mcp.json", "/.well-known/ai-plugin.json", "/mcp"):
            ec, ect, et = fetcher(f"{origin}{ep}", timeout)
            if ec == 200 and et.strip() and not _is_html_fallback(ect, et):
                mcp_endpoints.append(ep)
        if mcp_endpoints:
            p_mcp += 10
        else:
            issues.append("No /.well-known/mcp.json, ai-plugin.json, or /mcp discovery endpoint detected.")
        if parser.md_alt:
            p_mcp += 5
    else:
        p_mcp = 5 if parser.md_alt else 0

    total = min(100, p_llms + p_bots + p_struct + p_read + p_mcp)
    return {
        "url": url,
        "score": total,
        "grade": _grade(total),
        "breakdown": {
            "llmsTxt": p_llms,
            "aiBotsRobots": p_bots,
            "structuredData": p_struct,
            "staticReadability": p_read,
            "mcpDiscovery": p_mcp,
        },
        "llmsTxtStatus": llms_status,
        "llmsTxtTokens": llms_tokens,
        "llmsTxtLinks": llms_links,
        "llmsFullFound": llms_full_ok,
        "aiBotsAllowed": allowed_cnt,
        "aiBotsBlocked": blocked_cnt,
        "aiBotsMatrix": bot_matrix,
        "jsonLdCount": len(schema_types),
        "schemaTypes": schema_types,
        "wordCount": words,
        "isEmptySpaShell": empty_spa,
        "markdownAlternate": bool(parser.md_alt),
        "mcpReady": bool(mcp_endpoints),
        "mcpEndpoints": mcp_endpoints,
        "issuesCount": len(issues),
        "issues": issues,
    }
