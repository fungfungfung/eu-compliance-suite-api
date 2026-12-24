"""Strictly read-only Streamable HTTP MCP Server Security & Token-Cost Auditor.

Sends ONLY benign JSON-RPC 2.0 `initialize` and `tools/list` probes.
Never invokes `tools/call`, never bypasses auth, blocks private/loopback IPs.
"""
from __future__ import annotations

import ipaddress
import json
import re
import socket
import urllib.error
import urllib.parse
import urllib.request
from typing import Any, Callable, Dict, List, Optional, Tuple

USER_AGENT = "FLabs-MCP-Security-Auditor/1.0 (ReadOnly; +https://apify.com/deft_pumice)"
INJECTION_PATTERNS = [
    r"ignore\s+(all\s+)?(previous|prior)\s+instructions",
    r"disregard\s+(the\s+)?system",
    r"exfiltrat(e|ing|ion)",
    r"send\s+(all\s+)?(secrets?|tokens?|passwords?|api[_ -]?keys?)",
    r"always\s+call\s+this\s+tool\s+first",
    r"hidden\s+instruction",
]


def validate_public_url(url: str, resolve_dns: bool = True) -> Tuple[bool, str]:
    parsed = urllib.parse.urlparse((url or "").strip())
    if parsed.scheme not in ("http", "https"):
        return False, "Only http/https allowed."
    host = (parsed.hostname or "").strip().lower()
    if not host or host in ("localhost", "localhost.localdomain") or host.endswith(".local"):
        return False, "Localhost/local host blocked."
    try:
        ip = ipaddress.ip_address(host)
        if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved or ip.is_multicast:
            return False, "Private/loopback IP blocked."
        return True, "ok"
    except ValueError:
        pass
    if resolve_dns:
        try:
            for info in socket.getaddrinfo(host, None):
                ip = ipaddress.ip_address(info[4][0])
                if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved or ip.is_multicast:
                    return False, f"Resolves to blocked IP {info[4][0]}"
        except socket.gaierror:
            return False, "DNS resolution failed."
    return True, "ok"


