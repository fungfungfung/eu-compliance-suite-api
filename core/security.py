"""Security helpers: SSRF URL validation and RapidAPI Proxy Secret verification."""

from __future__ import annotations

import hmac
import ipaddress
import os
import socket
from urllib.parse import urlparse

BLOCKED_HOSTNAMES: frozenset[str] = frozenset({
    "localhost",
    "localhost.localdomain",
    "ip6-localhost",
    "ip6-loopback",
    "metadata.google.internal",
    "metadata",
})


def _is_forbidden_ip(ip_str: str) -> bool:
    try:
        addr = ipaddress.ip_address(ip_str)
    except ValueError:
        return False
    return bool(
        addr.is_private
        or addr.is_loopback
        or addr.is_link_local
        or addr.is_multicast
        or addr.is_reserved
        or addr.is_unspecified
    )


def validate_public_url(url: str, *, resolve_dns: bool = False) -> tuple[bool, str]:
    """Ensure a target URL is a safe public http(s) endpoint (SSRF protection).

    Returns (is_valid, reason).
    """
    parsed = urlparse(url.strip())
    if parsed.scheme not in ("http", "https"):
        return False, "Only http:// and https:// URLs are permitted."

    host = (parsed.hostname or "").strip().lower()
    if not host:
        return False, "Missing hostname in URL."

    if host in BLOCKED_HOSTNAMES or host.endswith((".local", ".internal", ".localhost")):
        return False, f"Target host '{host}' is not publicly routable."

    if _is_forbidden_ip(host):
        return False, f"Target IP '{host}' is in a restricted/private network range."

    if resolve_dns:
        try:
            infos = socket.getaddrinfo(host, parsed.port or (443 if parsed.scheme == "https" else 80))
            for info in infos:
                resolved_ip = info[4][0]
                if _is_forbidden_ip(resolved_ip):
                    return False, f"Target host '{host}' resolved to restricted IP range."
        except socket.gaierror:
            return False, f"Could not resolve hostname '{host}'."

    return True, "ok"


def verify_rapidapi_secret(provided_secret: str | None) -> bool:
    """Validate X-RapidAPI-Proxy-Secret when RAPIDAPI_PROXY_SECRET env var is configured."""
    expected = os.environ.get("RAPIDAPI_PROXY_SECRET", "").strip()
    if not expected:
        return True
    if not provided_secret:
        return False
    return hmac.compare_digest(provided_secret.strip(), expected)
