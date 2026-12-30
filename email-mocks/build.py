#!/usr/bin/env python3
"""Build the five NutriAliment New Year email mocks.

Source of truth for the HTML files in this folder. Run:
    python3 email-mocks/build.py

The output is self-contained HTML (plus remote images already hosted on
nutrialiment.in) written next to this file.
"""

from __future__ import annotations

import html
from pathlib import Path
from urllib.parse import quote, urlencode

ROOT = Path(__file__).resolve().parent

SITE = "https://nutrialiment.in"
WA_NUMBER = "919953175709"
INSTAGRAM = "https://www.instagram.com/nutrialiment.mansi"
EMAIL = "nutrialimentbymansi@gmail.com"
ADDRESS = "A-346, FF, Vikas Puri, New Delhi 110018, India"

FRAUNCES = "Fraunces, 'Playfair Display', Georgia, 'Times New Roman', serif"
MANROPE = "Manrope, -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
GEORGIA = "Georgia, 'Times New Roman', serif"
ARIAL = "Arial, Helvetica, sans-serif"
ARIAL_BLACK = "'Arial Black', 'Arial Bold', Gadget, sans-serif"


def esc(value: str) -> str:
    return html.escape(value, quote=True)


def site_url(path: str = "/", content: str = "mock") -> str:
    """Tracking link back to nutrialiment.in."""
    query = urlencode(
        {
            "utm_source": "email",
            "utm_medium": "campaign",
            "utm_campaign": "new_year_reset_2027",
            "utm_content": content,
        }
    )
    return f"{SITE}{path}?{query}"


def wa_url(message: str) -> str:
    return f"https://wa.me/{WA_NUMBER}?text={quote(message, safe='')}"


def button(
    label: str,
    href: str,
    *,
    bg: str,
    fg: str,
    width: int,
    height: int = 52,
    font_size: int = 15,
    font: str = ARIAL,
    border_radius: int = 999,
    vml_arc: int = 50,
    letter_spacing: str = "0.2px",
    weight: str = "700",
    border: str = "",
    align: str = "",
) -> str:
    """Pill button: VML for Outlook, padded anchor everywhere else."""
    vml_border = f' strokecolor="{border}" strokeweight="1px"' if border else ' stroke="f"'
    pad_v = (height - font_size - 2) // 2
    align_attr = f' align="{align}"' if align else ""
    return f"""\
<table{align_attr} role="presentation" border="0" cellpadding="0" cellspacing="0" style="border-collapse:separate;mso-table-lspace:0pt;mso-table-rspace:0pt;">
  <tr>
    <td align="center" bgcolor="{bg}" class="btn-cell" style="border-radius:{border_radius}px;background-color:{bg};">
      <!--[if mso]>
      <v:roundrect xmlns:v="urn:schemas-microsoft-com:vml" xmlns:w="urn:schemas-microsoft-com:office:word" href="{esc(href)}" style="height:{height}px;v-text-anchor:middle;width:{width}px;" arcsize="{vml_arc}%"{vml_border} fillcolor="{bg}">
        <w:anchorlock/>
        <center style="color:{fg};font-family:Arial,sans-serif;font-size:{font_size}px;font-weight:bold;letter-spacing:{letter_spacing};">{label}</center>
      </v:roundrect>
      <![endif]-->
      <!--[if !mso]><!-->
      <a href="{esc(href)}" target="_blank" class="btn-label" style="display:inline-block;padding:{pad_v}px 30px;font-family:{font};font-size:{font_size}px;line-height:{font_size + 2}px;font-weight:{weight};letter-spacing:{letter_spacing};color:{fg};text-decoration:none;border-radius:{border_radius}px;white-space:nowrap;mso-text-raise:0;">{label}</a>
      <!--<![endif]-->
    </td>
  </tr>
</table>"""


def note_monogram_link(href: str, size: int = 32, *, bg: str = "#1d2c1a", fg: str = "#fbf5e5", border: str = "", center: bool = False) -> str:
    """Bulletproof circular 'N' monogram for Style A and A/B variants.

    Uses a fixed-size table cell (bgcolor + width/height + border-radius) for
    modern mail clients and VML <v:oval> for Outlook desktop, instead of relying
    on display:inline-block/width/height on a bare <a> tag (which collapses in
    Outlook and several webmail/mobile renderers).
    """
    border_css = f"border:1px solid {border};" if border else ""
    vml_stroke = f' strokecolor="{border}" strokeweight="1px"' if border else ' stroke="f"'
    inner_size = size - 2 if border else size
    font_size = round(size * 0.54)
    align_attr = ' align="center"' if center else ""
    margin_css = "margin:0 auto;" if center else ""
    safe_href = esc(href)
    return (
        f'<table{align_attr} role="presentation" border="0" cellpadding="0" cellspacing="0" '
        f'width="{size}" height="{size}" '
        f'style="{margin_css}width:{size}px;height:{size}px;border-collapse:separate;'
        f'mso-table-lspace:0pt;mso-table-rspace:0pt;">'
        f"<tr>"
        f'<td align="center" valign="middle" width="{size}" height="{size}" bgcolor="{bg}" '
        f'style="width:{size}px;height:{size}px;background-color:{bg};{border_css}'
        f"border-radius:50%;padding:0;text-align:center;vertical-align:middle;"
        f'line-height:{inner_size}px;mso-line-height-rule:exactly;font-size:0;">'
        f"<!--[if mso]>"
        f'<v:oval xmlns:v="urn:schemas-microsoft-com:vml" xmlns:w="urn:schemas-microsoft-com:office:word" '
        f'href="{safe_href}" style="width:{size}px;height:{size}px;v-text-anchor:middle;" '
        f'fillcolor="{bg}"{vml_stroke}>'
        f"<w:anchorlock/>"
        f'<center style="color:{fg};font-family:Georgia,serif;font-size:{font_size}px;'
        f'font-style:italic;line-height:{size}px;">N</center>'
        f"</v:oval>"
        f"<![endif]-->"
        f"<!--[if !mso]><!-->"
        f'<a href="{safe_href}" target="_blank" '
        f'aria-label="NutriAliment by Mansi — visit nutrialiment.in" '
        f'style="display:block;width:{inner_size}px;height:{inner_size}px;line-height:{inner_size}px;'
        f"color:{fg};font-family:{FRAUNCES};font-size:{font_size}px;font-style:italic;"
        f'text-align:center;text-decoration:none;border-radius:50%;">N</a>'
        f"<!--<![endif]-->"
        f"</td>"
        f"</tr>"
        f"</table>"
    )


def text_link(label: str, href: str, color: str, weight: str = "600", size: int = 14, extra: str = "") -> str:
    return (
        f'<a href="{esc(href)}" target="_blank" style="color:{color};font-weight:{weight};'
        f'font-size:{size}px;text-decoration:underline;{extra}">{label}</a>'
    )


def preheader(text: str, color: str) -> str:
    filler = "&#847;&zwnj;&nbsp;" * 26
    return (
        f'<div style="display:none;font-size:1px;line-height:1px;max-height:0;max-width:0;'
        f'opacity:0;overflow:hidden;mso-hide:all;color:{color};">{esc(text)}&nbsp;{filler}</div>'
    )


def footer(
    *,
    bg: str,
    text: str,
    muted: str,
    divider: str,
    accent: str,
    icon_filter: str = "",
    extra_note: str = "",
    logo_mark: str = "",
) -> str:
    """Shared compliant footer, re-coloured per mock."""
    icon_style = f"border-radius:50%;display:block;{icon_filter}" if icon_filter else "border-radius:50%;display:block;"
    logo_block = logo_mark or (
        f'<a href="{esc(site_url("/", "footer-logo"))}" target="_blank" style="text-decoration:none;">'
        f'<img src="https://nutrialiment.in/assets/apple-touch-icon.png" width="34" height="34" '
        f'alt="NutriAliment" style="{icon_style}margin:0 auto;"></a>'
    )
    return f"""\
<!-- FOOTER -->
<tr>
  <td bgcolor="{bg}" class="px email-footer" style="padding:26px 48px 34px;background-color:{bg};border-top:1px solid {divider};">
    <table role="presentation" border="0" cellpadding="0" cellspacing="0" width="100%">
      <tr>
        <td align="center" style="padding-bottom:10px;">
          {logo_block}
        </td>
      </tr>
      <tr>
        <td align="center" style="font-family:{GEORGIA};font-size:19px;line-height:1.3;color:{text};padding-bottom:4px;">
          NutriAliment <span style="font-family:{MANROPE};font-size:9px;letter-spacing:2px;color:{muted};">BY MANSI</span>
        </td>
      </tr>
      <tr>
        <td align="center" style="font-family:{MANROPE};font-size:12px;line-height:1.6;color:{muted};padding-bottom:12px;">
          Personalised, science-backed nutrition.
        </td>
      </tr>
      <tr>
        <td align="center" style="font-family:{MANROPE};font-size:12px;line-height:1.9;color:{muted};padding-bottom:10px;">
          <a href="{esc(site_url('/', 'footer-site'))}" target="_blank" style="color:{accent};text-decoration:underline;font-weight:600;">nutrialiment.in</a>
          &nbsp;·&nbsp;
          <a href="{INSTAGRAM}" target="_blank" style="color:{accent};text-decoration:underline;font-weight:600;">Instagram</a>
          &nbsp;·&nbsp;
          <a href="{esc(wa_url("Hi Mansi, I'd like to book a free consultation."))}" target="_blank" style="color:{accent};text-decoration:underline;font-weight:600;">WhatsApp</a>
          &nbsp;·&nbsp;
          <a href="mailto:{EMAIL}" style="color:{accent};text-decoration:underline;font-weight:600;">Email</a>
        </td>
      </tr>
      <tr>
        <td align="center" style="font-family:{MANROPE};font-size:11px;line-height:1.7;color:{muted};padding-bottom:10px;">
          NutriAliment by Mansi · {ADDRESS}
        </td>
      </tr>
      {extra_note}
      <tr>
        <td align="center" style="font-family:{MANROPE};font-size:10px;line-height:1.7;color:{muted};">
          You're receiving this because you're part of the NutriAliment community.<br>
          <a href="{{{{ unsubscribe }}}}" style="color:{muted};text-decoration:underline;">Unsubscribe</a>
          &nbsp;·&nbsp;
          <a href="{SITE}/privacy/" style="color:{muted};text-decoration:underline;">Privacy</a>
          &nbsp;·&nbsp;
          <a href="{SITE}/terms/" style="color:{muted};text-decoration:underline;">Terms</a>
        </td>
      </tr>
    </table>
  </td>
</tr>"""


def document(
    *,
    title: str,
    concept: str,
    body_bg: str,
    preheader_text: str,
    preheader_color: str,
    style: str,
    content: str,
) -> str:
    return f"""<!doctype html>
<html lang="en" xmlns="http://www.w3.org/1999/xhtml" xmlns:v="urn:schemas-microsoft-com:vml" xmlns:o="urn:schemas-microsoft-com:office:office">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta http-equiv="X-UA-Compatible" content="IE=edge">
  <meta name="x-apple-disable-message-reformatting">
  <meta name="color-scheme" content="light dark">
  <meta name="supported-color-schemes" content="light dark">
  <title>{esc(title)}</title>
  <!-- MOCK: {esc(concept)} — NutriAliment New Year campaign concept -->
  <!--[if mso]>
  <xml><o:OfficeDocumentSettings><o:AllowPNG/><o:PixelsPerInch>96</o:PixelsPerInch></o:OfficeDocumentSettings></xml>
  <![endif]-->
  <style>
    @import url('https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,300..700;1,9..144,300..700&family=Manrope:wght@400;500;600;700;800&family=Caveat:wght@400..700&display=swap');
    html, body {{ margin:0 !important; padding:0 !important; width:100% !important; }}
    body {{ -webkit-text-size-adjust:100%; -ms-text-size-adjust:100%; }}
    table {{ border-collapse:collapse; mso-table-lspace:0pt; mso-table-rspace:0pt; }}
    img {{ border:0; height:auto; line-height:100%; outline:none; text-decoration:none; -ms-interpolation-mode:bicubic; }}
    p {{ margin:0; }}
    a {{ text-decoration:none; }}
{style}
  </style>
</head>
<body style="margin:0;padding:0;background-color:{body_bg};">
  {preheader(preheader_text, preheader_color)}
  <table role="presentation" border="0" cellpadding="0" cellspacing="0" width="100%" bgcolor="{body_bg}" style="background-color:{body_bg};">
    <tr>
      <td align="center" style="padding:0;">
{content}
      </td>
    </tr>
  </table>
</body>
</html>
"""


# ---------------------------------------------------------------------------
# SHARED RESPONSIVE / DARK-MODE SNIPPETS
# ---------------------------------------------------------------------------

RESPONSIVE_COMMON = """
    @media screen and (max-width:620px) {
      .email-container { width:100% !important; max-width:100% !important; }
      .px { padding-left:26px !important; padding-right:26px !important; }
      .hide-sm { display:none !important; mso-hide:all; }
      .block-sm { display:block !important; width:100% !important; max-width:100% !important; }
      .center-sm { text-align:center !important; }
    }
"""


# ===========================================================================
# MOCK 01 — THE UN-RESOLUTION
# Editorial letter / quiet-luxury cream and forest. Anti-guilt, type-led.
# ===========================================================================


