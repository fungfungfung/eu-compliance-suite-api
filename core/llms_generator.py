"""Pure-stdlib /llms.txt generator (llmstxt.org format) from live HTML + sitemap.xml."""

from __future__ import annotations

import html as html_lib
import re
import ssl
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from typing import Any

USER_AGENT = "Mozilla/5.0 (compatible; FLabs-LLMS-Gen/1.0; +https://eu-compliance-suite-api-w9d7.vercel.app/llms-gen)"
_TITLE_RE = re.compile(r"<title[^>]*>(.*?)</title>", re.I | re.S)
_DESC_RE = re.compile(r'<meta[^>]+name=["\']description["\'][^>]+content=["\']([^"\']*)["\']', re.I)
_HREF_RE = re.compile(r'<a[^>]+href=["\']([^"\'#]+)["\'][^>]*>(.*?)</a>', re.I | re.S)
_TAG_STRIP = re.compile(r"<[^>]+>")


def _fetch(url: str, timeout: int = 8) -> tuple[int, str, str]:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "text/html,application/xml,*/*"})
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=ssl.create_default_context()) as r:
            return r.status, str(r.url), r.read(1_000_000).decode("utf-8", "ignore")
    except urllib.error.HTTPError as e:
        return e.code, url, ""
    except Exception:
        return 0, url, ""


def _slug_label(url: str) -> str:
    path = urllib.parse.urlparse(url).path.strip("/")
    if not path:
        return "Home"
    last = path.split("/")[-1].replace("-", " ").replace("_", " ")
    return last.title()[:60] or path[:60]


def build_llms_txt_from_parts(origin: str, home_html: str, sitemap_xml: str = "", *, max_links: int = 25) -> dict[str, Any]:
    """Build a valid llmstxt.org Markdown document from homepage HTML and optional sitemap XML."""
    tm = _TITLE_RE.search(home_html)
    dm = _DESC_RE.search(home_html)
    title = html_lib.unescape(re.sub(r"\s+", " ", tm.group(1)).strip()) if tm else urllib.parse.urlparse(origin).netloc
    desc = html_lib.unescape(re.sub(r"\s+", " ", dm.group(1)).strip()) if dm else f"Key public pages and resources for {urllib.parse.urlparse(origin).netloc}."
    host = urllib.parse.urlparse(origin).netloc.lower()

    entries: list[tuple[str, str]] = []
    seen: set[str] = set()
    source = "none"

    if sitemap_xml.strip():
        try:
            root = ET.fromstring(sitemap_xml.strip())
            locs = [el.text.strip() for el in root.iter() if el.tag.split("}")[-1].lower() == "loc" and el.text]
            for loc in locs:
                if loc not in seen and not loc.lower().endswith(".xml"):
                    seen.add(loc)
                    entries.append((_slug_label(loc), loc))
                    if len(entries) >= max_links:
                        break
            if entries:
                source = "sitemap.xml"
        except ET.ParseError:
            pass

    if not entries and home_html:
        for m in _HREF_RE.finditer(home_html):
            href = m.group(1).strip()
            if href.startswith(("mailto:", "tel:", "javascript:")):
                continue
            full = urllib.parse.urljoin(origin + "/", href)
            p = urllib.parse.urlparse(full)
            if p.netloc.lower() != host or full in seen:
                continue
            label = html_lib.unescape(re.sub(r"\s+", " ", _TAG_STRIP.sub("", m.group(2))).strip())
            if not label or len(label) < 2:
                label = _slug_label(full)
            seen.add(full)
            entries.append((label[:60], full))
            if len(entries) >= max_links:
                break
        if entries:
            source = "homepage_links"

    lines = [
        f"# {title}",
        "",
        f"> {desc}",
        "",
        "## Key Pages",
    ]
    if entries:
        for lbl, u in entries:
            lines.append(f"- [{lbl}]({u})")
    else:
        lines.append(f"- [Home]({origin}/)")
    lines += ["", "## Optional", f"- [Sitemap]({origin}/sitemap.xml)"]
    return {
        "origin": origin,
        "title": title,
        "description": desc,
        "source": source,
        "linkCount": len(entries),
        "llmsTxt": "\n".join(lines) + "\n",
    }


def generate_llms_txt(url: str, *, max_links: int = 25, timeout: int = 8) -> dict[str, Any]:
    """Fetch homepage + /sitemap.xml and return a ready-to-upload llms.txt document."""
    p = urllib.parse.urlparse(url if "://" in url else f"https://{url}")
    origin = f"{p.scheme}://{p.netloc}"
    st, _, home_html = _fetch(origin + "/", timeout=timeout)
    _, _, sm_xml = _fetch(origin + "/sitemap.xml", timeout=timeout)
    res = build_llms_txt_from_parts(origin, home_html, sm_xml, max_links=max_links)
    res["httpStatus"] = st
    return res
