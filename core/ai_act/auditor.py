"""Core EU AI Act Article 50 HTML & policy compliance auditing engine.

Designed with zero dependency on Apify SDK so it can run standalone via CLI,
in unit tests, or inside the Apify Actor runtime.
"""

from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any
from urllib.parse import urljoin, urlparse

from bs4 import BeautifulSoup

from .signatures import (
    AI_GENERATOR_KEYWORDS,
    ALL_VENDOR_SIGNATURES,
    CHATBOT_DISCLOSURE_PATTERNS,
    EDITORIAL_OVERSIGHT_PATTERNS,
    EMOTION_BIOMETRIC_DISCLOSURE_PATTERNS,
    IPTC_SYNTHETIC_SOURCE_VALUES,
    MACHINE_READABLE_AI_META_NAMES,
    POLICY_AI_MENTION_PATTERNS,
    POLICY_LINK_KEYWORDS,
    PUBLIC_INTEREST_SCHEMA_TYPES,
    REGULATION_METADATA,
    SYNTHETIC_CONTENT_LABEL_PATTERNS,
    VendorSignature,
)


@dataclass
class AuditFinding:
    """A single actionable EU AI Act Article 50 finding."""

    code: str
    article: str
    severity: str  # "critical" | "high" | "medium" | "low" | "info"
    title: str
    description: str
    remediation: str
    evidence: list[str] = field(default_factory=list)


def normalize_url(raw_url: str) -> str:
    """Normalize a user-supplied URL to include an explicit https scheme."""
    cleaned = raw_url.strip()
    if not cleaned:
        return ""
    if not re.match(r"^https?://", cleaned, re.IGNORECASE):
        cleaned = f"https://{cleaned}"
    return cleaned


def _extract_snippet(text: str, match: re.Match[str], radius: int = 60) -> str:
    start = max(0, match.start() - radius)
    end = min(len(text), match.end() + radius)
    snippet = re.sub(r"\s+", " ", text[start:end]).strip()
    return snippet[:180]


def _find_pattern_matches(
    text: str,
    patterns: tuple[re.Pattern[str], ...],
    max_matches: int = 3,
) -> list[str]:
    snippets: list[str] = []
    for pat in patterns:
        m = pat.search(text)
        if m:
            snippets.append(_extract_snippet(text, m))
            if len(snippets) >= max_matches:
                break
    return snippets


def _parse_json_ld(soup: BeautifulSoup) -> list[dict[str, Any]]:
    objects: list[dict[str, Any]] = []
    for script in soup.find_all("script", attrs={"type": re.compile(r"application/ld\+json", re.I)}):
        raw = (script.string or script.get_text() or "").strip()
        if not raw:
            continue
        try:
            parsed = json.loads(raw)
        except json.JSONDecodeError:
            continue

        def _collect(node: Any) -> None:
            if isinstance(node, dict):
                objects.append(node)
                if "@graph" in node and isinstance(node["@graph"], list):
                    for item in node["@graph"]:
                        _collect(item)
            elif isinstance(node, list):
                for item in node:
                    _collect(item)

        _collect(parsed)
    return objects


def discover_policy_links(base_url: str, html: str, max_links: int = 3) -> list[str]:
    """Extract same-domain Privacy Policy, Terms, or AI Disclosure links."""
    soup = BeautifulSoup(html, "lxml")
    base_host = urlparse(base_url).netloc.lower()
    candidates: list[tuple[int, str]] = []
    seen: set[str] = set()

    for a in soup.find_all("a", href=True):
        href = str(a["href"]).strip()
        if not href or href.startswith(("#", "mailto:", "tel:", "javascript:")):
            continue
        full_url = urljoin(base_url, href)
        parsed = urlparse(full_url)
        if parsed.scheme not in ("http", "https"):
            continue
        if parsed.netloc.lower() != base_host:
            continue

        canonical = f"{parsed.scheme}://{parsed.netloc}{parsed.path}"
        if canonical in seen or canonical.rstrip("/") == base_url.rstrip("/"):
            continue

        link_text = (a.get_text(" ", strip=True) or "").lower()
        path_lower = parsed.path.lower()
        combined = f"{path_lower} {link_text}"

        score = 0
        if "ai-policy" in combined or "ai-disclosure" in combined or "ai transparency" in combined:
            score = 100
        elif "privacy" in combined or "datenschutz" in combined or "confidentialite" in combined:
            score = 80
        elif any(kw in combined for kw in POLICY_LINK_KEYWORDS):
            score = 50

        if score > 0:
            seen.add(canonical)
            candidates.append((score, full_url))

    candidates.sort(key=lambda x: x[0], reverse=True)
    return [u for _, u in candidates[:max_links]]