def build_mock_01() -> str:
    cta_top = site_url("/", "mock-01-hero-cta")
    cta_bottom = site_url("/", "mock-01-bottom-cta")
    wa_link = wa_url("Hi Mansi, I'd like to book a free consultation for my New Year reset.")
    read_link = site_url("/", "mock-01-what-we-do") + "#where-we-help"

    items = [
        (
            "01",
            "Eat for energy.",
            "Real meals with enough protein, fibre and flavour. Not less food — better food.",
        ),
        (
            "02",
            "Move for strength.",
            "Daily walks, a little resistance work, and progress you can actually feel.",
        ),
        (
            "03",
            "Go at your pace.",
            "A plan shaped around your body, your routine and your goals.",
        ),
    ]
    item_rows = ""
    for num, head, body in items:
        item_rows += f"""
              <tr>
                <td width="46" valign="top" style="width:46px;padding:24px 0 0;font-family:{GEORGIA};font-size:25px;line-height:1;font-style:italic;color:#b7c6a6;">{num}</td>
                <td valign="top" style="padding:24px 0 0;">
                  <table role="presentation" border="0" cellpadding="0" cellspacing="0" width="100%">
                    <tr>
                      <td style="padding-top:22px;border-top:1px solid #3a4935;">
                        <p style="margin:0;font-family:{MANROPE};font-size:16px;line-height:1.4;font-weight:700;color:#f7f4e8;letter-spacing:0.1px;">{head}</p>
                        <p style="margin:6px 0 0;font-family:{MANROPE};font-size:14.5px;line-height:1.7;color:#b9c5ac;">{body}</p>
                      </td>
                    </tr>
                  </table>
                </td>
              </tr>"""

    style = (
        RESPONSIVE_COMMON
        + """
    @media screen and (max-width:620px) {
      .h1 { font-size:48px !important; line-height:1.02 !important; letter-spacing:-1.2px !important; }
      .h2 { font-size:37px !important; line-height:1.15 !important; }
      .body-lg { font-size:16px !important; line-height:1.68 !important; }
      .quote { font-size:26px !important; line-height:1.3 !important; }
      .hero-pad { padding-top:34px !important; }
      .band-pad { padding-top:38px !important; padding-bottom:36px !important; }
      .author-cell { padding-top:16px !important; }
    }
    @media (prefers-color-scheme: dark) {
      body, .dm-outer { background-color:#11180f !important; }
      .dm-paper { background-color:#172115 !important; }
      .dm-paper h1, .dm-paper h2, .dm-ink { color:#f2efe2 !important; }
      .dm-paper h1 span, .dm-paper h2 span { color:#c8d6b4 !important; }
      .dm-paper p { color:#c2cdb6 !important; }
      .dm-paper .dm-softtext { color:#c3ccb8 !important; }
      .dm-paper .dm-faint, .dm-paper .dm-muted-td, .dm-paper .brand-small { color:#9ba993 !important; }
      .dm-paper .dm-ink-td { color:#f2efe2 !important; }
      .dm-paper a { color:#c6d4b5 !important; }
      .dm-paper .btn-cell, .dm-paper .btn-cell[bgcolor] { background-color:#d8e6c2 !important; }
      .dm-paper .btn-label { color:#14210f !important; }
      .dm-paper .dm-line { background-color:#34422f !important; }
      .dm-paper .email-footer a { color:#3e5237 !important; }
      .dm-quote-line { border-color:#4a5a42 !important; }
      .dm-band { background-color:#0c130a !important; }
      .dm-paper-bg { background-color:#172115 !important; }
    }
"""
    )

    content = f"""\
      <table role="presentation" border="0" cellpadding="0" cellspacing="0" width="100%" class="dm-outer" bgcolor="#e9e7dc" style="background-color:#e9e7dc;">
        <tr>
          <td align="center" style="padding:24px 12px 30px;">
            <table role="presentation" class="email-container dm-paper" border="0" cellpadding="0" cellspacing="0" width="600" bgcolor="#fcfbf6" style="width:600px;max-width:600px;background-color:#fcfbf6;border:1px solid #dcd9ca;">

              <!-- MASTHEAD -->
              <tr>
                <td class="px" style="padding:28px 48px 0;">
                  <table role="presentation" border="0" cellpadding="0" cellspacing="0" width="100%">
                    <tr>
                      <td width="34" valign="middle" style="width:34px;">
                        <img src="https://nutrialiment.in/assets/apple-touch-icon.png" width="32" height="32" alt="NutriAliment leaf mark" style="display:block;border-radius:50%;">
                      </td>
                      <td valign="middle" class="dm-ink-td" style="padding-left:11px;font-family:{FRAUNCES};font-size:22px;line-height:1;color:#1a2817;letter-spacing:0.1px;">
                        NutriAliment
                        <span class="brand-small" style="display:block;margin-top:5px;font-family:{MANROPE};font-size:8px;letter-spacing:2.4px;font-weight:700;color:#66725f;">BY MANSI</span>
                      </td>
                      <td class="hide-sm dm-muted-td" align="right" valign="middle" style="font-family:{MANROPE};font-size:9px;font-weight:700;letter-spacing:2.1px;color:#66725f;text-transform:uppercase;">
                        The New Year Note&nbsp;·&nbsp;2027
                      </td>
                    </tr>
                  </table>
                </td>
              </tr>
              <tr>
                <td class="px" style="padding:18px 48px 0;">
                  <table role="presentation" border="0" cellpadding="0" cellspacing="0" width="100%">
                    <tr><td class="dm-line" style="height:1px;line-height:0;font-size:0;background-color:#dad7c8;">&nbsp;</td></tr>
                  </table>
                </td>
              </tr>

              <!-- HERO -->
              <tr>
                <td class="px hero-pad" style="padding:42px 48px 0;">
                  <p style="margin:0;font-family:{MANROPE};font-size:10px;line-height:1.5;font-weight:700;letter-spacing:3px;text-transform:uppercase;color:#62705c;">A note for the new year</p>
                  <h1 class="h1 dm-ink" style="margin:0;padding-top:18px;font-family:{FRAUNCES};font-size:64px;line-height:1.02;font-weight:400;letter-spacing:-1.7px;color:#1a2817;mso-line-height-rule:exactly;">
                    New year.<br>
                    <span style="font-style:italic;color:#3e5237;">Same you.</span><br>
                    Better fuel.
                  </h1>
                  <p class="body-lg dm-softtext" style="margin:0;padding-top:25px;font-family:{MANROPE};font-size:17px;line-height:1.72;color:#465143;">
                    The holidays were a blast. All of it — the late nights, the sweets, the second helpings. Now it&rsquo;s time to get back to feeling like yourself again. No crash diets. No punishment. Just a clear, personal plan.
                  </p>
                </td>
              </tr>

              <!-- CTA -->
              <tr>
                <td class="px" style="padding:28px 48px 34px;">
                  {button("Find your reset &rarr;", cta_top, bg="#1d2c1a", fg="#fbfaf5", width=228, height=52, font_size=15)}
                  <p style="margin:0;padding-top:15px;font-family:{MANROPE};font-size:12.5px;line-height:1.6;color:#66725f;">
                    Free consultation&nbsp;·&nbsp;No obligation<br>
                    <a href="{esc(wa_link)}" target="_blank" style="color:#2c412a;font-weight:700;text-decoration:underline;text-underline-offset:2px;">Prefer to chat? WhatsApp Mansi &rarr;</a>
                  </p>
                </td>
              </tr>

              <!-- DARK EDITORIAL BAND -->
              <tr>
                <td class="px band-pad dm-band" bgcolor="#1d2c1a" style="padding:48px 48px 42px;background-color:#1d2c1a;">
                  <p style="margin:0;font-family:{MANROPE};font-size:10px;line-height:1.5;font-weight:700;letter-spacing:3px;text-transform:uppercase;color:#abbc9d;">The un-resolution</p>
                  <h2 class="h2" style="margin:0;padding-top:15px;font-family:{FRAUNCES};font-size:40px;line-height:1.14;font-weight:400;letter-spacing:-0.6px;color:#f7f4e8;mso-line-height-rule:exactly;">
                    A reset,<br><span style="font-style:italic;color:#c8d6b4;">not a punishment.</span>
                  </h2>
                  <p style="margin:0;padding-top:17px;font-family:{MANROPE};font-size:15.5px;line-height:1.75;color:#c6d0ba;">
                    The holidays weren&rsquo;t a mistake — they were living. So we&rsquo;re not here to undo them. We&rsquo;re here to rebuild your energy, your rhythm and your strength, from the inside out.
                  </p>
                  <table role="presentation" border="0" cellpadding="0" cellspacing="0" width="100%">
{item_rows}
                  </table>
                </td>
              </tr>

              <!-- PULL QUOTE -->
              <tr>
                <td class="px" style="padding:46px 48px 0;">
                  <table role="presentation" border="0" cellpadding="0" cellspacing="0" width="100%">
                    <tr>
                      <td class="dm-quote-line" width="28" valign="top" style="width:28px;border-top:2px solid #8b9c83;padding-top:16px;font-size:0;line-height:0;">&nbsp;</td>
                      <td valign="top">
                        <p class="quote dm-ink" style="margin:0;font-family:{GEORGIA};font-size:31px;line-height:1.32;font-style:italic;color:#1a2817;">
                          &ldquo;You don&rsquo;t need a new you. You need a little support for the you that&rsquo;s already here.&rdquo;
                        </p>
                        <p style="margin:0;padding-top:16px;font-family:{MANROPE};font-size:10px;line-height:1.5;font-weight:700;letter-spacing:2.2px;text-transform:uppercase;color:#66725f;">Mansi Chadha, NutriAliment</p>
                      </td>
                    </tr>
                  </table>
                </td>
              </tr>

              <!-- AUTHOR -->
              <tr>
                <td class="px author-cell" style="padding:30px 48px 0;">
                  <table role="presentation" border="0" cellpadding="0" cellspacing="0" width="100%">
                    <tr>
                      <td width="56" valign="middle" style="width:56px;">
                        <img src="https://nutrialiment.in/assets/mansi-avatar.jpg" width="52" height="52" alt="Mansi Chadha" style="display:block;border-radius:50%;border:1px solid #d6dcc9;">
                      </td>
                      <td valign="middle" style="padding-left:13px;">
                        <p class="dm-ink" style="margin:0;font-family:{FRAUNCES};font-size:20px;line-height:1.2;color:#1a2817;">Mansi Chadha</p>
                        <p class="dm-faint" style="margin:0;padding-top:3px;font-family:{MANROPE};font-size:11.5px;line-height:1.5;color:#66725f;">Clinical &amp; Sports Nutritionist · 8 years of experience</p>
                      </td>
                    </tr>
                  </table>
                </td>
              </tr>

              <!-- CLOSING CTA -->
              <tr>
                <td class="px" style="padding:40px 48px 0;">
                  <table role="presentation" border="0" cellpadding="0" cellspacing="0" width="100%">
                    <tr><td class="dm-line" style="height:1px;line-height:0;font-size:0;background-color:#dad7c8;">&nbsp;</td></tr>
                  </table>
                  <h2 class="h2 dm-ink" style="margin:0;padding-top:28px;font-family:{FRAUNCES};font-size:36px;line-height:1.15;font-weight:400;letter-spacing:-0.4px;color:#1a2817;">
                    Ready when <span style="font-style:italic;color:#3e5237;">you</span> are.
                  </h2>
                  <p class="dm-softtext" style="margin:0;padding-top:12px;font-family:{MANROPE};font-size:15px;line-height:1.75;color:#465143;">
                    Start with a free, no-obligation consultation. We&rsquo;ll talk about your goals, your routine and what would make this year feel better.
                  </p>
                  <div style="padding-top:22px;">
                    {button("Find your reset &rarr;", cta_bottom, bg="#1d2c1a", fg="#fbfaf5", width=228, height=52, font_size=15)}
                  </div>
                  <p style="margin:0;padding-top:16px;font-family:{MANROPE};font-size:13px;line-height:1.6;color:#465143;">
                    Or <a href="{esc(wa_link)}" target="_blank" style="color:#2c412a;font-weight:700;text-decoration:underline;">message Mansi on WhatsApp</a>.
                    Curious first? <a href="{esc(read_link)}" target="_blank" style="color:#2c412a;font-weight:700;text-decoration:underline;">See how she can help &rarr;</a>
                  </p>
                  <p style="margin:0;padding-top:28px;font-family:{MANROPE};font-size:11px;line-height:1.7;font-weight:600;letter-spacing:0.3px;color:#66725f;">
                    No crash diets&nbsp;·&nbsp;No guilt&nbsp;·&nbsp;No one-size-fits-all
                  </p>
                </td>
              </tr>

{footer(bg="#fcfbf6", text="#1a2817", muted="#66725f", divider="#dad7c8", accent="#3e5237")}
            </table>
          </td>
        </tr>
      </table>"""

    return document(
        title="New year. Same you. Better fuel. | NutriAliment by Mansi",
        concept="01 — The Un-Resolution",
        body_bg="#e9e7dc",
        preheader_text="No crash diets. No guilt. Just a smarter way back to your energy.",
        preheader_color="#e9e7dc",
        style=style,
        content=content,
    )


# ===========================================================================
# MOCK 02 — THE COMEBACK
# High-energy sports poster: dark forest, acid-lime, Arial Black + Georgia.
# ===========================================================================


