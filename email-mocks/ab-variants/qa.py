#!/usr/bin/env python3
"""Static QA for the three minimal, personal Primary-tab A/B/C test variants.

Run with the bundled runtime Python (lxml is available there):
    /Users/mansi/.dsh/dsh-runtimes/dsh-primary-runtime/dependencies/python/bin/python3 email-mocks/ab-variants/qa.py
"""

from __future__ import annotations

import re
import sys
from html import unescape
from pathlib import Path
from urllib.parse import urlparse

from lxml import html as lxml_html

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
sys.path.insert(0, str(REPO_ROOT))

from ab_variants import AB_VARIANTS  # noqa: E402

ALLOWED_HOSTS = {"nutrialiment.in", "www.nutrialiment.in", "wa.me"}
ALLOWED_TAGS = {"html", "head", "meta", "title", "body", "div", "p", "br", "a", "em", "strong", "span"}
EXPECTED_CONTENT_LINKS = {"a": 2, "b": 1, "c": 1}


def main() -> int:
    failures: list[str] = []
    if len(AB_VARIANTS) != 3:
        failures.append(f"Expected 3 A/B variants, found {len(AB_VARIANTS)}")

    if len({v.subject for v in AB_VARIANTS}) != 3:
        failures.append("Subjects must be unique across all 3 variants")
    if len({v.campaign_tag for v in AB_VARIANTS}) != 3:
        failures.append("Campaign tags must be unique across all 3 variants")

    for v in AB_VARIANTS:
        path = v.template_path
        name = path.name
        errors: list[str] = []
        if not path.is_file():
            failures.append(f"{name}: missing generated HTML file")
            continue

        raw = path.read_text(encoding="utf-8")
        doc = lxml_html.fromstring(raw)
        size = len(raw.encode("utf-8"))

        if size > 4_096:
            errors.append(f"too heavy for a personal email ({size:,} bytes > 4 KB)")
        for forbidden in ("<img", "<table", "<style", "<script", "<form", "v:roundrect", "v:oval", "utm_", "display:none", "&#847;", "onclick="):
            if forbidden in raw.lower():
                errors.append(f"contains promotional/heavy markup: {forbidden}")
        if raw.count("{{ unsubscribe }}") != 1:
            errors.append(f"expected exactly 1 unsubscribe placeholder, got {raw.count('{{ unsubscribe }}')}")
        if raw.count("{{ contact.FIRSTNAME") != 1:
            errors.append(f"expected exactly 1 first-name merge tag in body, got {raw.count('{{ contact.FIRSTNAME')}")

        tags = {el.tag for el in doc.iter() if isinstance(el.tag, str)}
        extra_tags = sorted(tags - ALLOWED_TAGS)
        if extra_tags:
            errors.append(f"disallowed tags for minimal personal email: {extra_tags}")

        hrefs = [unescape(h) for h in doc.xpath("//a/@href")]
        content_links: list[str] = []
        for href in hrefs:
            if href == "{{ unsubscribe }}":
                continue
            content_links.append(href)
            if not href.startswith("https://"):
                errors.append(f"non-https content href: {href}")
                continue
            host = urlparse(href).hostname
            if host not in ALLOWED_HOSTS:
                errors.append(f"unexpected host: {host}")

        expected = EXPECTED_CONTENT_LINKS[v.id]
        if len(content_links) != expected:
            errors.append(f"expected {expected} content link(s), found {len(content_links)}")

        if expected == 2:
            hosts = {urlparse(h).hostname for h in content_links}
            if hosts != {"wa.me", "nutrialiment.in"}:
                errors.append(f"expected both wa.me and nutrialiment.in links, found {sorted(hosts)}")

        leftovers = re.findall(r"\{\{(?!\s*(?:unsubscribe|contact\.FIRSTNAME)[^}]*\}\})[^}]{0,80}\}\}", raw)
        if leftovers:
            errors.append(f"unresolved merge tokens: {leftovers[:3]}")

        if errors:
            failures.extend(f"{name}: {e}" for e in errors)
            print(f"FAIL  {name}  |  {len(errors)} issue(s)")
            for e in errors:
                print(f"      - {e}")
        else:
            print(
                f"PASS  {name}  |  {size:,} bytes  |  0 images  |  "
                f"{len(content_links)} content link(s)  |  0 UTMs"
            )

    print()
    if failures:
        print(f"{len(failures)} issue(s) found.")
        return 1
    print("All 3 personal A/B/C variants passed Primary-tab static QA.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
