"""Pure-stdlib OpenAPI 3.x / Swagger 2.0 linter & AI Agent tool-calling token cost estimator."""

from __future__ import annotations

import json
import ssl
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

USER_AGENT = "Mozilla/5.0 (compatible; FLabs-OpenAPI-Auditor/1.0; +https://apify.com/deft_pumice/mcp-server-security-auditor)"
HTTP_METHODS = {"get", "post", "put", "patch", "delete", "head", "options"}


def lint_openapi_spec(spec_url: str, spec: dict[str, Any]) -> dict[str, Any]:
    """Lint an OpenAPI 3.x / Swagger 2.0 dict and estimate AI tool-calling token cost."""
    is_oai3 = str(spec.get("openapi", "")).startswith("3.")
    is_sw2 = str(spec.get("swagger", "")).startswith("2.")
    raw_text = json.dumps(spec, separators=(",", ":"))
    est_tokens = max(1, round(len(raw_text) / 4))
    pretty_text = json.dumps(spec, indent=2)
    pretty_tokens = max(1, round(len(pretty_text) / 4))
    bloat_pct = round(100.0 * (1.0 - est_tokens / pretty_tokens), 1) if pretty_tokens else 0.0

    paths = spec.get("paths") or {}
    if not isinstance(paths, dict):
        paths = {}

    ops = 0
    miss_desc = 0
    miss_op_id = 0
    miss_resp = 0
    issues: list[str] = []

    if not (is_oai3 or is_sw2):
        issues.append("Missing valid 'openapi' (3.x) or 'swagger' (2.0) version field.")
    info = spec.get("info") or {}
    if not info.get("title") or not info.get("version"):
        issues.append("Spec info missing 'title' or 'version'.")
    has_security = bool(
        (spec.get("components") or {}).get("securitySchemes")
        or spec.get("securityDefinitions")
        or spec.get("security")
    )
    if not has_security:
        issues.append("No securitySchemes / securityDefinitions declared.")

    for path, item in paths.items():
        if not isinstance(item, dict):
            continue
        for m, op in item.items():
            if m.lower() not in HTTP_METHODS or not isinstance(op, dict):
                continue
            ops += 1
            if not (op.get("summary") or op.get("description")):
                miss_desc += 1
            if not op.get("operationId"):
                miss_op_id += 1
            if not op.get("responses"):
                miss_resp += 1

    if ops == 0:
        issues.append("No HTTP operations found under 'paths'.")
    if miss_desc:
        issues.append(f"{miss_desc}/{ops} operations lack summary/description (hurts LLM tool selection).")
    if miss_op_id:
        issues.append(f"{miss_op_id}/{ops} operations lack operationId (recommended for MCP/function calling).")
    if miss_resp:
        issues.append(f"{miss_resp}/{ops} operations lack response definitions.")

    score = 100
    if not (is_oai3 or is_sw2):
        score -= 30
    if ops == 0:
        score -= 40
    else:
        score -= round(25 * miss_desc / ops)
        score -= round(15 * miss_op_id / ops)
        score -= round(15 * miss_resp / ops)
    if not has_security:
        score -= 10
    score = max(0, min(100, score))
    grade = "A" if score >= 90 else "B" if score >= 75 else "C" if score >= 60 else "D" if score >= 45 else "F"
    return {
        "specUrl": spec_url,
        "format": f"OpenAPI {spec.get('openapi')}" if is_oai3 else (f"Swagger {spec.get('swagger')}" if is_sw2 else "unknown"),
        "title": str(info.get("title", "")),
        "version": str(info.get("version", "")),
        "score": score,
        "grade": grade,
        "pathCount": len(paths),
        "operationCount": ops,
        "missingDescriptions": miss_desc,
        "missingOperationIds": miss_op_id,
        "missingResponses": miss_resp,
        "hasSecuritySchemes": has_security,
        "minifiedTokensEst": est_tokens,
        "prettyWhitespaceBloatPct": bloat_pct,
        "issues": issues[:20],
    }


def audit_openapi_url(url: str, *, timeout: int = 8) -> dict[str, Any]:
    """Fetch an OpenAPI JSON URL (or probe common /openapi.json, /swagger.json paths)."""
    parsed = urllib.parse.urlparse(url if "://" in url else f"https://{url}")
    candidates = [url]
    if not parsed.path.lower().endswith(".json"):
        origin = f"{parsed.scheme}://{parsed.netloc}"
        candidates = [f"{origin}/openapi.json", f"{origin}/swagger.json", f"{origin}/v1/openapi.json"]
    ctx = ssl.create_default_context()
    last_err = "No OpenAPI JSON spec found."
    for cu in candidates:
        req = urllib.request.Request(cu, headers={"User-Agent": USER_AGENT, "Accept": "application/json,*/*"})
        try:
            with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
                data = json.loads(resp.read(2_000_000).decode("utf-8", errors="ignore"))
                if isinstance(data, dict) and ("openapi" in data or "swagger" in data or "paths" in data):
                    res = lint_openapi_spec(str(resp.url), data)
                    res["httpStatus"] = resp.status
                    return res
        except Exception as exc:
            last_err = f"{type(exc).__name__}: {exc}"
    return {"specUrl": url, "httpStatus": 0, "score": 0, "grade": "F", "operationCount": 0, "issues": [last_err]}