def build_mock_02() -> str:
    cta_top = site_url("/", "mock-02-hero-cta")
    cta_bottom = site_url("/", "mock-02-bottom-cta")
    recipes_link = site_url("/recipes/", "mock-02-recipes")
    wa_link = wa_url("Hi Mansi, I'm ready for my comeback. I'd like to book a free consultation.")

    plays = [
        (
            "01",
            "Fuel up.",
            "Enough protein, fibre and colour on your plate. Real meals — not a list of forbidden foods.",
        ),
        (
            "02",
            "Move well.",
            "Strengthen. Walk. Sweat a little. Choose movement that makes the rest of your day feel easier.",
        ),
        (
            "03",
            "Recover.",
            "Sleep, water and a rhythm you can keep. That&rsquo;s where the energy comes back.",
        ),
    ]
    play_rows = ""
    for num, head, body in plays:
        play_rows += f"""
              <tr>
                <td width="62" valign="top" style="width:62px;padding:22px 0 22px;border-top:1px solid #314329;font-family:{ARIAL_BLACK};font-size:30px;line-height:1;color:#d9f36b;">{num}</td>
                <td valign="top" style="padding:22px 0;border-top:1px solid #314329;">
                  <p style="margin:0;font-family:{ARIAL_BLACK};font-size:17px;line-height:1.2;letter-spacing:1.2px;text-transform:uppercase;color:#f6f2e5;">{head}</p>
                  <p style="margin:0;padding-top:7px;font-family:{MANROPE};font-size:14.5px;line-height:1.72;color:#b8c3ad;">{body}</p>
                </td>
              </tr>"""

    style = (
        """
    @media screen and (max-width:620px) {
      .hero-word { font-size:50px !important; letter-spacing:-2.2px !important; }
      .hero-sub { font-size:27px !important; line-height:1.24 !important; }
      .playbook-title { font-size:31px !important; line-height:1.12 !important; }
      .lime-title { font-size:31px !important; line-height:1.08 !important; }
      .smoothie-img { height:auto !important; }
      .quote-big { font-size:27px !important; line-height:1.3 !important; }
    }
"""
        + RESPONSIVE_COMMON
    )

    content = f"""\
      <table role="presentation" border="0" cellpadding="0" cellspacing="0" width="100%" bgcolor="#0a1108" style="background-color:#0a1108;">
        <tr>
          <td align="center" style="padding:24px 12px 30px;">
            <table role="presentation" class="email-container" border="0" cellpadding="0" cellspacing="0" width="600" bgcolor="#12200f" style="width:600px;max-width:600px;background-color:#12200f;">

              <!-- LIME STRIPE -->
              <tr><td bgcolor="#d9f36b" height="6" style="height:6px;background-color:#d9f36b;font-size:0;line-height:0;">&nbsp;</td></tr>

              <!-- MASTHEAD -->
              <tr>
                <td class="px" style="padding:22px 48px 0;">
                  <table role="presentation" border="0" cellpadding="0" cellspacing="0" width="100%">
                    <tr>
                      <td valign="middle" style="font-family:{ARIAL};font-size:12px;line-height:1.2;font-weight:800;letter-spacing:2.6px;color:#f6f2e5;">
                        NUTRIALIMENT
                        <span style="display:block;padding-top:5px;font-family:{MANROPE};font-size:8px;letter-spacing:2.3px;font-weight:600;color:#a8b89a;">BY MANSI</span>
                      </td>
                      <td class="hide-sm" align="right" valign="middle" style="font-family:{MANROPE};font-size:9px;line-height:1.4;font-weight:700;letter-spacing:2.1px;color:#d9f36b;">
                        THE COMEBACK ISSUE&nbsp;·&nbsp;2027
                      </td>
                    </tr>
                  </table>
                </td>
              </tr>

              <!-- HERO -->
              <tr>
                <td class="px" style="padding:42px 48px 0;">
                  <p style="margin:0;font-family:{MANROPE};font-size:10px;line-height:1.5;font-weight:700;letter-spacing:3px;text-transform:uppercase;color:#d9f36b;">The official start of your</p>
                  <h1 class="hero-word" style="margin:0;padding-top:12px;font-family:{ARIAL_BLACK};font-size:82px;line-height:0.9;font-weight:900;letter-spacing:-4px;color:#d9f36b;text-transform:uppercase;mso-line-height-rule:exactly;">
                    Comeback
                  </h1>
                  <p class="hero-sub" style="margin:0;padding-top:25px;font-family:{GEORGIA};font-size:31px;line-height:1.28;font-style:italic;color:#f6f2e5;">
                    The holidays were a blast. Now let&rsquo;s get back in shape — and stay there this time.
                  </p>
                  <p style="margin:0;padding-top:19px;font-family:{MANROPE};font-size:15.5px;line-height:1.75;color:#b8c3ad;">
                    No crash diets. No punishing workouts. No January heroics. Just a personal, science-backed plan that meets you where you are — and gets you feeling strong again.
                  </p>
                </td>
              </tr>

              <!-- CTA -->
              <tr>
                <td class="px" style="padding:28px 48px 36px;">
                  {button("START MY COMEBACK &rarr;", cta_top, bg="#d9f36b", fg="#12200f", width=272, height=54, font_size=14, letter_spacing="0.8px", weight="800")}
                  <p style="margin:0;padding-top:16px;font-family:{MANROPE};font-size:12.5px;line-height:1.6;color:#a8b89a;">
                    Free consultation&nbsp;·&nbsp;No obligation<br>
                    <a href="{esc(wa_link)}" target="_blank" style="color:#d9f36b;font-weight:700;text-decoration:underline;">or WhatsApp Mansi &rarr;</a>
                  </p>
                </td>
              </tr>

              <!-- PHOTO BREAK -->
              <tr>
                <td style="border-top:1px solid #314329;border-bottom:1px solid #314329;background-color:#f5f5f1;">
                  <a href="{esc(recipes_link)}" target="_blank">
                    <img class="smoothie-img" src="https://nutrialiment.in/assets/recipes/sports-smoothie.jpg" width="600" height="400" alt="A vibrant green smoothie bowl topped with mango, strawberries, blackberries, coconut and mint." style="display:block;width:100%;max-width:600px;height:400px;border:0;object-fit:cover;">
                  </a>
                </td>
              </tr>
              <tr>
                <td class="px" style="padding:18px 48px 0;">
                  <p style="margin:0;font-family:{MANROPE};font-size:9px;line-height:1.5;font-weight:700;letter-spacing:2.5px;text-transform:uppercase;color:#d9f36b;">Fuel you&rsquo;ll actually crave</p>
                  <p style="margin:0;padding-top:8px;font-family:{MANROPE};font-size:14px;line-height:1.7;color:#b8c3ad;">
                    A colourful bowl from the NutriAliment recipe library. Because eating well should taste like something you look forward to.
                    <a href="{esc(recipes_link)}" target="_blank" style="color:#d9f36b;font-weight:700;text-decoration:underline;white-space:nowrap;">See the recipes &rarr;</a>
                  </p>
                </td>
              </tr>

              <!-- PLAYBOOK -->
              <tr>
                <td class="px" style="padding:42px 48px 0;">
                  <p style="margin:0;font-family:{MANROPE};font-size:10px;line-height:1.5;font-weight:700;letter-spacing:3px;text-transform:uppercase;color:#d9f36b;">The comeback playbook</p>
                  <h2 class="playbook-title" style="margin:0;padding-top:15px;font-family:{GEORGIA};font-size:36px;line-height:1.17;font-weight:400;font-style:italic;letter-spacing:-0.4px;color:#f6f2e5;">
                    Three moves.<br>Zero punishment.
                  </h2>
                  <table role="presentation" border="0" cellpadding="0" cellspacing="0" width="100%">
{play_rows}
                  </table>
                </td>
              </tr>

              <!-- QUOTE -->
              <tr>
                <td class="px" style="padding:44px 48px 44px;">
                  <table role="presentation" border="0" cellpadding="0" cellspacing="0" width="100%">
                    <tr>
                      <td width="4" bgcolor="#d9f36b" style="width:4px;background-color:#d9f36b;font-size:0;line-height:0;">&nbsp;</td>
                      <td style="padding-left:22px;">
                        <p class="quote-big" style="margin:0;font-family:{GEORGIA};font-size:34px;line-height:1.3;font-style:italic;color:#f6f2e5;">
                          &ldquo;You didn&rsquo;t undo the holidays. You lived a little. Now let&rsquo;s pick up right where you left off.&rdquo;
                        </p>
                        <p style="margin:0;padding-top:15px;font-family:{MANROPE};font-size:10px;line-height:1.5;font-weight:700;letter-spacing:2.2px;text-transform:uppercase;color:#a8b89a;">Mansi Chadha, NutriAliment</p>
                      </td>
                    </tr>
                  </table>
                </td>
              </tr>

              <!-- LIME CTA PANEL -->
              <tr>
                <td bgcolor="#d9f36b" class="px" style="padding:42px 48px 44px;background-color:#d9f36b;">
                  <p style="margin:0;font-family:{MANROPE};font-size:10px;line-height:1.5;font-weight:800;letter-spacing:2.7px;text-transform:uppercase;color:#2b3b1c;">No guilt. No gimmicks. Just your plan.</p>
                  <h2 class="lime-title" style="margin:0;padding-top:14px;font-family:{ARIAL_BLACK};font-size:37px;line-height:1.05;font-weight:900;letter-spacing:-0.8px;text-transform:uppercase;color:#12200f;">
                    Ready when<br>you are.
                  </h2>
                  <p style="margin:0;padding-top:14px;font-family:{MANROPE};font-size:15px;line-height:1.7;color:#233419;">
                    Book a free consultation. We&rsquo;ll talk about your goals, your plate, and a plan that fits your real life.
                  </p>
                  <div style="padding-top:22px;">
                    {button("START MY COMEBACK &rarr;", cta_bottom, bg="#12200f", fg="#d9f36b", width=272, height=54, font_size=14, letter_spacing="0.8px", weight="800")}
                  </div>
                  <p style="margin:0;padding-top:15px;font-family:{MANROPE};font-size:13px;line-height:1.6;color:#233419;">
                    Or <a href="{esc(wa_link)}" target="_blank" style="color:#12200f;font-weight:700;text-decoration:underline;">WhatsApp Mansi</a> for a free consultation.
                  </p>
                </td>
              </tr>

{footer(bg="#0a1108", text="#f6f2e5", muted="#9dad91", divider="#293823", accent="#d9f36b", icon_filter="border:1px solid #3c5031;")}
            </table>
          </td>
        </tr>
      </table>"""

    return document(
        title="Holiday mode: off. Comeback mode: on. | NutriAliment by Mansi",
        concept="02 — The Comeback",
        body_bg="#0a1108",
        preheader_text="You had a blast. Now let's get back in shape — without the guilt or crash diets.",
        preheader_color="#0a1108",
        style=style,
        content=content,
    )


# ===========================================================================
# MOCK 03 — THE RESET MENU
# Warm, appetite-led restaurant menu: cream paper, terracotta, Georgia italics.
# ===========================================================================


def build_mock_03() -> str:
    cta_recipes = site_url("/recipes/", "mock-03-hero-cta")
    cta_bottom = site_url("/", "mock-03-bottom-cta")
    recipe_url = site_url("/recipes/coconut-greens-tofu-bowl/", "mock-03-featured-recipe")
    wa_link = wa_url("Hi Mansi, I'd like to book a free consultation. I'm ready for the Reset Menu.")

    courses = [
        (
            "Starter",
            "Water, first.",
            "A full glass before your first coffee. Hydration is the quietest head start.",
        ),
        (
            "The main",
            "The colour plate.",
            "Mostly vegetables, a palm of protein and a smart carb. Real ghee, real rice, real food — portioned for you, not for the internet.",
        ),
        (
            "On the side",
            "A ten-minute walk.",
            "After your biggest meal. No gym gear, no special app. Just a little movement.",
        ),
        (
            "Dessert",
            "Something sweet.",
            "Fruit, dark chocolate, or seconds of the good stuff — eaten slowly, without guilt.",
        ),
    ]
    course_rows = ""
    for index, (label, title, desc) in enumerate(courses):
        course_rows += f"""
              <tr>
                <td width="78" valign="top" style="width:78px;padding:22px 0 4px;border-top:1px solid #d4c2a3;">
                  <p style="margin:0;padding-top:4px;font-family:{MANROPE};font-size:9px;line-height:1.5;font-weight:800;letter-spacing:1.9px;text-transform:uppercase;color:#a64128;">{label}</p>
                  <p style="margin:0;padding-top:8px;font-family:{GEORGIA};font-size:21px;line-height:1.2;font-style:italic;color:#7a6958;">0{index + 1}</p>
                </td>
                <td valign="top" style="padding:22px 0 4px;border-top:1px solid #d4c2a3;">
                  <h3 style="margin:0;font-family:{GEORGIA};font-size:25px;line-height:1.2;font-weight:400;font-style:italic;color:#2f2318;">{title}</h3>
                  <p style="margin:0;padding-top:5px;font-family:{MANROPE};font-size:14px;line-height:1.72;color:#5c4a3a;">{desc}</p>
                </td>
              </tr>"""

    style = (
        RESPONSIVE_COMMON
        + """
    @media screen and (max-width:620px) {
      .h1 { font-size:45px !important; line-height:1.03 !important; letter-spacing:-1px !important; }
      .h2 { font-size:32px !important; line-height:1.15 !important; }
      .body-lg { font-size:16px !important; line-height:1.68 !important; }
      .menu-pad { padding-left:22px !important; padding-right:22px !important; }
      .course-label { width:62px !important; }
      .course-title { font-size:22px !important; }
      .quote-big { font-size:27px !important; line-height:1.3 !important; }
      .no-wrap-sm { white-space:nowrap !important; }
    }
"""
    )

    content = f"""\
      <table role="presentation" border="0" cellpadding="0" cellspacing="0" width="100%" bgcolor="#e7dcc8" style="background-color:#e7dcc8;">
        <tr>
          <td align="center" style="padding:24px 12px 30px;">
            <table role="presentation" class="email-container" border="0" cellpadding="0" cellspacing="0" width="600" bgcolor="#fcf7ec" style="width:600px;max-width:600px;background-color:#fcf7ec;border:1px solid #d7c9ae;">

              <!-- MASTHEAD -->
              <tr>
                <td class="px" style="padding:26px 48px 0;">
                  <table role="presentation" border="0" cellpadding="0" cellspacing="0" width="100%">
                    <tr>
                      <td width="34" valign="middle" style="width:34px;">
                        <img src="https://nutrialiment.in/assets/apple-touch-icon.png" width="32" height="32" alt="NutriAliment leaf mark" style="display:block;border-radius:50%;">
                      </td>
                      <td valign="middle" style="padding-left:11px;font-family:{FRAUNCES};font-size:22px;line-height:1;color:#2f2318;">
                        NutriAliment
                        <span style="display:block;margin-top:5px;font-family:{MANROPE};font-size:8px;letter-spacing:2.4px;font-weight:700;color:#756552;">BY MANSI</span>
                      </td>
                      <td class="hide-sm" align="right" valign="middle" style="font-family:{MANROPE};font-size:9px;font-weight:700;letter-spacing:2.1px;color:#756552;text-transform:uppercase;">
                        The Reset Edit&nbsp;·&nbsp;January 2027
                      </td>
                    </tr>
                  </table>
                </td>
              </tr>
              <tr>
                <td class="px" style="padding:16px 48px 0;">
                  <table role="presentation" border="0" cellpadding="0" cellspacing="0" width="100%">
                    <tr><td style="height:1px;line-height:0;font-size:0;background-color:#d9ccb3;">&nbsp;</td></tr>
                  </table>
                </td>
              </tr>

              <!-- HERO -->
              <tr>
                <td class="px" style="padding:42px 48px 0;">
                  <p style="margin:0;font-family:{MANROPE};font-size:10px;line-height:1.5;font-weight:700;letter-spacing:3px;text-transform:uppercase;color:#a64128;">After the feast</p>
                  <h1 class="h1" style="margin:0;padding-top:16px;font-family:{GEORGIA};font-size:55px;line-height:1.05;font-weight:400;letter-spacing:-1.2px;color:#2f2318;mso-line-height-rule:exactly;">
                    Christmas was delicious.<br>
                    <span style="font-style:italic;color:#a64128;">January can be too.</span>
                  </h1>
                  <p class="body-lg" style="margin:0;padding-top:24px;font-family:{MANROPE};font-size:16.5px;line-height:1.72;color:#5c4a3a;">
                    You feasted. You celebrated. You lived. Now here&rsquo;s a menu to bring your energy back — no cleanses, no guilt, no skipped meals. Just real food, in the right rhythm.
                  </p>
                </td>
              </tr>

              <!-- CTA -->
              <tr>
                <td class="px" style="padding:28px 48px 32px;">
                  {button("OPEN THE RESET MENU &rarr;", cta_recipes, bg="#2f3c28", fg="#fcf7ec", width=275, height=52, font_size=14, letter_spacing="0.7px", weight="700")}
                  <p style="margin:0;padding-top:15px;font-family:{MANROPE};font-size:12.5px;line-height:1.6;color:#756552;">
                    Free consultation&nbsp;·&nbsp;No obligation&nbsp;·&nbsp;
                    <a href="{esc(wa_link)}" target="_blank" style="color:#8b3c27;font-weight:700;text-decoration:underline;">WhatsApp Mansi &rarr;</a>
                  </p>
                </td>
              </tr>

              <!-- FEATURED DISH -->
              <tr>
                <td style="border-top:1px solid #d9ccb3;border-bottom:1px solid #d9ccb3;">
                  <a href="{esc(recipe_url)}" target="_blank">
                    <img src="https://nutrialiment.in/assets/recipes/masala-paneer-bowl.jpg" width="600" height="400" alt="A warmly lit bowl of golden curry with tofu, greens and fresh herbs." style="display:block;width:100%;max-width:600px;height:auto;border:0;">
                  </a>
                </td>
              </tr>
              <tr>
                <td class="px" style="padding:15px 48px 0;">
                  <p style="margin:0;font-family:{MANROPE};font-size:9px;line-height:1.6;font-weight:700;letter-spacing:2.3px;text-transform:uppercase;color:#a64128;">Today&rsquo;s special, from the recipe library</p>
                  <p style="margin:0;padding-top:5px;font-family:{GEORGIA};font-size:22px;line-height:1.35;font-style:italic;color:#2f2318;">
                    <a href="{esc(recipe_url)}" target="_blank" style="color:#2f2318;text-decoration:none;">Coconut greens and tofu bowl <span style="font-family:{MANROPE};font-size:14px;font-style:normal;text-decoration:underline;color:#8b3c27;">&rarr;</span></a>
                  </p>
                </td>
              </tr>

              <!-- THE MENU -->
              <tr>
                <td class="px" style="padding:38px 48px 0;">
                  <table role="presentation" class="menu-pad" border="0" cellpadding="0" cellspacing="0" width="100%" bgcolor="#f7ecd7" style="border:1px solid #cdb994;background-color:#f7ecd7;">
                    <tr>
                      <td style="padding:32px 30px 8px;">
                        <p style="margin:0;text-align:center;font-family:{MANROPE};font-size:9px;line-height:1.6;font-weight:800;letter-spacing:3px;text-transform:uppercase;color:#756552;">NutriAliment&nbsp;·&nbsp;Est. for real life</p>
                        <h2 class="h2" style="margin:0;padding-top:8px;text-align:center;font-family:{GEORGIA};font-size:44px;line-height:1.1;font-weight:400;letter-spacing:-0.6px;color:#2f2318;">
                          The Reset <span style="font-style:italic;color:#a64128;">Menu</span>
                        </h2>
                        <p style="margin:0;padding-top:8px;text-align:center;font-family:{GEORGIA};font-size:17px;line-height:1.45;font-style:italic;color:#756552;">
                          Four courses. Zero cleanses.
                        </p>
                      </td>
                    </tr>
                    <tr>
                      <td style="padding:16px 30px 26px;">
                        <table role="presentation" border="0" cellpadding="0" cellspacing="0" width="100%">
{course_rows}
                        </table>
                        <p style="margin:0;padding-top:22px;font-family:{MANROPE};font-size:13px;line-height:1.7;color:#5c4a3a;text-align:center;">
                          No juice cleanses. No &ldquo;detox&rdquo; teas. No skipped meals.<br>
                          <span style="font-family:{GEORGIA};font-size:18px;font-style:italic;color:#2f2318;">Just food that brings you back.</span>
                        </p>
                      </td>
                    </tr>
                  </table>
                </td>
              </tr>

              <!-- CHEF'S NOTE -->
              <tr>
                <td class="px" style="padding:36px 48px 0;">
                  <table role="presentation" border="0" cellpadding="0" cellspacing="0" width="100%">
                    <tr>
                      <td width="54" valign="top" style="width:54px;">
                        <img src="https://nutrialiment.in/assets/mansi-avatar.jpg" width="50" height="50" alt="Mansi Chadha" style="display:block;border-radius:50%;border:1px solid #cdb994;">
                      </td>
                      <td valign="top" style="padding-left:14px;">
                        <p style="margin:0;font-family:{MANROPE};font-size:9px;line-height:1.5;font-weight:700;letter-spacing:2.3px;text-transform:uppercase;color:#a64128;">Chef&rsquo;s note, from Mansi</p>
                        <p style="margin:0;padding-top:6px;font-family:{GEORGIA};font-size:20px;line-height:1.45;font-style:italic;color:#2f2318;">
                          &ldquo;Your body already knows how to detox. What it needs is enough real food, the right foods for you, and a routine you can keep.&rdquo;
                        </p>
                        <p style="margin:0;padding-top:9px;font-family:{MANROPE};font-size:12px;line-height:1.6;color:#756552;">
                          Mansi Chadha&nbsp;·&nbsp;Clinical &amp; Sports Nutritionist
                        </p>
                      </td>
                    </tr>
                  </table>
                </td>
              </tr>

              <!-- BOTTOM CTA -->
              <tr>
                <td class="px" style="padding:36px 48px 0;">
                  <table role="presentation" border="0" cellpadding="0" cellspacing="0" width="100%">
                    <tr><td style="height:1px;line-height:0;font-size:0;background-color:#d9ccb3;">&nbsp;</td></tr>
                  </table>
                  <h2 class="h2" style="margin:0;padding-top:26px;font-family:{GEORGIA};font-size:34px;line-height:1.16;font-weight:400;letter-spacing:-0.4px;color:#2f2318;">
                    Your table is <span style="font-style:italic;color:#a64128;">waiting.</span>
                  </h2>
                  <p style="margin:0;padding-top:11px;font-family:{MANROPE};font-size:15px;line-height:1.75;color:#5c4a3a;">
                    Explore the recipe library at nutrialiment.in — or book a free consultation and we&rsquo;ll write a plan around your plate, your pace and your life.
                  </p>
                  <div style="padding-top:22px;">
                    {button("FIND YOUR PLAN &rarr;", cta_bottom, bg="#2f3c28", fg="#fcf7ec", width=232, height=52, font_size=14, letter_spacing="0.7px", weight="700")}
                  </div>
                  <p style="margin:0;padding-top:15px;font-family:{MANROPE};font-size:13px;line-height:1.6;color:#5c4a3a;">
                    Or <a href="{esc(wa_link)}" target="_blank" style="color:#8b3c27;font-weight:700;text-decoration:underline;">WhatsApp Mansi</a> for a free, no-obligation consultation.
                  </p>
                  <p style="margin:0;padding-top:22px;font-family:{MANROPE};font-size:12.5px;line-height:1.8;color:#756552;">
                    Still hungry? More from the recipe library:
                    <a href="{esc(site_url('/recipes/beetroot-lentil-soup/', 'mock-03-recipe-soup'))}" target="_blank" style="color:#8b3c27;text-decoration:underline;">Beetroot &amp; lentil soup</a>,
                    <a href="{esc(site_url('/recipes/blueberry-oats-bowl/', 'mock-03-recipe-oats'))}" target="_blank" style="color:#8b3c27;text-decoration:underline;">blueberry oats bowl</a>,
                    <a href="{esc(site_url('/recipes/moong-dal-cheela/', 'mock-03-recipe-cheela'))}" target="_blank" style="color:#8b3c27;text-decoration:underline;">moong dal cheela</a>.
                  </p>
                </td>
              </tr>

{footer(bg="#fcf7ec", text="#2f2318", muted="#756552", divider="#d9ccb3", accent="#8b3c27")}
            </table>
          </td>
        </tr>
      </table>"""

    return document(
        title="Christmas was delicious. January can be too. | NutriAliment",
        concept="03 — The Reset Menu",
        body_bg="#e7dcc8",
        preheader_text="No cleanses. No guilt. Just real food that brings you back to yourself.",
        preheader_color="#e7dcc8",
        style=style,
        content=content,
    )


