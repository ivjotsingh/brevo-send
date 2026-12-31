#!/usr/bin/env python3
"""Static QA for the active Variant A HTML and plain-text emails.

Run with the bundled runtime Python (lxml is available there):
    /Users/mansi/.dsh/dsh-runtimes/dsh-primary-runtime/dependencies/python/bin/python3 email-mocks/qa.py
"""

from __future__ import annotations

import re
import sys
from html import unescape
from pathlib import Path
from urllib.parse import urlparse

from lxml import html as lxml_html

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent
sys.path.insert(0, str(REPO_ROOT))

from email_variant import ACTIVE_VARIANT  # noqa: E402

ALLOWED_HOSTS = {"nutrialiment.in", "www.nutrialiment.in", "wa.me"}
ALLOWED_TAGS = {"html", "head", "meta", "title", "body", "div", "p", "br", "a", "em", "strong", "span"}
FORBIDDEN_MARKUP = (
    "<img", "<table", "<style", "<script", "<form",
    "v:roundrect", "v:oval", "utm_", "display:none", "&#847;", "onclick=",
)


def _normalized_words(value: str) -> str:
    return " ".join(value.split())


def check_html() -> tuple[list[str], int, int]:
    path = ACTIVE_VARIANT.template_path
    raw = path.read_text(encoding="utf-8")
    doc = lxml_html.fromstring(raw)
    errors: list[str] = []

    if len(raw.encode("utf-8")) > 4_096:
        errors.append("HTML is over 4 KB")
    for forbidden in FORBIDDEN_MARKUP:
        if forbidden in raw.lower():
            errors.append(f"contains unwanted markup: {forbidden}")
    for token in ("{{ contact.FIRSTNAME", "{{ unsubscribe }}"):
        if raw.count(token) != 1:
            errors.append(f"expected exactly 1 {token!r} token, got {raw.count(token)}")

    tags = {el.tag for el in doc.iter() if isinstance(el.tag, str)}
    extra_tags = sorted(tags - ALLOWED_TAGS)
    if extra_tags:
        errors.append(f"disallowed tags: {extra_tags}")

    hrefs = [unescape(h) for h in doc.xpath("//a/@href")]
    content_links = [href for href in hrefs if href != "{{ unsubscribe }}"]
    if len(content_links) != 2:
        errors.append(f"expected 2 content links, found {len(content_links)}")
    hosts: set[str] = set()
    for href in content_links:
        if not href.startswith("https://"):
            errors.append(f"non-https content href: {href}")
            continue
        host = urlparse(href).hostname
        if host not in ALLOWED_HOSTS:
            errors.append(f"unexpected host: {host}")
        hosts.add(host or "")
    if hosts != {"wa.me", "nutrialiment.in"}:
        errors.append(f"expected both wa.me and nutrialiment.in links, found {sorted(hosts)}")

    leftovers = re.findall(r"\{\{(?!\s*(?:unsubscribe|contact\.FIRSTNAME)[^}]*\}\})[^}]{0,80}\}\}", raw)
    if leftovers:
        errors.append(f"unresolved merge tokens: {leftovers[:3]}")
    return errors, len(raw.encode("utf-8")), len(content_links)


def check_plain_text() -> tuple[list[str], int]:
    path = ACTIVE_VARIANT.plain_text_path
    raw = path.read_text(encoding="utf-8")
    errors: list[str] = []

    if len(raw.encode("utf-8")) > 4_096:
        errors.append("plain text is over 4 KB")
    if any(marker in raw.lower() for marker in ("<html", "<body", "<p>", "<a ", "&nbsp;", "&middot;")):
        errors.append("contains HTML markup or entities")
    if raw.count("{{ unsubscribe }}") != 1:
        errors.append("expected exactly 1 unsubscribe placeholder")
    if raw.count("{{ contact.FIRSTNAME") != 1:
        errors.append("expected exactly 1 first-name merge tag")

    html_doc = lxml_html.fromstring(ACTIVE_VARIANT.template_path.read_text(encoding="utf-8"))
    hrefs = [unescape(h) for h in html_doc.xpath("//a/@href")]
    for href in hrefs:
        if href not in raw:
            errors.append(f"missing link destination: {href}")

    comparable = raw
    for href in hrefs:
        comparable = comparable.replace(href, "")
    visible_html = _normalized_words(" ".join(html_doc.xpath("//body//text()")))
    visible_text = _normalized_words(comparable)
    if visible_text != visible_html:
        errors.append("visible copy differs from variant-a.html")
    return errors, len(raw.encode("utf-8"))


def main() -> int:
    html_errors, html_size, content_link_count = check_html()
    text_errors, text_size = check_plain_text()
    failures = [f"variant-a.html: {e}" for e in html_errors]
    failures += [f"variant-a.txt: {e}" for e in text_errors]

    if failures:
        print(f"FAIL — {len(failures)} issue(s)")
        for failure in failures:
            print(f"  - {failure}")
        return 1

    print(f"PASS  variant-a.html  |  {html_size:,} bytes  |  0 images  |  {content_link_count} content links  |  0 UTMs")
    print(f"PASS  variant-a.txt   |  {text_size:,} bytes  |  text/plain companion")
    print("Active Variant A HTML and plain text passed static QA.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