def _detect_vendors(html: str, soup: BeautifulSoup) -> dict[str, list[dict[str, Any]]]:
    """Detect third-party AI chatbots, synthetic media embeds, and emotion/biometric SDKs."""
    # Combine script src, iframe src, custom tags, and raw HTML for comprehensive matching
    surface_parts = [html]
    for tag in soup.find_all(["script", "iframe", "link"]):
        for attr in ("src", "href", "data-src"):
            val = tag.get(attr)
            if val:
                surface_parts.append(str(val))
    combined = "\n".join(surface_parts)

    grouped: dict[str, list[dict[str, Any]]] = {
        "chatbot": [],
        "synthetic_media": [],
        "emotion_biometric": [],
    }
    seen_names: set[str] = set()

    for sig in ALL_VENDOR_SIGNATURES:
        if sig.name in seen_names:
            continue
        for pat in sig.patterns:
            m = pat.search(combined)
            if m:
                seen_names.add(sig.name)
                grouped[sig.category].append(
                    {
                        "vendor": sig.name,
                        "article": sig.article,
                        "matched": m.group(0)[:120],
                        "notes": sig.notes,
                    }
                )
                break

    return grouped


def _inspect_machine_readable_markings(
    soup: BeautifulSoup,
    json_ld_objects: list[dict[str, Any]],
) -> dict[str, Any]:
    """Check HTML meta tags, JSON-LD IPTC digitalSourceType, and C2PA references."""
    meta_signals: list[str] = []
    generator_ai_signals: list[str] = []
    c2pa_signals: list[str] = []
    iptc_signals: list[str] = []
    public_interest_types: list[str] = []

    for meta in soup.find_all("meta"):
        name = (meta.get("name") or meta.get("property") or "").strip().lower()
        content = (meta.get("content") or "").strip()
        if not name or not content:
            continue
        if name in MACHINE_READABLE_AI_META_NAMES:
            meta_signals.append(f"meta[{name}]={content[:80]}")
        if name == "generator" and any(k in content.lower() for k in AI_GENERATOR_KEYWORDS):
            generator_ai_signals.append(f"meta[generator]={content[:80]}")
        if "c2pa" in name or "c2pa" in content.lower():
            c2pa_signals.append(f"meta[{name}]={content[:80]}")

    for link in soup.find_all("link", href=True):
        rel = " ".join(link.get("rel", [])).lower() if isinstance(link.get("rel"), list) else str(link.get("rel", "")).lower()
        href = str(link["href"])
        if "c2pa" in rel or "c2pa" in href.lower() or "content-credentials" in rel:
            c2pa_signals.append(f"link[rel={rel}]={href[:100]}")

    # Check data attributes on images/videos for C2PA or AI source metadata
    media_total = 0
    media_with_ai_hint = 0
    media_with_disclosure = 0
    for media in soup.find_all(["img", "video", "audio"]):
        media_total += 1
        attrs_blob = " ".join(
            f"{k}={v}" for k, v in media.attrs.items() if isinstance(v, (str, list))
        ).lower()
        if any(tok in attrs_blob for tok in ("c2pa", "data-ai-generated", "content-credentials", "iptc")):
            c2pa_signals.append(f"<{media.name}> attribute signal")
            media_with_disclosure += 1
        alt_or_title = f"{media.get('alt', '')} {media.get('title', '')}"
        if any(pat.search(alt_or_title) for pat in SYNTHETIC_CONTENT_LABEL_PATTERNS):
            media_with_disclosure += 1
        if any(k in attrs_blob for k in ("midjourney", "dalle", "dall-e", "stable-diffusion", "ai-avatar", "synthesia", "heygen")):
            media_with_ai_hint += 1

    # Inspect JSON-LD schemas
    for obj in json_ld_objects:
        raw_type = obj.get("@type")
        types = [raw_type] if isinstance(raw_type, str) else (raw_type if isinstance(raw_type, list) else [])
        for t in types:
            if isinstance(t, str) and t.lower() in PUBLIC_INTEREST_SCHEMA_TYPES:
                public_interest_types.append(t)

        serialized = json.dumps(obj, ensure_ascii=False).lower()
        for iptc_val in IPTC_SYNTHETIC_SOURCE_VALUES:
            if iptc_val in serialized:
                iptc_signals.append(iptc_val)
        if "digitalsourcetype" in serialized and not iptc_signals:
            iptc_signals.append("digitalSourceType field present")

    return {
        "has_machine_readable_marking": bool(meta_signals or c2pa_signals or iptc_signals),
        "meta_signals": meta_signals[:5],
        "c2pa_signals": c2pa_signals[:5],
        "iptc_signals": list(dict.fromkeys(iptc_signals))[:5],
        "generator_ai_signals": generator_ai_signals[:3],
        "public_interest_schema_types": list(dict.fromkeys(public_interest_types)),
        "media_total": media_total,
        "media_with_ai_hint": media_with_ai_hint,
        "media_with_disclosure": media_with_disclosure,
    }


