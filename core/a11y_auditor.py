"""Pure-stdlib static HTML WCAG accessibility quick auditor."""

from __future__ import annotations

import re
import ssl
import urllib.error
import urllib.request
from typing import Any

USER_AGENT = "Mozilla/5.0 (compatible; FLabs-A11y-Auditor/1.0; +https://apify.com/deft_pumice/eu-ai-act-article50-auditor)"

_HTML_LANG_RE = re.compile(r"<html\b[^>]*\blang\s*=\s*[\"']?([a-zA-Z-]+)", re.I)
_IMG_RE = re.compile(r"<img\b[^>]*>", re.I)
_ALT_RE = re.compile(r"\balt\s*=\s*(?:\"([^\"]*)\"|'([^']*)'|([^\s\"'>]+))", re.I)
_HEADING_RE = re.compile(r"<h([1-6])\b", re.I)
_INPUT_RE = re.compile(r"<input\b[^>]*>", re.I)
_TYPE_RE = re.compile(r"\btype\s*=\s*[\"']?([a-zA-Z-]+)", re.I)
_ID_RE = re.compile(r"\bid\s*=\s*[\"']([^\"']+)[\"']", re.I)
_ARIA_LABEL_RE = re.compile(r"\b(?:aria-label|aria-labelledby|title)\s*=", re.I)
_LABEL_FOR_RE = re.compile(r"<label\b[^>]*\bfor\s*=\s*[\"']([^\"']+)[\"']", re.I)
_LINK_RE = re.compile(r"<a\b[^>]*>(.*?)</a>", re.I | re.S)
_BTN_RE = re.compile(r"<button\b[^>]*>(.*?)</button>", re.I | re.S)
_TAG_STRIP = re.compile(r"<[^>]+>")


def analyze_a11y_html(url: str, raw_html: str) -> dict[str, Any]:
    """Static WCAG accessibility quick audit (images, lang, headings, forms, links, landmarks)."""
    issues: list[str] = []
    score = 100

    lm = _HTML_LANG_RE.search(raw_html)
    html_lang = lm.group(1) if lm else ""
    if not html_lang:
        score -= 15
        issues.append("Missing lang attribute on <html> element (WCAG 3.1.1).")

    imgs = _IMG_RE.findall(raw_html)
    missing_alt = sum(1 for tag in imgs if not _ALT_RE.search(tag))
    if missing_alt:
        score -= min(25, missing_alt * 5)
        issues.append(f"{missing_alt}/{len(imgs)} <img> tags missing alt attribute (WCAG 1.1.1).")

    levels = [int(x) for x in _HEADING_RE.findall(raw_html)]
    skipped = sum(1 for a, b in zip(levels, levels[1:]) if b - a > 1)
    if skipped:
        score -= min(15, skipped * 5)
        issues.append(f"Detected {skipped} heading level skip(s) (e.g., H1→H3) (WCAG 1.3.1).")
    if levels and 1 not in levels:
        score -= 5
        issues.append("No <h1> heading found on page.")

    label_fors = set(_LABEL_FOR_RE.findall(raw_html))
    unlabeled_inputs = 0
    for tag in _INPUT_RE.findall(raw_html):
        tm = _TYPE_RE.search(tag)
        itype = tm.group(1).lower() if tm else "text"
        if itype in ("hidden", "submit", "button", "reset"):
            continue
        im = _ID_RE.search(tag)
        if _ARIA_LABEL_RE.search(tag) or (im and im.group(1) in label_fors):
            continue
        unlabeled_inputs += 1
    if unlabeled_inputs:
        score -= min(20, unlabeled_inputs * 5)
        issues.append(f"{unlabeled_inputs} form <input> element(s) lack an associated label or aria-label (WCAG 3.3.2).")

    empty_links = 0
    for m in _LINK_RE.finditer(raw_html):
        full = m.group(0)
        txt = _TAG_STRIP.sub("", m.group(1)).strip()
        if not txt and not _ARIA_LABEL_RE.search(full) and "<img" not in m.group(1).lower():
            empty_links += 1
    if empty_links:
        score -= min(15, empty_links * 5)
        issues.append(f"{empty_links} empty <a> link(s) without visible text or aria-label (WCAG 2.4.4).")

    empty_btns = 0
    for m in _BTN_RE.finditer(raw_html):
        full = m.group(0)
        txt = _TAG_STRIP.sub("", m.group(1)).strip()
        if not txt and not _ARIA_LABEL_RE.search(full):
            empty_btns += 1
    if empty_btns:
        score -= min(10, empty_btns * 5)
        issues.append(f"{empty_btns} empty <button> element(s) without accessible name (WCAG 4.1.2).")

    has_main = bool(re.search(r"<main\b|role=[\"']main[\"']", raw_html, re.I))
    if not has_main:
        score -= 5
        issues.append("No <main> landmark found (helps screen-reader navigation).")

    score = max(0, min(100, score))
    grade = "A" if score >= 90 else "B" if score >= 75 else "C" if score >= 60 else "D" if score >= 45 else "F"
    return {
        "url": url,
        "score": score,
        "grade": grade,
        "htmlLang": html_lang,
        "imagesTotal": len(imgs),
        "imagesMissingAlt": missing_alt,
        "headingSkips": skipped,
        "unlabeledInputs": unlabeled_inputs,
        "emptyLinks": empty_links,
        "emptyButtons": empty_btns,
        "hasMainLandmark": has_main,
        "issues": issues[:20],
    }


def audit_a11y_url(url: str, *, timeout: int = 8) -> dict[str, Any]:
    """Fetch a public URL and run static WCAG accessibility checks."""
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "text/html,*/*"})
    ctx = ssl.create_default_context()
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
            raw = resp.read(1_500_000).decode("utf-8", errors="ignore")
            res = analyze_a11y_html(str(resp.url), raw)
            res["httpStatus"] = resp.status
            return res
    except urllib.error.HTTPError as exc:
        body = exc.read(500_000).decode("utf-8", errors="ignore")
        res = analyze_a11y_html(url, body)
        res["httpStatus"] = exc.code
        return res
    except Exception as exc:
        return {"url": url, "httpStatus": 0, "score": 0, "grade": "F", "issues": [f"Fetch failed: {type(exc).__name__}: {exc}"]}