# ===========================================================================
# MOCK 04 — A NOTE FROM MANSI
# Intimate personal letter on warm stationery, handwritten signature.
# ===========================================================================


def build_mock_04() -> str:
    cta_top = site_url("/", "mock-04-hero-cta")
    cta_bottom = site_url("/", "mock-04-bottom-cta")
    wa_link = wa_url("Hi Mansi, I read your New Year note. I'd like to book a free consultation.")
    greeting = "{{ contact.FIRSTNAME|default:\"there\" }}"

    letter_paragraphs = [
        "I hope your Christmas was full of good food, good company and a little too much dessert.",
        "If you&rsquo;re feeling a little off after the celebrations, you&rsquo;re not alone. You haven&rsquo;t &ldquo;ruined&rdquo; anything — and you don&rsquo;t need to earn your food back.",
        "Every year, in the quiet week between Christmas and New Year, I hear the same thing: &ldquo;I&rsquo;ll start a strict diet on Monday.&rdquo; So before you sign up for the next cleanse, can I offer another way?",
    ]
    letter_html = ""
    for paragraph in letter_paragraphs:
        letter_html += f"""
                  <p style="margin:0;padding-top:18px;font-family:{FRAUNCES};font-size:18.5px;line-height:1.78;color:#32281f;">{paragraph}</p>"""

    style = (
        RESPONSIVE_COMMON
        + """
    @media screen and (max-width:620px) {
      .h1 { font-size:43px !important; line-height:1.05 !important; letter-spacing:-1px !important; }
      .h1 em { font-style:italic; }
      .letter-p { font-size:17px !important; line-height:1.75 !important; }
      .signature { font-size:50px !important; }
      .quote-big { font-size:28px !important; line-height:1.3 !important; }
      .greeting { font-size:30px !important; }
    }
"""
    )

    content = f"""\
      <table role="presentation" border="0" cellpadding="0" cellspacing="0" width="100%" bgcolor="#e4dac7" style="background-color:#e4dac7;">
        <tr>
          <td align="center" style="padding:24px 12px 30px;">
            <table role="presentation" class="email-container" border="0" cellpadding="0" cellspacing="0" width="600" bgcolor="#fbf5e5" style="width:600px;max-width:600px;background-color:#fbf5e5;border:1px solid #d6c9b0;">

              <!-- MASTHEAD -->
              <tr>
                <td class="px" style="padding:26px 48px 0;">
                  <table role="presentation" border="0" cellpadding="0" cellspacing="0" width="100%">
                    <tr>
                      <td width="34" valign="middle" style="width:34px;">
                        <img src="https://nutrialiment.in/assets/apple-touch-icon.png" width="32" height="32" alt="NutriAliment leaf mark" style="display:block;border-radius:50%;">
                      </td>
                      <td valign="middle" style="padding-left:11px;font-family:{FRAUNCES};font-size:22px;line-height:1;color:#32281f;">
                        NutriAliment
                        <span style="display:block;margin-top:5px;font-family:{MANROPE};font-size:8px;letter-spacing:2.4px;font-weight:700;color:#7b6c5c;">BY MANSI</span>
                      </td>
                      <td class="hide-sm" align="right" valign="middle" style="font-family:{MANROPE};font-size:9px;font-weight:700;letter-spacing:2.1px;color:#7b6c5c;text-transform:uppercase;">
                        From the desk of Mansi&nbsp;·&nbsp;2027
                      </td>
                    </tr>
                  </table>
                </td>
              </tr>
              <tr>
                <td class="px" style="padding:16px 48px 0;">
                  <table role="presentation" border="0" cellpadding="0" cellspacing="0" width="100%">
                    <tr><td style="height:1px;line-height:0;font-size:0;background-color:#d6c9b0;">&nbsp;</td></tr>
                  </table>
                </td>
              </tr>

              <!-- HERO / SUBJECT AS HEADLINE -->
              <tr>
                <td class="px" style="padding:40px 48px 0;">
                  <p style="margin:0;font-family:{MANROPE};font-size:10px;line-height:1.5;font-weight:700;letter-spacing:3px;text-transform:uppercase;color:#a34d2e;">A note from Mansi</p>
                  <h1 class="h1" style="margin:0;padding-top:16px;font-family:{FRAUNCES};font-size:53px;line-height:1.06;font-weight:400;letter-spacing:-1.2px;color:#32281f;mso-line-height-rule:exactly;">
                    Let&rsquo;s skip<br>&ldquo;new year,<br><em>new you&rdquo;</em><br>this year.
                  </h1>
                  <p class="body-lg" style="margin:0;padding-top:22px;font-family:{MANROPE};font-size:16px;line-height:1.7;color:#55473b;">
                    You had a lovely holiday. You don&rsquo;t need a whole new personality to show for it.
                  </p>
                </td>
              </tr>

              <!-- LETTER -->
              <tr>
                <td class="px" style="padding:26px 48px 0;">
                  <table role="presentation" border="0" cellpadding="0" cellspacing="0" width="100%">
                    <tr><td style="height:1px;line-height:0;font-size:0;background-color:#d6c9b0;">&nbsp;</td></tr>
                  </table>
                  <p class="greeting" style="margin:0;padding-top:28px;font-family:{GEORGIA};font-size:30px;line-height:1.25;font-style:italic;color:#32281f;">
                    Hi {greeting},
                  </p>
                  <div class="letter-p">
{letter_html}
                  </div>
                </td>
              </tr>

              <!-- PULL QUOTE -->
              <tr>
                <td class="px" style="padding:32px 48px 0;">
                  <table role="presentation" border="0" cellpadding="0" cellspacing="0" width="100%" bgcolor="#edf0e3" style="background-color:#edf0e3;border-radius:3px;">
                    <tr>
                      <td style="padding:30px 30px 31px;">
                        <p style="margin:0;font-family:{GEORGIA};font-size:14px;line-height:1.4;color:#5c7350;">&#10022;</p>
                        <p class="quote-big" style="margin:0;padding-top:10px;font-family:{GEORGIA};font-size:33px;line-height:1.32;font-style:italic;color:#2e3c26;">
                          Your body doesn&rsquo;t need to be punished for enjoying the holidays. It needs real meals, enough protein and fibre, sleep, movement — and a plan you can actually keep.
                        </p>
                      </td>
                    </tr>
                  </table>
                </td>
              </tr>

              <!-- LETTER CONTINUED + SIGNATURE -->
              <tr>
                <td class="px" style="padding:26px 48px 0;">
                  <p class="letter-p" style="margin:0;padding-top:0;font-family:{FRAUNCES};font-size:18.5px;line-height:1.78;color:#32281f;">
                    So this new year, let&rsquo;s skip the crash diets. Let&rsquo;s get you back to feeling strong, clear and like yourself again — in a way that fits your life.
                  </p>
                  <p class="letter-p" style="margin:0;padding-top:18px;font-family:{FRAUNCES};font-size:18.5px;line-height:1.78;color:#32281f;">
                    I&rsquo;d love to help you do it your way.
                  </p>
                  <p style="margin:0;padding-top:24px;font-family:{GEORGIA};font-size:17px;line-height:1.5;color:#55473b;">Warmly,</p>
                  <table role="presentation" border="0" cellpadding="0" cellspacing="0" width="100%">
                    <tr>
                      <td valign="bottom" class="signature" style="font-family:Caveat, 'Bradley Hand', 'Segoe Script', cursive;font-size:42px;line-height:1;color:#2f3c28;padding-top:2px;">
                        Mansi
                      </td>
                    </tr>
                  </table>
                  <table role="presentation" border="0" cellpadding="0" cellspacing="0" width="100%">
                    <tr>
                      <td width="50" valign="middle" style="width:50px;padding-top:10px;">
                        <img src="https://nutrialiment.in/assets/mansi-avatar.jpg" width="44" height="44" alt="Mansi Chadha" style="display:block;border-radius:50%;border:1px solid #cdbfa5;">
                      </td>
                      <td valign="middle" style="padding-top:10px;padding-left:12px;font-family:{MANROPE};font-size:12px;line-height:1.6;color:#7b6c5c;">
                        Mansi Chadha<br>Clinical &amp; Sports Nutritionist · NutriAliment by Mansi
                      </td>
                    </tr>
                  </table>
                </td>
              </tr>

              <!-- P.S. -->
              <tr>
                <td class="px" style="padding:30px 48px 0;">
                  <table role="presentation" border="0" cellpadding="0" cellspacing="0" width="100%" bgcolor="#f3e7d4" style="background-color:#f3e7d4;border-left:3px solid #a34d2e;">
                    <tr>
                      <td style="padding:20px 22px 21px;">
                        <p style="margin:0;font-family:{MANROPE};font-size:10px;line-height:1.5;font-weight:800;letter-spacing:2.2px;text-transform:uppercase;color:#a34d2e;">P.S. Start small</p>
                        <p style="margin:0;padding-top:6px;font-family:{MANROPE};font-size:14px;line-height:1.72;color:#55473b;">
                          If you do one thing this week, make it this: add a protein to breakfast. Eggs, paneer, tofu, curd or dal — pick one you enjoy. Small, steady choices beat grand plans.
                        </p>
                      </td>
                    </tr>
                  </table>
                </td>
              </tr>

              <!-- CTA -->
              <tr>
                <td class="px" style="padding:34px 48px 0;">
                  <h2 style="margin:0;font-family:{FRAUNCES};font-size:32px;line-height:1.2;font-weight:400;letter-spacing:-0.3px;color:#32281f;">
                    When you&rsquo;re ready, <span style="font-style:italic;color:#a34d2e;">I&rsquo;m here.</span>
                  </h2>
                  <p style="margin:0;padding-top:10px;font-family:{MANROPE};font-size:15px;line-height:1.75;color:#55473b;">
                    Explore NutriAliment at nutrialiment.in, or send me a WhatsApp for a free, no-obligation consultation. We&rsquo;ll find your way back — together.
                  </p>
                  <div style="padding-top:21px;">
                    {button("VISIT NUTRIALIMENT.IN &rarr;", cta_bottom, bg="#1d2c1a", fg="#fbf5e5", width=274, height=52, font_size=14, letter_spacing="0.6px", weight="700")}
                  </div>
                  <p style="margin:0;padding-top:15px;font-family:{MANROPE};font-size:13px;line-height:1.6;color:#55473b;">
                    Or <a href="{esc(wa_link)}" target="_blank" style="color:#8b3c27;font-weight:700;text-decoration:underline;">WhatsApp Mansi &rarr;</a> for a free consultation.
                  </p>
                </td>
              </tr>

              <!-- SIGN-OFF LINE -->
              <tr>
                <td class="px" style="padding:34px 48px 0;">
                  <table role="presentation" border="0" cellpadding="0" cellspacing="0" width="100%">
                    <tr>
                      <td style="padding-top:24px;border-top:1px solid #d6c9b0;text-align:center;font-family:{GEORGIA};font-size:18px;line-height:1.5;font-style:italic;color:#5a6654;">
                        Your body is unique. Your nutrition should be too.
                      </td>
                    </tr>
                  </table>
                </td>
              </tr>

{footer(bg="#fbf5e5", text="#32281f", muted="#7b6c5c", divider="#d6c9b0", accent="#8b3c27")}
            </table>
          </td>
        </tr>
      </table>"""

    return document(
        title="Let's skip 'new year, new you' this year. | NutriAliment by Mansi",
        concept="04 — A Note from Mansi",
        body_bg="#e4dac7",
        preheader_text="A post-holiday note from Mansi: no guilt, no crash diets — just a kinder way back.",
        preheader_color="#e4dac7",
        style=style,
        content=content,
    )