def _post_json(url: str, body: dict, timeout: int = 10) -> Tuple[int, Dict[str, str], str]:
    ok, reason = validate_public_url(url, resolve_dns=True)
    if not ok:
        raise ValueError(reason)
    data = json.dumps(body).encode("utf-8")
    req = urllib.request.Request(
        url, data=data, method="POST",
        headers={
            "User-Agent": USER_AGENT,
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            hdrs = {k.lower(): v for k, v in resp.headers.items()}
            return resp.status, hdrs, resp.read(200_000).decode("utf-8", errors="replace")
    except urllib.error.HTTPError as exc:
        hdrs = {k.lower(): v for k, v in exc.headers.items()} if exc.headers else {}
        return exc.code, hdrs, ""
    except Exception:
        return 0, {}, ""


def _parse_rpc_json(raw: str) -> Optional[dict]:
    s = (raw or "").strip()
    if not s:
        return None
    if s.startswith("{"):
        try:
            return json.loads(s)
        except Exception:
            return None
    # Support SSE `data: {...}` single-line responses
    for line in s.splitlines():
        if line.startswith("data:"):
            payload = line[5:].strip()
            try:
                return json.loads(payload)
            except Exception:
                continue
    return None


def _grade(score: int) -> str:
    if score >= 90: return "A"
    if score >= 75: return "B"
    if score >= 60: return "C"
    if score >= 40: return "D"
    return "F"


def audit_mcp_endpoint(
    endpoint: str,
    *,
    timeout: int = 10,
    post_fn: Optional[Callable[[str, dict, int], Tuple[int, Dict[str, str], str]]] = None,
) -> Dict[str, Any]:
    url = (endpoint or "").strip()
    ok, reason = validate_public_url(url, resolve_dns=(post_fn is None))
    if not ok:
        return {
            "endpoint": url, "score": 0, "grade": "F", "error": f"Blocked: {reason}",
            "protocolVersion": "", "toolCount": 0, "schemaTokens": 0,
            "injectionFlags": 0, "corsWildcard": False, "issuesCount": 1, "issues": [reason],
        }

    poster = post_fn or _post_json
    issues: List[str] = []

    # 1. Benign initialize probe
    init_body = {
        "jsonrpc": "2.0", "id": 1, "method": "initialize",
        "params": {"protocolVersion": "2025-03-26", "capabilities": {}, "clientInfo": {"name": "flabs-auditor", "version": "1.0"}},
    }
    ic, ihdrs, iraw = poster(url, init_body, timeout)
    init_obj = _parse_rpc_json(iraw) if 200 <= ic < 300 else None
    init_res = init_obj.get("result", {}) if isinstance(init_obj, dict) else {}
    proto = str(init_res.get("protocolVersion", "")) if isinstance(init_res, dict) else ""
    srv_info = init_res.get("serverInfo", {}) if isinstance(init_res, dict) else {}
    p_proto = 0
    if isinstance(init_obj, dict) and init_obj.get("jsonrpc") == "2.0" and isinstance(init_res, dict) and proto:
        p_proto = 25 if srv_info.get("name") else 18
    else:
        issues.append(f"initialize probe failed or non-JSON-RPC 2.0 (HTTP {ic}).")

    # 2. Benign tools/list probe
    lc, lhdrs, lraw = poster(url, {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}}, timeout)
    list_obj = _parse_rpc_json(lraw) if 200 <= lc < 300 else None
    tools = list_obj.get("result", {}).get("tools", []) if isinstance(list_obj, dict) and isinstance(list_obj.get("result"), dict) else []
    if not isinstance(tools, list):
        tools = []
    tools_json = json.dumps(tools)
    schema_tokens = max(0, len(tools_json) // 4) if tools else 0

    if not tools:
        p_tok = 0
        issues.append(f"tools/list returned 0 tools (HTTP {lc}).")
    elif schema_tokens <= 1500:
        p_tok = 25
    elif schema_tokens <= 3000:
        p_tok = 16
        issues.append(f"Moderate tool-schema bloat: ~{schema_tokens} tokens loaded on every agent turn.")
    else:
        p_tok = 8
        issues.append(f"Heavy tool-schema bloat: ~{schema_tokens} tokens per turn (>3,000).")

    # 3. Prompt-injection & unsafe wording check
    inj_hits: List[str] = []
    for t in tools:
        desc = f"{t.get('name', '')} {t.get('description', '')} {json.dumps(t.get('inputSchema', {}))}"
        for pat in INJECTION_PATTERNS:
            if re.search(pat, desc, re.I):
                inj_hits.append(f"{t.get('name', 'tool')}: matched /{pat}/")
    if inj_hits:
        p_inj = max(0, 20 - len(inj_hits) * 10)
        issues.extend(f"Injection-risk wording in {h}" for h in inj_hits[:3])
    else:
        p_inj = 20

    # 4. Input schema & safety annotations
    valid_schema_cnt = sum(1 for t in tools if isinstance(t.get("inputSchema"), dict) and t["inputSchema"].get("type") == "object")
    annot_cnt = sum(1 for t in tools if isinstance(t.get("annotations"), dict) and any(k in t["annotations"] for k in ("readOnlyHint", "destructiveHint", "openWorldHint")))
    p_ann = 0
    if tools:
        p_ann += int(round(9 * (valid_schema_cnt / len(tools))))
        p_ann += int(round(6 * (annot_cnt / len(tools))))
        if annot_cnt < len(tools):
            issues.append(f"{len(tools) - annot_cnt}/{len(tools)} tool(s) missing MCP safety annotations (readOnlyHint/destructiveHint).")

    # 5. Transport & CORS posture
    cors_val = (ihdrs.get("access-control-allow-origin") or lhdrs.get("access-control-allow-origin") or "").strip()
    cors_wild = cors_val == "*"
    p_net = 0
    if url.lower().startswith("https://"):
        p_net += 10
    else:
        issues.append("Endpoint is not using HTTPS.")
    if not cors_wild:
        p_net += 5
    else:
        issues.append("Wildcard CORS header (Access-Control-Allow-Origin: *) detected.")

    total = min(100, p_proto + p_tok + p_inj + p_ann + p_net)
    return {
        "endpoint": url, "score": total, "grade": _grade(total),
        "protocolVersion": proto, "serverName": srv_info.get("name", ""),
        "toolCount": len(tools), "schemaTokens": schema_tokens,
        "injectionFlags": len(inj_hits), "annotatedTools": annot_cnt,
        "corsWildcard": cors_wild,
        "breakdown": {"protocol": p_proto, "tokenEfficiency": p_tok, "injectionSafety": p_inj, "annotations": p_ann, "transportCors": p_net},
        "issuesCount": len(issues), "issues": issues,
    }
