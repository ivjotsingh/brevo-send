#!/usr/bin/env python3
"""Build the production Variant A NutriAliment email (HTML and plain text).

Run from the repository root:
    python3 email-mocks/build.py
"""

from __future__ import annotations

import html
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent
HTML_PATH = ROOT / "variant-a.html"
TEXT_PATH = ROOT / "variant-a.txt"

SITE = "https://nutrialiment.in"
WA_NUMBER = "919953175709"
ADDRESS = "A-346, FF, Vikas Puri, New Delhi 110018, India"
GREETING = '{{ contact.FIRSTNAME|default:"there" }}'


def esc(value: str) -> str:
    return html.escape(value, quote=True)


def wa_url(message: str) -> str:
    return f"https://wa.me/{WA_NUMBER}?text={quote(message, safe='')}"


def build_html() -> str:
    wa_link = wa_url("Hi Mansi, I'd like to book a free 20-minute consultation.")
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
</head>
<body style="margin:0;padding:0;color:#222;font:15px/1.65 Arial,Helvetica,sans-serif">
<div style="max-width:560px;padding:18px 16px 24px">
<p style="margin:0 0 16px">Hi {GREETING},</p>
<p style="margin:0 0 14px">If you could improve just <em>one</em> thing about how you feel every day, what would it be?</p>
<p style="margin:0 0 16px;padding-left:14px;border-left:2px solid #c9c2b2;color:#3d3a34;font-size:14.5px;line-height:1.6"><strong>Energy &nbsp;&middot;&nbsp; Cravings &nbsp;&middot;&nbsp; Bloating &nbsp;&middot;&nbsp; Weight &nbsp;&middot;&nbsp; Consistency</strong></p>
<p style="margin:0 0 16px">Sometimes, a few small changes in your daily routine can make a bigger difference than you realise.</p>
<p style="margin:0 0 16px">I&rsquo;m Mansi, a Clinical &amp; Sports Nutritionist. I help people build healthier eating habits around their real lifestyle, without restrictive diets.</p>
<p style="margin:0 0 18px">Curious how it works?</p>
<p style="margin:0 0 22px"><a href="{SITE}" style="display:inline-block;padding:12px 24px;background-color:#263c24;color:#fff;font-size:14.5px;font-weight:600;line-height:1.25;letter-spacing:0.1px;text-decoration:none;border-radius:6px">Explore NutriAliment &rarr;</a></p>
<p style="margin:0 0 24px;font-size:14.5px;color:#3a3731">Prefer to talk it through? <a href="{esc(wa_link)}" style="color:#263c24;text-decoration:underline;font-weight:600">Message me on WhatsApp</a> for a free 20-minute consultation.</p>
<p style="margin:0">Warmly,<br><strong style="color:#1e261c;font-weight:600">Mansi</strong><br><span style="color:#5f5b52;font-size:13.5px">Clinical &amp; Sports Nutritionist<br>NutriAliment</span></p>
<p style="margin:28px 0 0;padding-top:12px;border-top:1px solid #e6e2da;font-size:12px;line-height:1.55;color:#767268">NutriAliment by Mansi &middot; {ADDRESS}<br>Not relevant right now? <a href="{{{{ unsubscribe }}}}" style="color:#767268;text-decoration:underline">Unsubscribe</a></p>
</div>
</body>
</html>
"""


def build_text() -> str:
    wa_link = wa_url("Hi Mansi, I'd like to book a free 20-minute consultation.")
    return f"""Hi {GREETING},

If you could improve just one thing about how you feel every day, what would it be?

Energy · Cravings · Bloating · Weight · Consistency

Sometimes, a few small changes in your daily routine can make a bigger difference than you realise.

I’m Mansi, a Clinical & Sports Nutritionist. I help people build healthier eating habits around their real lifestyle, without restrictive diets.

Curious how it works?

Explore NutriAliment →
{SITE}

Prefer to talk it through? Message me on WhatsApp for a free 20-minute consultation.
{wa_link}

Warmly,
Mansi
Clinical & Sports Nutritionist
NutriAliment

NutriAliment by Mansi · {ADDRESS}
Not relevant right now? Unsubscribe
{{{{ unsubscribe }}}}
"""


def main() -> None:
    for path, content in ((HTML_PATH, build_html()), (TEXT_PATH, build_text())):
        path.write_text(content, encoding="utf-8")
        print(f"wrote {path.relative_to(ROOT.parent)} ({path.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