# ===========================================================================
# MOCK 05 — THE 12 DAYS OF YOU
# Playful bento-grid sequel to the 12 days of Christmas: sage, forest, terracotta.
# ===========================================================================


def build_mock_05() -> str:
    cta_top = site_url("/", "mock-05-hero-cta")
    cta_bottom = site_url("/", "mock-05-bottom-cta")
    wa_link = wa_url("Hi Mansi, I'm starting my 12 Days of You. I'd like to book a free consultation.")
    greeting = "{{ contact.FIRSTNAME|default:\"there\" }}"

    days = [
        ("Water first.", "One full glass before your morning coffee.", "Water", "dark"),
        ("Front-load breakfast.", "Add eggs, paneer, tofu, curd or dal.", "Protein", "sage"),
        ("Fill half the plate.", "Vegetables at lunch and dinner.", "Colour", "ivory"),
        ("Walk for ten.", "After your biggest meal of the day.", "Move", "sage"),
        ("Sweet, covered.", "Reach for fruit when the craving hits.", "Fruit", "ivory"),
        ("Put the fork down.", "Between bites. Chew. Taste.", "Slow", "sage"),
        ("Five slow breaths.", "Before you start eating.", "Breathe", "ivory"),
        ("A handful of nuts.", "Or seeds, on one meal today.", "Seeds", "sage"),
        ("Meal, no screen.", "Just the plate and the company.", "Unplug", "ivory"),
        ("Fifteen minutes earlier.", "Set a bedtime alarm tonight.", "Sleep", "sage"),
        ("Tomorrow&rsquo;s breakfast.", "Write it down before bed.", "Plan", "ivory"),
        ("Choose just one.", "The one that fits your life. Start there.", "Make it yours", "terracotta"),
    ]
    tile_colors = {
        "dark": ("#1d2c1a", "#f7f4e8", "#c9d6bb", "#d9e6bf", "#506346"),
        "sage": ("#e9eedc", "#1d2c1a", "#4a5a42", "#4f623f", "#d5dcc4"),
        "ivory": ("#fcfbf4", "#1d2c1a", "#4a5a42", "#8a6a3d", "#e2e0d1"),
        "terracotta": ("#963521", "#fff5e9", "#f4d6c9", "#fce1d3", "#aa4a32"),
    }
    rows = ""
    for i in range(0, 12, 2):
        cells = ""
        for j in (i, i + 1):
            title, desc, kicker, tone = days[j]
            bg, fg, muted, accent, border = tile_colors[tone]
            padding = "0 5px 10px 0" if j % 2 == 0 else "0 0 10px 5px"
            cells += f"""
                <td class="tile" width="50%" valign="top" bgcolor="{bg}" style="width:50%;padding:{padding};vertical-align:top;border-radius:12px;">
                  <table role="presentation" border="0" cellpadding="0" cellspacing="0" width="100%" bgcolor="{bg}" style="width:100%;background-color:{bg};border:1px solid {border};border-radius:12px;">
                    <tr>
                      <td class="tile-pad" style="padding:15px 17px 17px;">
                        <table role="presentation" border="0" cellpadding="0" cellspacing="0" width="100%">
                          <tr>
                            <td class="tile-num" style="font-family:{GEORGIA};font-size:28px;line-height:1;font-style:italic;color:{accent};">{j + 1:02d}</td>
                            <td align="right" class="tile-kicker" style="font-family:{MANROPE};font-size:8.5px;line-height:1.4;font-weight:800;letter-spacing:1.5px;text-transform:uppercase;color:{accent};">{kicker}</td>
                          </tr>
                        </table>
                        <p class="tile-title" style="margin:0;padding-top:14px;font-family:{FRAUNCES};font-size:20px;line-height:1.2;font-weight:500;color:{fg};">{title}</p>
                        <p class="tile-desc" style="margin:0;padding-top:5px;font-family:{MANROPE};font-size:13.5px;line-height:1.58;color:{muted};">{desc}</p>
                      </td>
                    </tr>
                  </table>
                </td>"""
        rows += f"""
              <tr>{cells}
              </tr>"""

    style = (
        RESPONSIVE_COMMON
        + """
    @media screen and (max-width:620px) {
      .h1 { font-size:44px !important; line-height:1.04 !important; letter-spacing:-1px !important; }
      .h2 { font-size:31px !important; line-height:1.15 !important; }
      .body-lg { font-size:16px !important; line-height:1.68 !important; }
      .tile-pad { padding:13px 12px 15px !important; }
      .tile-num { font-size:24px !important; }
      .tile-kicker { font-size:7.5px !important; letter-spacing:1.1px !important; }
      .tile-title { font-size:17px !important; line-height:1.18 !important; }
      .tile-desc { font-size:12.5px !important; line-height:1.5 !important; }
      .quote-big { font-size:27px !important; line-height:1.3 !important; }
      .greeting { font-size:18px !important; }
    }
"""
    )

    content = f"""\
      <table role="presentation" border="0" cellpadding="0" cellspacing="0" width="100%" bgcolor="#d8e0cc" style="background-color:#d8e0cc;">
        <tr>
          <td align="center" style="padding:24px 12px 30px;">
            <table role="presentation" class="email-container" border="0" cellpadding="0" cellspacing="0" width="600" bgcolor="#faf9ef" style="width:600px;max-width:600px;background-color:#faf9ef;border:1px solid #c4cfb5;">

              <!-- MASTHEAD -->
              <tr>
                <td class="px" style="padding:26px 48px 0;">
                  <table role="presentation" border="0" cellpadding="0" cellspacing="0" width="100%">
                    <tr>
                      <td width="34" valign="middle" style="width:34px;">
                        <img src="https://nutrialiment.in/assets/apple-touch-icon.png" width="32" height="32" alt="NutriAliment leaf mark" style="display:block;border-radius:50%;">
                      </td>
                      <td valign="middle" style="padding-left:11px;font-family:{FRAUNCES};font-size:22px;line-height:1;color:#1d2c1a;">
                        NutriAliment
                        <span style="display:block;margin-top:5px;font-family:{MANROPE};font-size:8px;letter-spacing:2.4px;font-weight:700;color:#5f7357;">BY MANSI</span>
                      </td>
                      <td class="hide-sm" align="right" valign="middle" style="font-family:{MANROPE};font-size:9px;font-weight:700;letter-spacing:2.1px;color:#5f7357;text-transform:uppercase;">
                        The holiday sequel&nbsp;·&nbsp;2027
                      </td>
                    </tr>
                  </table>
                </td>
              </tr>
              <tr>
                <td class="px" style="padding:16px 48px 0;">
                  <table role="presentation" border="0" cellpadding="0" cellspacing="0" width="100%">
                    <tr><td style="height:1px;line-height:0;font-size:0;background-color:#d5dcc4;">&nbsp;</td></tr>
                  </table>
                </td>
              </tr>

              <!-- HERO -->
              <tr>
                <td class="px" style="padding:40px 48px 0;">
                  <p style="margin:0;font-family:{MANROPE};font-size:10px;line-height:1.5;font-weight:700;letter-spacing:3px;text-transform:uppercase;color:#b4472f;">The holiday sequel</p>
                  <h1 class="h1" style="margin:0;padding-top:16px;font-family:{FRAUNCES};font-size:57px;line-height:1.04;font-weight:400;letter-spacing:-1.5px;color:#1d2c1a;mso-line-height-rule:exactly;">
                    12 Days of Christmas.<br>
                    <span style="font-style:italic;color:#b4472f;">12 Days of You.</span>
                  </h1>
                  <p class="body-lg" style="margin:0;padding-top:23px;font-family:{MANROPE};font-size:16.5px;line-height:1.72;color:#3e4a3c;">
                    The holidays were a blast. You don&rsquo;t need a new you in January — just a gentle way back to feeling like yourself. Here are twelve small things to try, one day at a time.
                  </p>
                  <p style="margin:0;padding-top:12px;font-family:{MANROPE};font-size:13px;line-height:1.6;font-weight:700;letter-spacing:0.3px;color:#5b6f52;">
                    No cleanse. No crash diet. No starting over on Monday.
                  </p>
                </td>
              </tr>

              <!-- CTA -->
              <tr>
                <td class="px" style="padding:25px 48px 28px;">
                  {button("EXPLORE NUTRIALIMENT.IN &rarr;", cta_top, bg="#1d2c1a", fg="#faf9ef", width=285, height=52, font_size=14, letter_spacing="0.6px", weight="700")}
                  <p style="margin:0;padding-top:15px;font-family:{MANROPE};font-size:12.5px;line-height:1.6;color:#5f7357;">
                    Free consultation&nbsp;·&nbsp;No obligation&nbsp;·&nbsp;
                    <a href="{esc(wa_link)}" target="_blank" style="color:#1d4a1f;font-weight:700;text-decoration:underline;">WhatsApp Mansi &rarr;</a>
                  </p>
                </td>
              </tr>

              <!-- 12-DAY GRID -->
              <tr>
                <td class="px" bgcolor="#eef1e3" style="padding:28px 48px 20px;background-color:#eef1e3;">
                  <table role="presentation" border="0" cellpadding="0" cellspacing="0" width="100%">
                    <tr>
                      <td style="padding:0;">
                        <p style="margin:0;font-family:{MANROPE};font-size:10px;line-height:1.5;font-weight:700;letter-spacing:2.7px;text-transform:uppercase;color:#5b6f52;">Hi {greeting},</p>
                        <h2 class="h2" style="margin:0;padding-top:12px;font-family:{GEORGIA};font-size:32px;line-height:1.18;font-weight:400;font-style:italic;color:#1d2c1a;">
                          Twelve little nudges.<br>One tiny step at a time.
                        </h2>
                      </td>
                    </tr>
                    <tr>
                      <td style="padding-top:22px;">
                        <table role="presentation" border="0" cellpadding="0" cellspacing="0" width="100%" style="width:100%;">
{rows}
                        </table>
                      </td>
                    </tr>
                  </table>
                </td>
              </tr>

              <!-- QUOTE -->
              <tr>
                <td class="px" style="padding:34px 48px 0;">
                  <p class="quote-big" style="margin:0;font-family:{GEORGIA};font-size:32px;line-height:1.3;font-style:italic;color:#1d2c1a;text-align:center;">
                    &ldquo;You don&rsquo;t have to do all twelve.<br>Start with one. That&rsquo;s how a new year begins.&rdquo;
                  </p>
                  <p style="margin:0;padding-top:13px;font-family:{MANROPE};font-size:10px;line-height:1.5;font-weight:700;letter-spacing:2.2px;text-transform:uppercase;color:#5f7357;text-align:center;">Mansi Chadha, NutriAliment</p>
                </td>
              </tr>

              <!-- BOTTOM CTA -->
              <tr>
                <td class="px" style="padding:34px 48px 0;">
                  <table role="presentation" border="0" cellpadding="0" cellspacing="0" width="100%">
                    <tr><td style="height:1px;line-height:0;font-size:0;background-color:#d5dcc4;">&nbsp;</td></tr>
                  </table>
                  <h2 class="h2" style="margin:0;padding-top:26px;font-family:{FRAUNCES};font-size:34px;line-height:1.16;font-weight:400;letter-spacing:-0.4px;color:#1d2c1a;">
                    This year, make it <span style="font-style:italic;color:#b4472f;">yours.</span>
                  </h2>
                  <p style="margin:0;padding-top:11px;font-family:{MANROPE};font-size:15px;line-height:1.75;color:#3e4a3c;">
                    This was just the warm-up. At NutriAliment, your plan is built around your body, your routine and your goals. Visit nutrialiment.in, or book a free consultation and let&rsquo;s make it personal.
                  </p>
                  <div style="padding-top:22px;">
                    {button("MAKE IT PERSONAL &rarr;", cta_bottom, bg="#1d2c1a", fg="#faf9ef", width=245, height=52, font_size=14, letter_spacing="0.6px", weight="700")}
                  </div>
                  <p style="margin:0;padding-top:15px;font-family:{MANROPE};font-size:13px;line-height:1.6;color:#3e4a3c;">
                    Or <a href="{esc(wa_link)}" target="_blank" style="color:#1d4a1f;font-weight:700;text-decoration:underline;">WhatsApp Mansi</a> for a free, no-obligation consultation.
                  </p>
                </td>
              </tr>

{footer(bg="#faf9ef", text="#1d2c1a", muted="#5f7357", divider="#d5dcc4", accent="#1d4a1f")}
            </table>
          </td>
        </tr>
      </table>"""

    return document(
        title="12 Days of Christmas. 12 Days of You. | NutriAliment by Mansi",
        concept="05 — The 12 Days of You",
        body_bg="#d8e0cc",
        preheader_text="Twelve tiny, doable ways to feel like yourself again. No extreme rules, no guilt.",
        preheader_color="#d8e0cc",
        style=style,
        content=content,
    )