def _score_to_grade(score: int) -> tuple[str, str]:
    if score >= 90:
        return "A", "low"
    if score >= 75:
        return "B", "low"
    if score >= 60:
        return "C", "medium"
    if score >= 40:
        return "D", "high"
    return "F", "critical"


def audit_html(
    url: str,
    html: str,
    *,
    http_status: int = 200,
    policy_pages: list[dict[str, str]] | None = None,
    compact_output: bool = True,
) -> dict[str, Any]:
    """Run a full EU AI Act Article 50 compliance audit on fetched HTML and optional policy pages.

    Args:
        url: Target website URL.
        html: Main page HTML content.
        http_status: HTTP status code returned for the main page.
        policy_pages: Optional list of dicts with keys {"url": str, "html": str} for linked legal pages.
        compact_output: When True, minimizes token footprint for MCP / AI agent callers.

    Returns:
        Structured JSON-serializable audit report dict.
    """
    soup = BeautifulSoup(html, "lxml")

    # Remove script/style noise when extracting human-visible text
    visible_soup = BeautifulSoup(html, "lxml")
    for noisy in visible_soup(["script", "style", "noscript"]):
        noisy.decompose()
    visible_text = re.sub(r"\s+", " ", visible_soup.get_text(" ", strip=True))
    word_count = len(visible_text.split())

    # Detect SPA shell (minimal server-rendered text)
    is_spa_shell = word_count < 40 and bool(
        re.search(r"id=[\"'](?:root|app|__next|__nuxt)[\"']", html, re.I)
    )

    vendors = _detect_vendors(html, soup)
    json_ld = _parse_json_ld(soup)
    markings = _inspect_machine_readable_markings(soup, json_ld)

    # Human-visible disclosure checks on the main page
    chatbot_disclosures = _find_pattern_matches(visible_text, CHATBOT_DISCLOSURE_PATTERNS)
    synthetic_labels = _find_pattern_matches(visible_text, SYNTHETIC_CONTENT_LABEL_PATTERNS)
    editorial_oversight = _find_pattern_matches(visible_text, EDITORIAL_OVERSIGHT_PATTERNS)
    emotion_disclosures = _find_pattern_matches(visible_text, EMOTION_BIOMETRIC_DISCLOSURE_PATTERNS)

    # Also inspect inline widget configs (e.g., welcome messages embedded in JS)
    inline_scripts = "\n".join(s.get_text(" ") for s in soup.find_all("script") if not s.get("src"))
    if not chatbot_disclosures and inline_scripts:
        chatbot_disclosures = _find_pattern_matches(inline_scripts, CHATBOT_DISCLOSURE_PATTERNS)

    # Inspect linked Privacy / Legal / AI Policy pages for the "Privacy Policy Fallacy"
    policy_ai_mentions: list[dict[str, Any]] = []
    for p in policy_pages or []:
        p_soup = BeautifulSoup(p.get("html", ""), "lxml")
        for noisy in p_soup(["script", "style", "noscript"]):
            noisy.decompose()
        p_text = re.sub(r"\s+", " ", p_soup.get_text(" ", strip=True))
        matches = _find_pattern_matches(p_text, POLICY_AI_MENTION_PATTERNS, max_matches=2)
        if matches:
            policy_ai_mentions.append({"url": p.get("url", ""), "matches": matches})

    findings: list[AuditFinding] = []
    score = 100

    chatbots = vendors["chatbot"]
    synthetic_tools = vendors["synthetic_media"]
    emotion_tools = vendors["emotion_biometric"]

    privacy_policy_fallacy = False

    # ------------------------------------------------------------------
    # Rule 1: Article 50(1) - Direct AI Interaction (Chatbots/Voicebots)
    # ------------------------------------------------------------------
    if chatbots:
        vendor_names = [c["vendor"] for c in chatbots]
        if not chatbot_disclosures:
            score -= 35
            findings.append(
                AuditFinding(
                    code="ART50_1_UNDISCLOSED_AI_CHATBOT",
                    article="Article 50(1)",
                    severity="critical",
                    title="AI chatbot / messaging widget detected without upfront AI disclosure",
                    description=(
                        f"Detected interactive chat/AI widget ({', '.join(vendor_names)}) on the page, "
                        "but found no clear, upfront disclosure informing visitors they are interacting "
                        "with an AI system."
                    ),
                    remediation=(
                        "Display an unmistakable disclosure before or at the start of the conversation "
                        "(e.g., 'You are chatting with an AI virtual assistant'). Do not rely on "
                        "disclaimers buried in the Privacy Policy."
                    ),
                    evidence=[f"{c['vendor']}: {c['matched']}" for c in chatbots[:3]],
                )
            )
            if policy_ai_mentions:
                privacy_policy_fallacy = True
                score -= 10
                findings.append(
                    AuditFinding(
                        code="ART50_1_PRIVACY_POLICY_FALLACY",
                        article="Article 50(1)",
                        severity="high",
                        title="Privacy Policy Fallacy: AI disclosed only in legal pages, not at interaction point",
                        description=(
                            "AI usage is referenced in a linked Privacy/Terms page, but no upfront notice "
                            "was detected on the page hosting the chatbot widget. Under EU AI Act Article 50(1), "
                            "burying AI disclosures in legal policies does not satisfy point-of-interaction transparency."
                        ),
                        remediation=(
                            "Surface the AI interaction notice directly inside the chat launcher greeting "
                            "or immediately adjacent to the interactive widget."
                        ),
                        evidence=[m["url"] for m in policy_ai_mentions[:2]],
                    )
                )
        else:
            findings.append(
                AuditFinding(
                    code="ART50_1_CHATBOT_DISCLOSURE_FOUND",
                    article="Article 50(1)",
                    severity="info",
                    title="Upfront AI chatbot disclosure signal detected",
                    description=(
                        f"Detected chat/AI widget ({', '.join(vendor_names)}) alongside visible AI "
                        "disclosure text. Manually verify the notice is immediately visible before first input."
                    ),
                    remediation="Ensure the notice remains prominent across mobile viewports and localized EU languages.",
                    evidence=chatbot_disclosures[:2],
                )
            )

    # ------------------------------------------------------------------
    # Rule 2: Article 50(3) - Emotion Recognition / Biometric Inference
    # ------------------------------------------------------------------
    if emotion_tools:
        vendor_names = [e["vendor"] for e in emotion_tools]
        if not emotion_disclosures:
            score -= 40
            findings.append(
                AuditFinding(
                    code="ART50_3_UNDISCLOSED_EMOTION_BIOMETRIC",
                    article="Article 50(3)",
                    severity="critical",
                    title="Emotion recognition or biometric categorization SDK detected without upfront notice",
                    description=(
                        f"Detected biometric/emotion analysis technology ({', '.join(vendor_names)}) "
                        "without a clear upfront disclosure to natural persons."
                    ),
                    remediation=(
                        "Verify the use case is not prohibited under Article 5 (e.g., workplace/education "
                        "emotion recognition) and present an explicit Article 50(3) notice plus GDPR consent prior to activation."
                    ),
                    evidence=[f"{e['vendor']}: {e['matched']}" for e in emotion_tools[:3]],
                )
            )
        else:
            findings.append(
                AuditFinding(
                    code="ART50_3_EMOTION_NOTICE_FOUND",
                    article="Article 50(3)",
                    severity="low",
                    title="Emotion/biometric SDK detected with disclosure language present",
                    description=(
                        f"Detected {', '.join(vendor_names)} with related disclosure text. Confirm notice "
                        "appears strictly prior to camera/sensor exposure and complies with GDPR."
                    ),
                    remediation="Maintain audit logs of pre-exposure notices and verify Article 5 exclusions.",
                    evidence=emotion_disclosures[:2],
                )
            )

    # ------------------------------------------------------------------
    # Rule 3: Article 50(4) & 50(2) - Synthetic Media / Deepfake Embeds
    # ------------------------------------------------------------------
    has_synthetic_indicators = bool(synthetic_tools) or markings["media_with_ai_hint"] > 0
    if has_synthetic_indicators:
        tool_names = [s["vendor"] for s in synthetic_tools] or ["AI-named media assets"]
        if not synthetic_labels and markings["media_with_disclosure"] == 0:
            score -= 30
            findings.append(
                AuditFinding(
                    code="ART50_4_UNLABELED_SYNTHETIC_MEDIA",
                    article="Article 50(4)",
                    severity="high",
                    title="Synthetic media / AI avatar detected without visible AI disclosure label",
                    description=(
                        f"Detected synthetic media embeds or AI-generated asset hints ({', '.join(tool_names)}), "
                        "but no clear human-readable disclosure label was found on the page."
                    ),
                    remediation=(
                        "Add a clear, visible label directly adjacent to synthetic avatars, videos, audio, "
                        "or realistic AI-generated images (e.g., 'AI-generated video/image')."
                    ),
                    evidence=[f"{s['vendor']}: {s['matched']}" for s in synthetic_tools[:3]],
                )
            )
        if not markings["has_machine_readable_marking"]:
            score -= 15
            findings.append(
                AuditFinding(
                    code="ART50_2_MISSING_MACHINE_READABLE_MARKING",
                    article="Article 50(2)",
                    severity="medium",
                    title="No machine-readable AI provenance metadata detected (C2PA / IPTC / meta)",
                    description=(
                        "Synthetic content indicators were found, but no machine-readable provenance signals "
                        "(C2PA Content Credentials, IPTC digitalSourceType, or AI disclosure meta tags) were detected. "
                        "The grace period for pre-existing systems ended on December 2, 2026."
                    ),
                    remediation=(
                        "Embed C2PA Content Credentials into synthetic media files and declare IPTC "
                        "digitalSourceType ('trainedAlgorithmicMedia') in JSON-LD / page metadata."
                    ),
                    evidence=tool_names[:3],
                )
            )

    # ------------------------------------------------------------------
    # Rule 4: Article 50(4) - Public-Interest Text & AI Generation Signals
    # ------------------------------------------------------------------
    if markings["public_interest_schema_types"]:
        if markings["generator_ai_signals"] and not (synthetic_labels or editorial_oversight):
            score -= 20
            findings.append(
                AuditFinding(
                    code="ART50_4_PUBLIC_INTEREST_AI_TEXT",
                    article="Article 50(4)",
                    severity="high",
                    title="Public-interest content page shows AI generator signals without disclosure or editorial oversight notice",
                    description=(
                        f"Page declares public-interest schema ({', '.join(markings['public_interest_schema_types'])}) "
                        "and contains AI generator metadata, but lacks either an AI-generated text disclosure or "
                        "a human editorial review/responsibility statement."
                    ),
                    remediation=(
                        "Either clearly label the text as AI-generated/manipulated, or establish and state "
                        "human editorial review and natural/legal person editorial responsibility (Article 50(4))."
                    ),
                    evidence=markings["generator_ai_signals"],
                )
            )
        elif not editorial_oversight and not synthetic_labels:
            findings.append(
                AuditFinding(
                    code="ART50_4_PUBLIC_INTEREST_ADVISORY",
                    article="Article 50(4)",
                    severity="info",
                    title="Public-interest content detected: ensure editorial oversight if AI assists drafting",
                    description=(
                        f"Page uses schema {', '.join(markings['public_interest_schema_types'])}. "
                        "If AI is used to draft or edit articles on matters of public interest, Article 50(4) "
                        "requires either an AI label or documented human editorial control."
                    ),
                    remediation="Publish an editorial policy clarifying human review responsibility for public-interest articles.",
                    evidence=markings["public_interest_schema_types"],
                )
            )

    # ------------------------------------------------------------------
    # Rule 5: Technical caveat for JS-only SPA shells
    # ------------------------------------------------------------------
    if is_spa_shell:
        findings.append(
            AuditFinding(
                code="TECH_JS_SPA_DETECTED",
                article="Technical Note",
                severity="info",
                title="Client-side rendered SPA shell detected (limited static HTML visibility)",
                description=(
                    f"Only {word_count} server-rendered words were found. Chatbots or disclosures loaded "
                    "exclusively via client-side JavaScript after hydration may not appear in static HTTP inspection."
                ),
                remediation="Ensure AI disclosures are also accessible in initial HTML/SSR markup for accessibility and crawler transparency.",
                evidence=[f"server_rendered_words={word_count}"],
            )
        )

    score = max(0, min(100, score))
    grade, risk_level = _score_to_grade(score)

    # Build structured report (low-token compact vs full detail)
    serialized_findings = []
    for f in findings:
        item = asdict(f)
        if compact_output:
            item["evidence"] = item["evidence"][:2]
        serialized_findings.append(item)

    report: dict[str, Any] = {
        "url": url,
        "status": "ok",
        "http_status": http_status,
        "audited_at": datetime.now(timezone.utc).isoformat(),
        "compliance_score": score,
        "grade": grade,
        "risk_level": risk_level,
        "ai_chatbots_detected": [c["vendor"] for c in chatbots],
        "synthetic_media_tools_detected": [s["vendor"] for s in synthetic_tools],
        "emotion_biometric_tools_detected": [e["vendor"] for e in emotion_tools],
        "upfront_chatbot_disclosure_found": bool(chatbot_disclosures),
        "synthetic_content_label_found": bool(synthetic_labels or markings["media_with_disclosure"] > 0),
        "machine_readable_ai_marking_found": markings["has_machine_readable_marking"],
        "privacy_policy_fallacy": privacy_policy_fallacy,
        "findings_count": len([f for f in findings if f.severity in ("critical", "high", "medium")]),
        "findings": serialized_findings,
        "regulation": {
            "name": REGULATION_METADATA["regulation"],
            "article": "Article 50",
            "enforced_since": REGULATION_METADATA["enforced_since"],
            "max_penalty": REGULATION_METADATA["max_penalty"],
        },
    }

    if not compact_output:
        report["details"] = {
            "server_rendered_words": word_count,
            "is_spa_shell": is_spa_shell,
            "vendors_raw": vendors,
            "machine_readable_markings": markings,
            "chatbot_disclosure_snippets": chatbot_disclosures,
            "synthetic_label_snippets": synthetic_labels,
            "editorial_oversight_snippets": editorial_oversight,
            "policy_pages_checked": [p.get("url", "") for p in (policy_pages or [])],
            "policy_pages_with_ai_mentions": policy_ai_mentions,
            "disclaimer": REGULATION_METADATA["disclaimer"],
        }

    return report