# ===========================================================================
# ROUND 2 — THREE STYLE VARIANTS OF MOCK 04 ("A NOTE FROM MANSI")
# Same copy, same links, same theme. The CTA now appears directly after the
# hero, above the letter, with a short repeat at the foot.
# ===========================================================================

NOTE_VARIANT_DIR = ROOT / "note-variants"
NOTE_WA_MESSAGE = "Hi Mansi, I read your New Year note. I'd like to book a free consultation."
NOTE_PREHEADER = "A post-holiday note from Mansi: no guilt, no crash diets — just a kinder way back."
NOTE_TITLE = "Let's skip 'new year, new you' this year. | NutriAliment by Mansi"
NOTE_GREETING = "{{ contact.FIRSTNAME|default:\"there\" }}"

NOTE_PARAGRAPHS_1 = [
    "I hope your Christmas was full of good food, good company and a little too much dessert.",
    "If you&rsquo;re feeling a little off after the celebrations, you&rsquo;re not alone. You haven&rsquo;t &ldquo;ruined&rdquo; anything — and you don&rsquo;t need to earn your food back.",
    "Every year, in the quiet week between Christmas and New Year, I hear the same thing: &ldquo;I&rsquo;ll start a strict diet on Monday.&rdquo; So before you sign up for the next cleanse, can I offer another way?",
]
NOTE_PARAGRAPHS_2 = [
    "So this new year, let&rsquo;s skip the crash diets. Let&rsquo;s get you back to feeling strong, clear and like yourself again — in a way that fits your life.",
    "I&rsquo;d love to help you do it your way.",
]
NOTE_QUOTE_TEXT = (
    "Your body doesn&rsquo;t need to be punished for enjoying the holidays. "
    "It needs real meals, enough protein and fibre, sleep, movement — and a plan you can actually keep."
)
NOTE_PS_LABEL = "P.S. Start small"
NOTE_PS_TEXT = (
    "If you do one thing this week, make it this: add a protein to breakfast. "
    "Eggs, paneer, tofu, curd or dal — pick one you enjoy. Small, steady choices beat grand plans."
)
NOTE_CTA_HEADING = "When you&rsquo;re ready, <span style=\"font-style:italic;color:#a34d2e;\">I&rsquo;m here.</span>"
NOTE_CTA_BODY = (
    "Explore NutriAliment at nutrialiment.in, or send me a WhatsApp for a free, "
    "no-obligation consultation. We&rsquo;ll find your way back — together."
)
NOTE_CTA_LABEL = "VISIT NUTRIALIMENT.IN &rarr;"
NOTE_CTA_WA = "WhatsApp Mansi &rarr;"
NOTE_SIGNOFF = "Your body is unique. Your nutrition should be too."


def _note_wa_line(wa_link: str, link_color: str, text_color: str, size: int = 13) -> str:
    return (
        f'<p style="margin:0;padding-top:15px;font-family:{MANROPE};font-size:{size}px;'
        f'line-height:1.6;color:{text_color};">Or '
        f'<a href="{esc(wa_link)}" target="_blank" style="color:{link_color};font-weight:700;'
        f'text-decoration:underline;">{NOTE_CTA_WA}</a> for a free consultation.</p>'
    )


def build_note_style_a() -> str:
    """Style A — Warm Letter: the original stationery feel, CTA lifted above the letter."""
    cta_top = site_url("/", "note-style-a-top-cta")
    cta_bottom = site_url("/", "note-style-a-bottom-cta")
    logo_link = site_url("/", "note-style-a-header-logo")
    wa_link = wa_url(NOTE_WA_MESSAGE)

    letter_html = "".join(
        f"""
                  <p class="letter-p" style="margin:0;padding-top:18px;font-family:{FRAUNCES};font-size:18.5px;line-height:1.78;color:#32281f;">{p}</p>"""
        for p in NOTE_PARAGRAPHS_1
    )

    style = (
        RESPONSIVE_COMMON
        + """
    @media screen and (max-width:620px) {
      .h1 { font-size:42px !important; line-height:1.05 !important; letter-spacing:-1px !important; }
      .h1 em { font-style:italic; }
      .letter-p { font-size:17px !important; line-height:1.75 !important; }
      .signature { font-size:50px !important; }
      .quote-big { font-size:27px !important; line-height:1.3 !important; }
      .greeting { font-size:29px !important; }
      .cta-heading { font-size:27px !important; line-height:1.15 !important; }
      .cta-copy { font-size:14px !important; line-height:1.65 !important; }
    }
"""
    )

    content = f"""\
      <table role="presentation" border="0" cellpadding="0" cellspacing="0" width="100%" bgcolor="#e4dac7" style="background-color:#e4dac7;">
        <tr>
          <td align="center" style="padding:24px 12px 30px;">
            <table role="presentation" class="email-container" border="0" cellpadding="0" cellspacing="0" width="600" bgcolor="#fbf5e5" style="width:600px;max-width:600px;background-color:#fbf5e5;border:1px solid #d6c9b0;">

              <!-- MASTHEAD -->
              <tr>
                <td class="px" style="padding:26px 48px 0;">
                  <table role="presentation" border="0" cellpadding="0" cellspacing="0" width="100%">
                    <tr>
                      <td width="34" valign="middle" style="width:34px;">
                        {note_monogram_link(logo_link, 32)}
                      </td>
                      <td valign="middle" style="padding-left:11px;font-family:{FRAUNCES};font-size:22px;line-height:1.1;color:#32281f;">
                        <a href="{esc(logo_link)}" target="_blank" style="display:block;text-decoration:none;color:#32281f;font-family:{FRAUNCES};font-size:22px;line-height:1.1;">NutriAliment</a>
                        <p style="margin:3px 0 0;font-family:{MANROPE};font-size:8px;line-height:1.2;letter-spacing:2.4px;font-weight:700;color:#7b6c5c;">BY MANSI</p>
                      </td>
                      <td class="hide-sm" align="right" valign="middle" style="font-family:{MANROPE};font-size:9px;font-weight:700;letter-spacing:2.1px;color:#7b6c5c;text-transform:uppercase;">
                        From the desk of Mansi&nbsp;·&nbsp;2027
                      </td>
                    </tr>
                  </table>
                </td>
              </tr>
              <tr>
                <td class="px" style="padding:16px 48px 0;">
                  <table role="presentation" border="0" cellpadding="0" cellspacing="0" width="100%">
                    <tr><td style="height:1px;line-height:0;font-size:0;background-color:#d6c9b0;">&nbsp;</td></tr>
                  </table>
                </td>
              </tr>

              <!-- HERO -->
              <tr>
                <td class="px" style="padding:36px 48px 0;">
                  <p style="margin:0;font-family:{MANROPE};font-size:10px;line-height:1.5;font-weight:700;letter-spacing:3px;text-transform:uppercase;color:#a34d2e;">A note from Mansi</p>
                  <h1 class="h1" style="margin:0;padding-top:16px;font-family:{FRAUNCES};font-size:51px;line-height:1.06;font-weight:400;letter-spacing:-1.2px;color:#32281f;mso-line-height-rule:exactly;">
                    Let&rsquo;s skip<br>&ldquo;new year,<br><em>new you&rdquo;</em><br>this year.
                  </h1>
                  <p class="body-lg" style="margin:0;padding-top:20px;font-family:{MANROPE};font-size:16px;line-height:1.7;color:#55473b;">
                    You had a lovely holiday. You don&rsquo;t need a whole new personality to show for it.
                  </p>
                </td>
              </tr>

              <!-- EARLY CTA — moved up from the bottom -->
              <tr>
                <td class="px" style="padding:26px 48px 0;">
                  <table role="presentation" border="0" cellpadding="0" cellspacing="0" width="100%" bgcolor="#edf0e3" style="width:100%;background-color:#edf0e3;border-left:4px solid #a34d2e;border-radius:4px;">
                    <tr>
                      <td style="padding:22px 24px 22px;">
                        <h2 class="cta-heading" style="margin:0;font-family:{FRAUNCES};font-size:29px;line-height:1.2;font-weight:400;letter-spacing:-0.3px;color:#32281f;">
                          {NOTE_CTA_HEADING}
                        </h2>
                        <p class="cta-copy" style="margin:0;padding-top:9px;font-family:{MANROPE};font-size:14.5px;line-height:1.72;color:#55473b;">
                          {NOTE_CTA_BODY}
                        </p>
                        <div style="padding-top:18px;">
                          {button(NOTE_CTA_LABEL, cta_top, bg="#1d2c1a", fg="#fbf5e5", width=274, height=52, font_size=14, letter_spacing="0.6px", weight="700")}
                        </div>
                        {_note_wa_line(wa_link, "#8b3c27", "#55473b")}
                      </td>
                    </tr>
                  </table>
                </td>
              </tr>

              <!-- LETTER -->
              <tr>
                <td class="px" style="padding:28px 48px 0;">
                  <table role="presentation" border="0" cellpadding="0" cellspacing="0" width="100%">
                    <tr><td style="height:1px;line-height:0;font-size:0;background-color:#d6c9b0;">&nbsp;</td></tr>
                  </table>
                  <p class="greeting" style="margin:0;padding-top:26px;font-family:{GEORGIA};font-size:30px;line-height:1.25;font-style:italic;color:#32281f;">
                    Hi {NOTE_GREETING},
                  </p>
                  <div class="letter-p">
{letter_html}
                  </div>
                </td>
              </tr>

              <!-- PULL QUOTE -->
              <tr>
                <td class="px" style="padding:30px 48px 0;">
                  <table role="presentation" border="0" cellpadding="0" cellspacing="0" width="100%" bgcolor="#edf0e3" style="background-color:#edf0e3;border-radius:3px;">
                    <tr>
                      <td style="padding:28px 30px 29px;">
                        <p style="margin:0;font-family:{GEORGIA};font-size:14px;line-height:1.4;color:#5c7350;">&#10022;</p>
                        <p class="quote-big" style="margin:0;padding-top:10px;font-family:{GEORGIA};font-size:32px;line-height:1.32;font-style:italic;color:#2e3c26;">
                          {NOTE_QUOTE_TEXT}
                        </p>
                      </td>
                    </tr>
                  </table>
                </td>
              </tr>

              <!-- LETTER CONTINUED + SIGNATURE -->
              <tr>
                <td class="px" style="padding:26px 48px 0;">
                  <p class="letter-p" style="margin:0;font-family:{FRAUNCES};font-size:18.5px;line-height:1.78;color:#32281f;">
                    {NOTE_PARAGRAPHS_2[0]}
                  </p>
                  <p class="letter-p" style="margin:0;padding-top:18px;font-family:{FRAUNCES};font-size:18.5px;line-height:1.78;color:#32281f;">
                    {NOTE_PARAGRAPHS_2[1]}
                  </p>
                  <p style="margin:0;padding-top:24px;font-family:{GEORGIA};font-size:17px;line-height:1.5;color:#55473b;">Warmly,</p>
                  <table role="presentation" border="0" cellpadding="0" cellspacing="0" width="100%">
                    <tr>
                      <td valign="bottom" class="signature" style="font-family:Caveat, 'Bradley Hand', 'Segoe Script', cursive;font-size:42px;line-height:1;color:#2f3c28;padding-top:2px;">
                        Mansi
                      </td>
                    </tr>
                  </table>
                  <table role="presentation" border="0" cellpadding="0" cellspacing="0" width="100%">
                    <tr>
                      <td width="50" valign="middle" style="width:50px;padding-top:10px;">
                        <img src="https://nutrialiment.in/assets/mansi-avatar.jpg" width="44" height="44" alt="Mansi Chadha" style="display:block;border-radius:50%;border:1px solid #cdbfa5;">
                      </td>
                      <td valign="middle" style="padding-top:10px;padding-left:12px;font-family:{MANROPE};font-size:12px;line-height:1.6;color:#7b6c5c;">
                        Mansi Chadha<br>Clinical &amp; Sports Nutritionist · NutriAliment by Mansi
                      </td>
                    </tr>
                  </table>
                </td>
              </tr>

              <!-- P.S. -->
              <tr>
                <td class="px" style="padding:30px 48px 0;">
                  <table role="presentation" border="0" cellpadding="0" cellspacing="0" width="100%" bgcolor="#f3e7d4" style="background-color:#f3e7d4;border-left:3px solid #a34d2e;">
                    <tr>
                      <td style="padding:20px 22px 21px;">
                        <p style="margin:0;font-family:{MANROPE};font-size:10px;line-height:1.5;font-weight:800;letter-spacing:2.2px;text-transform:uppercase;color:#a34d2e;">{NOTE_PS_LABEL}</p>
                        <p style="margin:0;padding-top:6px;font-family:{MANROPE};font-size:14px;line-height:1.72;color:#55473b;">
                          {NOTE_PS_TEXT}
                        </p>
                      </td>
                    </tr>
                  </table>
                </td>
              </tr>

              <!-- SIGN-OFF LINE + SMALL REPEAT CTA -->
              <tr>
                <td class="px" style="padding:32px 48px 0;">
                  <table role="presentation" border="0" cellpadding="0" cellspacing="0" width="100%">
                    <tr>
                      <td style="padding-top:22px;border-top:1px solid #d6c9b0;text-align:center;font-family:{GEORGIA};font-size:18px;line-height:1.5;font-style:italic;color:#5a6654;">
                        {NOTE_SIGNOFF}
                      </td>
                    </tr>
                  </table>
                  <div style="padding-top:20px;text-align:center;">
                    {button(NOTE_CTA_LABEL, cta_bottom, bg="#1d2c1a", fg="#fbf5e5", width=274, height=50, font_size=14, letter_spacing="0.6px", weight="700", align="center")}
                    {_note_wa_line(wa_link, "#8b3c27", "#55473b")}
                  </div>
                </td>
              </tr>

{footer(bg="#fbf5e5", text="#32281f", muted="#7b6c5c", divider="#d6c9b0", accent="#8b3c27", logo_mark=note_monogram_link(site_url("/", "footer-logo"), 34, center=True))}
            </table>
          </td>
        </tr>
      </table>"""

    return document(
        title=NOTE_TITLE,
        concept="04a — A Note from Mansi · Style A · Warm Letter (CTA first)",
        body_bg="#e4dac7",
        preheader_text=NOTE_PREHEADER,
        preheader_color="#e4dac7",
        style=style,
        content=content,
    )


def build_note_style_b() -> str:
    """Style B — The Editorial: terracotta rules, oversized type, full-width CTA band."""
    cta_top = site_url("/", "note-style-b-top-cta")
    cta_bottom = site_url("/", "note-style-b-bottom-cta")
    wa_link = wa_url(NOTE_WA_MESSAGE)

    letter_html = "".join(
        f"""
                  <p class="letter-p" style="margin:0;padding-top:18px;font-family:{FRAUNCES};font-size:18px;line-height:1.78;color:#1f2b19;">{p}</p>"""
        for p in NOTE_PARAGRAPHS_1
    )

    style = (
        RESPONSIVE_COMMON
        + """
    @media screen and (max-width:620px) {
      .h1 { font-size:46px !important; line-height:0.98 !important; letter-spacing:-1.5px !important; }
      .h1 .lets { font-size:12px !important; letter-spacing:2px !important; }
      .letter-p { font-size:17px !important; line-height:1.75 !important; }
      .signature { font-size:52px !important; }
      .quote-big { font-size:26px !important; line-height:1.28 !important; }
      .greeting { font-size:28px !important; }
      .cta-heading { font-size:28px !important; line-height:1.15 !important; }
      .cta-copy { font-size:14px !important; line-height:1.65 !important; }
    }
"""
    )

    content = f"""\
      <table role="presentation" border="0" cellpadding="0" cellspacing="0" width="100%" bgcolor="#e8e2d1" style="background-color:#e8e2d1;">
        <tr>
          <td align="center" style="padding:24px 12px 30px;">
            <table role="presentation" class="email-container" border="0" cellpadding="0" cellspacing="0" width="600" bgcolor="#f8f2e4" style="width:600px;max-width:600px;background-color:#f8f2e4;border:1px solid #d8c9ae;">

              <!-- TOP RULE -->
              <tr><td bgcolor="#9f3f27" height="6" style="height:6px;background-color:#9f3f27;font-size:0;line-height:0;">&nbsp;</td></tr>

              <!-- MASTHEAD -->
              <tr>
                <td class="px" style="padding:22px 48px 0;">
                  <table role="presentation" border="0" cellpadding="0" cellspacing="0" width="100%">
                    <tr>
                      <td width="34" valign="middle" style="width:34px;">
                        <img src="https://nutrialiment.in/assets/apple-touch-icon.png" width="30" height="30" alt="NutriAliment leaf mark" style="display:block;border-radius:50%;">
                      </td>
                      <td valign="middle" style="padding-left:10px;font-family:{MANROPE};font-size:12px;line-height:1.3;font-weight:800;letter-spacing:2.4px;text-transform:uppercase;color:#1f2b19;">
                        NutriAliment
                        <span style="display:block;padding-top:4px;font-family:{MANROPE};font-size:8px;letter-spacing:2.2px;font-weight:700;color:#756a56;">BY MANSI</span>
                      </td>
                      <td class="hide-sm" align="right" valign="middle" style="font-family:{MANROPE};font-size:9px;font-weight:700;letter-spacing:2px;color:#756a56;text-transform:uppercase;">
                        From the desk of Mansi&nbsp;·&nbsp;2027
                      </td>
                    </tr>
                  </table>
                </td>
              </tr>

              <!-- HERO -->
              <tr>
                <td class="px" style="padding:34px 48px 0;">
                  <p style="margin:0;font-family:{MANROPE};font-size:10px;line-height:1.5;font-weight:800;letter-spacing:3px;text-transform:uppercase;color:#9f3f27;">A note from Mansi</p>
                  <h1 class="h1" style="margin:0;padding-top:15px;font-family:{FRAUNCES};font-size:63px;line-height:0.97;font-weight:400;letter-spacing:-2px;color:#1f2b19;mso-line-height-rule:exactly;">
                    <span class="lets" style="display:block;font-family:{MANROPE};font-size:15px;line-height:1.5;font-weight:800;letter-spacing:2.4px;text-transform:uppercase;color:#9f3f27;padding-bottom:13px;">Let&rsquo;s skip</span>
                    &ldquo;new year,<br><em>new you&rdquo;</em><br>this year.
                  </h1>
                  <p class="body-lg" style="margin:0;padding-top:20px;font-family:{MANROPE};font-size:16px;line-height:1.7;color:#4a4033;">
                    You had a lovely holiday. You don&rsquo;t need a whole new personality to show for it.
                  </p>
                </td>
              </tr>

              <!-- EARLY CTA — full-width terracotta band -->
              <tr>
                <td class="px" bgcolor="#9f3f27" style="padding:28px 48px 30px;background-color:#9f3f27;">
                  <h2 class="cta-heading" style="margin:0;font-family:{FRAUNCES};font-size:31px;line-height:1.18;font-weight:400;letter-spacing:-0.3px;color:#fbf3e8;">
                    When you&rsquo;re ready, <span style="font-style:italic;color:#f7ddcd;">I&rsquo;m here.</span>
                  </h2>
                  <p class="cta-copy" style="margin:0;padding-top:9px;font-family:{MANROPE};font-size:14.5px;line-height:1.72;color:#fbf3e8;">
                    {NOTE_CTA_BODY}
                  </p>
                  <div style="padding-top:18px;">
                    {button(NOTE_CTA_LABEL, cta_top, bg="#f8f2e4", fg="#1f2b19", width=274, height=52, font_size=14, letter_spacing="0.6px", weight="700")}
                  </div>
                  <p style="margin:0;padding-top:15px;font-family:{MANROPE};font-size:13px;line-height:1.6;color:#fbf3e8;">Or <a href="{esc(wa_link)}" target="_blank" style="color:#f7ddcd;font-weight:700;text-decoration:underline;">{NOTE_CTA_WA}</a> for a free consultation.</p>
                </td>
              </tr>

              <!-- LETTER -->
              <tr>
                <td class="px" style="padding:32px 48px 0;">
                  <p class="greeting" style="margin:0;font-family:{GEORGIA};font-size:31px;line-height:1.25;font-style:italic;color:#1f2b19;">
                    Hi {NOTE_GREETING},
                  </p>
                  <div class="letter-p">
{letter_html}
                  </div>
                </td>
              </tr>

              <!-- PULL QUOTE — ruled editorial break -->
              <tr>
                <td class="px" style="padding:32px 48px 0;">
                  <table role="presentation" border="0" cellpadding="0" cellspacing="0" width="100%" style="border-top:1px solid #d8c9ae;border-bottom:1px solid #d8c9ae;">
                    <tr>
                      <td style="padding:25px 4px 26px;text-align:center;">
                        <p style="margin:0;font-family:{GEORGIA};font-size:20px;line-height:1.2;color:#9f3f27;">&#10022;</p>
                        <p class="quote-big" style="margin:0;padding-top:11px;font-family:{GEORGIA};font-size:33px;line-height:1.32;font-style:italic;color:#1f2b19;">
                          {NOTE_QUOTE_TEXT}
                        </p>
                      </td>
                    </tr>
                  </table>
                </td>
              </tr>

              <!-- LETTER CONTINUED + SIGNATURE -->
              <tr>
                <td class="px" style="padding:28px 48px 0;">
                  <p class="letter-p" style="margin:0;font-family:{FRAUNCES};font-size:18px;line-height:1.78;color:#1f2b19;">
                    {NOTE_PARAGRAPHS_2[0]}
                  </p>
                  <p class="letter-p" style="margin:0;padding-top:18px;font-family:{FRAUNCES};font-size:18px;line-height:1.78;color:#1f2b19;">
                    {NOTE_PARAGRAPHS_2[1]}
                  </p>
                  <p style="margin:0;padding-top:26px;font-family:{MANROPE};font-size:11px;line-height:1.5;font-weight:800;letter-spacing:1.6px;text-transform:uppercase;color:#756a56;">Warmly,</p>
                  <table role="presentation" border="0" cellpadding="0" cellspacing="0" width="100%">
                    <tr>
                      <td valign="bottom" class="signature" style="font-family:Caveat, 'Bradley Hand', 'Segoe Script', cursive;font-size:46px;line-height:1;color:#9f3f27;padding-top:2px;">
                        Mansi
                      </td>
                    </tr>
                  </table>
                  <table role="presentation" border="0" cellpadding="0" cellspacing="0" width="100%">
                    <tr>
                      <td width="50" valign="middle" style="width:50px;padding-top:10px;">
                        <img src="https://nutrialiment.in/assets/mansi-avatar.jpg" width="44" height="44" alt="Mansi Chadha" style="display:block;border-radius:50%;border:1px solid #cdbfa5;">
                      </td>
                      <td valign="middle" style="padding-top:10px;padding-left:12px;font-family:{MANROPE};font-size:12px;line-height:1.6;color:#756a56;">
                        Mansi Chadha<br>Clinical &amp; Sports Nutritionist · NutriAliment by Mansi
                      </td>
                    </tr>
                  </table>
                </td>
              </tr>

              <!-- P.S. -->
              <tr>
                <td class="px" style="padding:30px 48px 0;">
                  <table role="presentation" border="0" cellpadding="0" cellspacing="0" width="100%" bgcolor="#dbe3ce" style="background-color:#dbe3ce;">
                    <tr>
                      <td style="padding:20px 22px 21px;">
                        <p style="margin:0;font-family:{MANROPE};font-size:10px;line-height:1.5;font-weight:800;letter-spacing:2.2px;text-transform:uppercase;color:#9f3f27;">{NOTE_PS_LABEL}</p>
                        <p style="margin:0;padding-top:6px;font-family:{MANROPE};font-size:14px;line-height:1.72;color:#3a4533;">
                          {NOTE_PS_TEXT}
                        </p>
                      </td>
                    </tr>
                  </table>
                </td>
              </tr>

              <!-- SIGN-OFF LINE + SMALL REPEAT CTA -->
              <tr>
                <td class="px" style="padding:32px 48px 0;">
                  <table role="presentation" border="0" cellpadding="0" cellspacing="0" width="100%">
                    <tr>
                      <td style="padding-top:22px;border-top:1px solid #d8c9ae;text-align:center;font-family:{GEORGIA};font-size:18px;line-height:1.5;font-style:italic;color:#5a6654;">
                        {NOTE_SIGNOFF}
                      </td>
                    </tr>
                  </table>
                  <div style="padding-top:20px;text-align:center;">
                    {button(NOTE_CTA_LABEL, cta_bottom, bg="#1f2b19", fg="#f8f2e4", width=274, height=50, font_size=14, letter_spacing="0.6px", weight="700", align="center")}
                    {_note_wa_line(wa_link, "#8b3c27", "#4a4033")}
                  </div>
                </td>
              </tr>

{footer(bg="#f8f2e4", text="#1f2b19", muted="#756552", divider="#d8c9ae", accent="#8b3c27")}
            </table>
          </td>
        </tr>
      </table>"""

    return document(
        title=NOTE_TITLE,
        concept="04b — A Note from Mansi · Style B · The Editorial (CTA first)",
        body_bg="#e8e2d1",
        preheader_text=NOTE_PREHEADER,
        preheader_color="#e8e2d1",
        style=style,
        content=content,
    )


def build_note_style_c() -> str:
    """Style C — After Hours: deep forest, warm gold, a centred candlelit invitation."""
    cta_top = site_url("/", "note-style-c-top-cta")
    cta_bottom = site_url("/", "note-style-c-bottom-cta")
    wa_link = wa_url(NOTE_WA_MESSAGE)

    letter_html = "".join(
        f"""
                      <p class="letter-p" style="margin:0;padding-top:18px;font-family:{FRAUNCES};font-size:18.5px;line-height:1.78;color:#e9e3d2;">{p}</p>"""
        for p in NOTE_PARAGRAPHS_1
    )

    style = (
        RESPONSIVE_COMMON
        + """
    @media screen and (max-width:620px) {
      .h1 { font-size:43px !important; line-height:1.04 !important; letter-spacing:-1px !important; }
      .letter-p { font-size:17px !important; line-height:1.75 !important; }
      .signature { font-size:51px !important; }
      .quote-big { font-size:26px !important; line-height:1.3 !important; }
      .greeting { font-size:28px !important; }
      .cta-heading { font-size:28px !important; line-height:1.15 !important; }
      .cta-copy { font-size:14px !important; line-height:1.65 !important; }
    }
"""
    )

    content = f"""\
      <table role="presentation" border="0" cellpadding="0" cellspacing="0" width="100%" bgcolor="#0b130d" style="background-color:#0b130d;">
        <tr>
          <td align="center" style="padding:24px 12px 30px;">
            <table role="presentation" class="email-container" border="0" cellpadding="0" cellspacing="0" width="600" bgcolor="#132019" style="width:600px;max-width:600px;background-color:#132019;border:1px solid #344633;">

              <!-- GOLD RULE -->
              <tr><td bgcolor="#d4b878" height="4" style="height:4px;background-color:#d4b878;font-size:0;line-height:0;">&nbsp;</td></tr>

              <!-- MASTHEAD -->
              <tr>
                <td class="px" style="padding:23px 48px 0;">
                  <table role="presentation" border="0" cellpadding="0" cellspacing="0" width="100%">
                    <tr>
                      <td width="34" valign="middle" style="width:34px;">
                        <img src="https://nutrialiment.in/assets/apple-touch-icon.png" width="32" height="32" alt="NutriAliment leaf mark" style="display:block;border-radius:50%;border:1px solid #5d6b51;">
                      </td>
                      <td valign="middle" style="padding-left:11px;font-family:{FRAUNCES};font-size:22px;line-height:1;color:#f4efdf;">
                        NutriAliment
                        <span style="display:block;margin-top:5px;font-family:{MANROPE};font-size:8px;letter-spacing:2.4px;font-weight:700;color:#9aa58f;">BY MANSI</span>
                      </td>
                      <td class="hide-sm" align="right" valign="middle" style="font-family:{MANROPE};font-size:9px;font-weight:700;letter-spacing:2.1px;color:#d4b878;text-transform:uppercase;">
                        From the desk of Mansi&nbsp;·&nbsp;2027
                      </td>
                    </tr>
                  </table>
                </td>
              </tr>
              <tr>
                <td class="px" style="padding:18px 48px 0;">
                  <table role="presentation" border="0" cellpadding="0" cellspacing="0" width="100%">
                    <tr><td style="height:1px;line-height:0;font-size:0;background-color:#344633;">&nbsp;</td></tr>
                  </table>
                </td>
              </tr>

              <!-- HERO -->
              <tr>
                <td class="px" align="center" style="padding:36px 48px 0;">
                  <p style="margin:0;font-family:{GEORGIA};font-size:17px;line-height:1.4;color:#d4b878;">&#10022;</p>
                  <p style="margin:0;padding-top:13px;font-family:{MANROPE};font-size:10px;line-height:1.5;font-weight:700;letter-spacing:3px;text-transform:uppercase;color:#b6c2a7;">A note from Mansi</p>
                  <h1 class="h1" style="margin:0;padding-top:17px;font-family:{FRAUNCES};font-size:57px;line-height:1.05;font-weight:400;letter-spacing:-1.6px;color:#f4efdf;mso-line-height-rule:exactly;">
                    Let&rsquo;s skip<br><em style="color:#d4b878;">&ldquo;new year,<br>new you&rdquo;</em><br>this year.
                  </h1>
                  <p class="body-lg" style="margin:0;padding-top:21px;font-family:{MANROPE};font-size:16px;line-height:1.7;color:#c6c8b4;">
                    You had a lovely holiday. You don&rsquo;t need a whole new personality to show for it.
                  </p>
                </td>
              </tr>

              <!-- EARLY CTA — gold-framed invitation -->
              <tr>
                <td class="px" style="padding:26px 48px 0;">
                  <table role="presentation" border="0" cellpadding="0" cellspacing="0" width="100%" bgcolor="#1c2c20" style="width:100%;background-color:#1c2c20;border:1px solid #5c6a4d;border-radius:4px;">
                    <tr>
                      <td align="center" style="padding:25px 25px 25px;">
                        <h2 class="cta-heading" style="margin:0;font-family:{FRAUNCES};font-size:30px;line-height:1.18;font-weight:400;letter-spacing:-0.3px;color:#f4efdf;">
                          When you&rsquo;re ready, <span style="font-style:italic;color:#d4b878;">I&rsquo;m here.</span>
                        </h2>
                        <p class="cta-copy" style="margin:0;padding-top:9px;font-family:{MANROPE};font-size:14.5px;line-height:1.72;color:#d6d6c3;">
                          {NOTE_CTA_BODY}
                        </p>
                        <div style="padding-top:18px;">
                          {button(NOTE_CTA_LABEL, cta_top, bg="#d4b878", fg="#132019", width=274, height=52, font_size=14, letter_spacing="0.6px", weight="700", align="center")}
                        </div>
                        <p style="margin:0;padding-top:15px;font-family:{MANROPE};font-size:13px;line-height:1.6;color:#d6d6c3;">Or <a href="{esc(wa_link)}" target="_blank" style="color:#d4b878;font-weight:700;text-decoration:underline;">{NOTE_CTA_WA}</a> for a free consultation.</p>
                      </td>
                    </tr>
                  </table>
                </td>
              </tr>

              <!-- LETTER -->
              <tr>
                <td class="px" style="padding:34px 48px 0;">
                  <table role="presentation" border="0" cellpadding="0" cellspacing="0" width="100%">
                    <tr>
                      <td style="padding-left:18px;border-left:2px solid #5c6a4d;">
                        <p class="greeting" style="margin:0;font-family:{GEORGIA};font-size:30px;line-height:1.25;font-style:italic;color:#d4b878;">
                          Hi {NOTE_GREETING},
                        </p>
                        <div class="letter-p">
{letter_html}
                        </div>
                      </td>
                    </tr>
                  </table>
                </td>
              </tr>

              <!-- PULL QUOTE -->
              <tr>
                <td class="px" style="padding:32px 48px 0;">
                  <table role="presentation" border="0" cellpadding="0" cellspacing="0" width="100%" bgcolor="#203024" style="background-color:#203024;border-left:3px solid #d4b878;">
                    <tr>
                      <td style="padding:28px 28px 29px;">
                        <p class="quote-big" style="margin:0;font-family:{GEORGIA};font-size:32px;line-height:1.32;font-style:italic;color:#f4efdf;">
                          {NOTE_QUOTE_TEXT}
                        </p>
                      </td>
                    </tr>
                  </table>
                </td>
              </tr>

              <!-- LETTER CONTINUED + SIGNATURE -->
              <tr>
                <td class="px" style="padding:28px 48px 0;">
                  <p class="letter-p" style="margin:0;font-family:{FRAUNCES};font-size:18.5px;line-height:1.78;color:#e9e3d2;">
                    {NOTE_PARAGRAPHS_2[0]}
                  </p>
                  <p class="letter-p" style="margin:0;padding-top:18px;font-family:{FRAUNCES};font-size:18.5px;line-height:1.78;color:#e9e3d2;">
                    {NOTE_PARAGRAPHS_2[1]}
                  </p>
                  <p style="margin:0;padding-top:25px;font-family:{MANROPE};font-size:11px;line-height:1.5;font-weight:700;letter-spacing:1.6px;text-transform:uppercase;color:#9aa58f;">Warmly,</p>
                  <table role="presentation" border="0" cellpadding="0" cellspacing="0" width="100%">
                    <tr>
                      <td valign="bottom" class="signature" style="font-family:Caveat, 'Bradley Hand', 'Segoe Script', cursive;font-size:47px;line-height:1;color:#d4b878;padding-top:2px;">
                        Mansi
                      </td>
                    </tr>
                  </table>
                  <table role="presentation" border="0" cellpadding="0" cellspacing="0" width="100%">
                    <tr>
                      <td width="50" valign="middle" style="width:50px;padding-top:10px;">
                        <img src="https://nutrialiment.in/assets/mansi-avatar.jpg" width="44" height="44" alt="Mansi Chadha" style="display:block;border-radius:50%;border:1px solid #5c6a4d;">
                      </td>
                      <td valign="middle" style="padding-top:10px;padding-left:12px;font-family:{MANROPE};font-size:12px;line-height:1.6;color:#9aa58f;">
                        Mansi Chadha<br>Clinical &amp; Sports Nutritionist · NutriAliment by Mansi
                      </td>
                    </tr>
                  </table>
                </td>
              </tr>

              <!-- P.S. -->
              <tr>
                <td class="px" style="padding:30px 48px 0;">
                  <table role="presentation" border="0" cellpadding="0" cellspacing="0" width="100%" bgcolor="#1d2d21" style="background-color:#1d2d21;border-left:3px solid #d4b878;">
                    <tr>
                      <td style="padding:20px 22px 21px;">
                        <p style="margin:0;font-family:{MANROPE};font-size:10px;line-height:1.5;font-weight:800;letter-spacing:2.2px;text-transform:uppercase;color:#d4b878;">{NOTE_PS_LABEL}</p>
                        <p style="margin:0;padding-top:6px;font-family:{MANROPE};font-size:14px;line-height:1.72;color:#d6d6c3;">
                          {NOTE_PS_TEXT}
                        </p>
                      </td>
                    </tr>
                  </table>
                </td>
              </tr>

              <!-- SIGN-OFF LINE + SMALL REPEAT CTA -->
              <tr>
                <td class="px" style="padding:32px 48px 0;">
                  <table role="presentation" border="0" cellpadding="0" cellspacing="0" width="100%">
                    <tr>
                      <td style="padding-top:22px;border-top:1px solid #344633;text-align:center;font-family:{GEORGIA};font-size:18px;line-height:1.5;font-style:italic;color:#b6c2a7;">
                        {NOTE_SIGNOFF}
                      </td>
                    </tr>
                  </table>
                  <div style="padding-top:20px;text-align:center;">
                    {button(NOTE_CTA_LABEL, cta_bottom, bg="#d4b878", fg="#132019", width=274, height=50, font_size=14, letter_spacing="0.6px", weight="700", align="center")}
                    {_note_wa_line(wa_link, "#d4b878", "#c6c8b4")}
                  </div>
                </td>
              </tr>

{footer(bg="#0b130d", text="#f4efdf", muted="#9aa58f", divider="#293a2b", accent="#d4b878", icon_filter="border:1px solid #4a5a41;")}
            </table>
          </td>
        </tr>
      </table>"""

    return document(
        title=NOTE_TITLE,
        concept="04c — A Note from Mansi · Style C · After Hours (CTA first)",
        body_bg="#0b130d",
        preheader_text=NOTE_PREHEADER,
        preheader_color="#0b130d",
        style=style,
        content=content,
    )


# ===========================================================================
# ROUND 3 — THREE PERSONAL, PRIMARY-TAB A/B/C TEST VARIANTS
# Minimal plain-style HTML built to look like a real 1-to-1 email from Mansi
# (no tables, no images, no CSS blocks, no buttons, no UTMs, no hidden
# preheaders, 0–1 natural text links + minimal Brevo unsubscribe footer).
# Existing Round 1 and Round 2 files remain untouched.
# ===========================================================================

AB_VARIANT_DIR = ROOT / "ab-variants"


def _personal_email_doc(*, title: str, paragraphs_html: str) -> str:
    """Minimal Gmail-like HTML wrapper with zero layout tables, images, or <style>."""
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>{esc(title)}</title>
</head>
<body style="font-family:Arial,Helvetica,sans-serif;font-size:14px;line-height:1.55;color:#222222;">
{paragraphs_html}
<p style="font-size:12px;color:#777777;margin-top:28px;">--<br>NutriAliment by Mansi &middot; {ADDRESS}<br>Not relevant right now? <a href="{{{{ unsubscribe }}}}" style="color:#777777;">Unsubscribe</a></p>
</body>
</html>
"""


def build_ab_variant_a() -> str:
    """Variant A (Active) — Personal 1-to-1 note: crisp single CTA button + quiet site link."""
    wa_link = wa_url("Hi Mansi, I would like to know more about the program.")
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Quick question</title>
</head>
<body style="margin:0;padding:0;color:#222222;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,Helvetica,Arial,sans-serif;font-size:15px;line-height:1.65;">
  <div style="max-width:560px;padding:18px 16px 24px;">
    <p style="margin:0 0 16px 0;">Hi {NOTE_GREETING},</p>

    <p style="margin:0 0 14px 0;">Quick question &mdash; if you could quietly fix just <em>one</em> thing about how you feel day to day right now, which one would you pick?</p>

    <p style="margin:0 0 16px 0;padding-left:14px;border-left:2px solid #c9c2b2;color:#3d3a34;font-size:14.5px;line-height:1.6;">
      energy &nbsp;&middot;&nbsp; cravings &nbsp;&middot;&nbsp; bloating &nbsp;&middot;&nbsp; weight &nbsp;&middot;&nbsp; consistency
    </p>

    <p style="margin:0 0 16px 0;">Most people who write to me aren&rsquo;t lacking willpower at all. Usually one small thing in their routine is quietly throwing everything off &mdash; and it&rsquo;s rarely the paratha or the diet chart.</p>

    <p style="margin:0 0 18px 0;">Want to know what&rsquo;s actually holding you back &mdash; and how my personalised program fits around your real food and routine? Start with a quick, free 15-minute chat:</p>

    <p style="margin:0 0 8px 0;">
      <a href="{esc(wa_link)}" style="display:inline-block;padding:12px 24px;background-color:#263c24;color:#ffffff;font-size:14.5px;font-weight:600;line-height:1.25;letter-spacing:0.1px;text-decoration:none;border-radius:6px;">Chat with me on WhatsApp &rarr;</a>
    </p>
    <p style="margin:0 0 18px 0;font-size:12.5px;line-height:1.5;color:#6a655c;">I read and reply myself &middot; Free, zero pressure</p>

    <p style="margin:0 0 24px 0;font-size:14.5px;color:#3a3731;">Want to see how the program works first? <a href="{SITE}/" style="color:#263c24;text-decoration:underline;font-weight:500;">Explore nutrialiment.in &rarr;</a><br><span style="font-size:13px;color:#6a655c;">(Or just reply to this email with your one word.)</span></p>

    <p style="margin:0;">Warmly,<br><strong style="color:#1e261c;font-weight:600;">Mansi</strong><br><span style="color:#5f5b52;font-size:13.5px;">Clinical &amp; Sports Nutritionist &middot; NutriAliment by Mansi</span></p>

    <p style="margin:28px 0 0 0;padding-top:12px;border-top:1px solid #e6e2da;font-size:12px;line-height:1.55;color:#767268;">
      NutriAliment by Mansi &middot; {ADDRESS}<br>
      Not relevant right now? <a href="{{{{ unsubscribe }}}}" style="color:#767268;text-decoration:underline;">Unsubscribe</a>
    </p>
  </div>
</body>
</html>
"""


def build_ab_variant_b() -> str:
    """Variant B — Personal note with 1 natural WhatsApp link (0 images, no UTMs)."""
    wa_link = wa_url("Hi Mansi, I'd love to have that quick 15-minute chat.")
    body = f"""<p>Hi {NOTE_GREETING},</p>
<p>Almost every week someone tells me the same thing: &ldquo;I already eat pretty healthy. Why do I still feel tired, bloated, or stuck?&rdquo;</p>
<p>Nine times out of ten, the real reason jumps out in our first 15 minutes talking &mdash; usually something simple around meal timing, under-eating, stress, or reports that looked &ldquo;normal&rdquo; on paper.</p>
<p>Would you be open to a quick, free 15-minute chat sometime this week? No diet chart or sales pitch &mdash; just an honest look at what&rsquo;s going on.</p>
<p>You can <a href="{esc(wa_link)}" style="color:#1a5fb4;">message me on WhatsApp here</a>, or just reply to this email.</p>
<p>Warmly,<br>Mansi Chadha<br>Clinical &amp; Sports Nutritionist &middot; New Delhi</p>"""
    return _personal_email_doc(title="Thought of you this week", paragraphs_html=body)


def build_ab_variant_c() -> str:
    """Variant C — Conversational Hinglish-warm note with 1 clean site link (0 images, no UTMs)."""
    body = f"""<p>Hi {NOTE_GREETING},</p>
<p>Honestly, it&rsquo;s rarely the Sunday paratha or the evening chai. And &ldquo;Monday se pakka&rdquo; never really sticks for long.</p>
<p>Before you try another strict plan, I&rsquo;d love to just hear what your actual week looks like &mdash; your mornings, energy dips, late nights, and what&rsquo;s been frustrating you most. Sometimes one honest look explains months of feeling stuck.</p>
<p>If you&rsquo;re curious how I work, everything is at <a href="{SITE}/" style="color:#1a5fb4;">nutrialiment.in</a> &mdash; or simply hit reply with &ldquo;let&rsquo;s talk&rdquo; and I&rsquo;ll reach out.</p>
<p>Talk soon,<br>Mansi</p>"""
    return _personal_email_doc(title="Honest thought", paragraphs_html=body)


MOCKS = {
    "mock-01-un-resolution.html": build_mock_01,
    "mock-02-comeback.html": build_mock_02,
    "mock-03-reset-menu.html": build_mock_03,
    "mock-04-note-from-mansi.html": build_mock_04,
    "mock-05-12-days-of-you.html": build_mock_05,
}

NOTE_STYLES = {
    "style-a-warm-letter.html": build_note_style_a,
    "style-b-editorial.html": build_note_style_b,
    "style-c-after-hours.html": build_note_style_c,
}

AB_VARIANTS = {
    "variant-a-personal-reply.html": build_ab_variant_a,
    "variant-b-personal-whatsapp.html": build_ab_variant_b,
    "variant-c-personal-note.html": build_ab_variant_c,
}


def main() -> None:
    for filename, builder in MOCKS.items():
        output = ROOT / filename
        output.write_text(builder(), encoding="utf-8")
        print(f"wrote {output.name} ({output.stat().st_size:,} bytes)")
    NOTE_VARIANT_DIR.mkdir(exist_ok=True)
    for filename, builder in NOTE_STYLES.items():
        output = NOTE_VARIANT_DIR / filename
        output.write_text(builder(), encoding="utf-8")
        print(f"wrote note-variants/{output.name} ({output.stat().st_size:,} bytes)")
    AB_VARIANT_DIR.mkdir(exist_ok=True)
    for filename, builder in AB_VARIANTS.items():
        output = AB_VARIANT_DIR / filename
        output.write_text(builder(), encoding="utf-8")
        print(f"wrote ab-variants/{output.name} ({output.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
