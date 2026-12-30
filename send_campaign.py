#!/usr/bin/env python3
"""Create / send the New Year 2027 campaign through Brevo Marketing with A/B/C testing.

By default this script uses the approved Variant A personal template defined in
ab_variants.py (variant-a-personal-reply.html). You can also pick another
variant with --variant b|c, opt into rotation with --ab-mode random|hash, or
pass a custom file with --template.

This script talks to Brevo's *Marketing Campaigns* API (/v3/emailCampaigns).
It never uses /v3/smtp/email, which is for one-to-one transactional sends.

Safety model — nothing external happens by default:
    python3 send_campaign.py --list-variants
        Read-only: inspect all 3 A/B test variants, subjects, and file sizes.

    python3 send_campaign.py --dry-run
        Validate and print the exact request summary. No API call that changes
        anything is made.

    python3 send_campaign.py --create-draft --list-id 2 --variant b
        Create a Brevo Marketing campaign draft (does NOT send it). Review it
        in Brevo, check the recipient list, then send from Brevo or with the
        guarded --send-now command below.

    python3 send_campaign.py --send-now 123 --confirm-send
        Ask Brevo to send an already-reviewed campaign immediately. This is a
        real external side effect and needs your explicit approval.

    python3 send_campaign.py --list-lists
        Read-only: show Brevo lists and subscriber counts so you can choose a
        list ID.

Environment (.env):
    BREVO_API_KEY, BREVO_SENDER_EMAIL, BREVO_SENDER_NAME
    BREVO_LIST_ID (optional default for --list-id)
"""

from __future__ import annotations

import argparse
import html
import json
import os
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

from ab_variants import format_variants_table, pick_variant
from send_test import (
    BASE_DIR,
    DEFAULT_SUBJECT,
    DEFAULT_TEMPLATE,
    is_placeholder,
    is_valid_email,
    load_env_file,
    make_ssl_context,
)

API_ROOT = "https://api.brevo.com/v3"
CAMPAIGN_NAME_PREFIX = "New Year 2027 · A/B Test"
CAMPAIGN_TAG = "new-year-2027-note-style-a"
PREHEADER_FALLBACK = (
    "A post-holiday note from Mansi: no guilt, no crash diets — just a kinder way back."
)


def get_preheader(template_html: str) -> str:
    """Read the hidden preheader out of the chosen HTML template."""
    match = re.search(
        r'<div[^>]*style="[^"]*display\s*:\s*none[^"]*"[^>]*>(.*?)&nbsp;',
        template_html,
        re.I | re.S,
    )
    if not match:
        return PREHEADER_FALLBACK
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", match.group(1))).split())


def resolve_template(value: str | None) -> Path:
    if not value:
        return DEFAULT_TEMPLATE
    path = Path(value).expanduser()
    if not path.is_absolute():
        path = (Path.cwd() / path).resolve()
        if not path.is_file():
            path = (BASE_DIR / value).resolve()
    return path


def api_request(
    method: str,
    path: str,
    api_key: str,
    payload: dict | None = None,
) -> tuple[int, object]:
    """Call the Brevo API without ever printing or logging the API key."""
    data = None if payload is None else json.dumps(payload).encode("utf-8")
    headers = {"accept": "application/json", "api-key": api_key}
    if data is not None:
        headers["content-type"] = "application/json"
    request = urllib.request.Request(
        f"{API_ROOT}{path}", data=data, headers=headers, method=method
    )
    try:
        with urllib.request.urlopen(
            request, timeout=30, context=make_ssl_context()
        ) as response:
            body = response.read().decode("utf-8", errors="replace")
            try:
                return response.status, json.loads(body) if body else {}
            except json.JSONDecodeError:
                return response.status, body
    except urllib.error.HTTPError as error:
        body = error.read().decode("utf-8", errors="replace")
        try:
            return error.code, json.loads(body)
        except json.JSONDecodeError:
            return error.code, body
    except urllib.error.URLError as error:
        return 0, {"message": f"Could not reach Brevo: {error.reason}"}


def print_api_error(status: int, body: object) -> None:
    if isinstance(body, dict):
        message = body.get("message", body)
        code = body.get("code")
        print(f"Brevo API error (HTTP {status}): {message}" + (f" [{code}]" if code else ""), file=sys.stderr)
    else:
        print(f"Brevo API error (HTTP {status}): {str(body)[:1000]}", file=sys.stderr)


def load_settings() -> tuple[str, str, str, str]:
    load_env_file(BASE_DIR / ".env")
    api_key = os.environ.get("BREVO_API_KEY", "").strip()
    sender_email = os.environ.get("BREVO_SENDER_EMAIL", "").strip()
    sender_name = os.environ.get("BREVO_SENDER_NAME", "").strip() or "Mansi Chadha"
    return api_key, sender_email, sender_name, os.environ.get("BREVO_LIST_ID", "").strip()


def build_campaign_payload(
    *,
    template_html: str,
    sender_name: str,
    sender_email: str,
    list_id: int,
    subject: str,
    campaign_name: str,
    tag: str | None = None,
    preview_text: str | None = None,
) -> dict:
    """Payload for POST /v3/emailCampaigns; creates a draft, never a send.

    The optional `tag` field is omitted by default because this Brevo plan
    rejects it with HTTP 405 ("not allowed to avail tag option").
    """
    payload = {
        "name": campaign_name,
        "subject": subject,
        "sender": {"name": sender_name, "email": sender_email},
        "replyTo": sender_email,
        "htmlContent": template_html,
        "recipients": {"listIds": [list_id]},
    }
    if tag:
        payload["tag"] = tag
    if preview_text:
        payload["previewText"] = preview_text
    return payload


def list_lists(api_key: str) -> int:
    status, body = api_request("GET", "/contacts/lists?limit=50&offset=0", api_key)
    if status != 200 or not isinstance(body, dict):
        print_api_error(status, body)
        return 1
    lists = body.get("lists", [])
    print(f"Brevo lists ({body.get('count', len(lists))}):")
    for item in lists:
        print(
            f"  id={item.get('id')}  subscribers={item.get('totalSubscribers', 0)}  "
            f"name={item.get('name', '')!r}"
        )
    if not lists:
        print("  (no lists yet — create one in Brevo → Contacts → Lists first)")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Create a Brevo Marketing campaign draft (or send a reviewed one) across the 3 A/B test variants.",
    )
    parser.add_argument("--dry-run", action="store_true", help="Validate and print the request summary; do not call Brevo.")
    parser.add_argument("--create-draft", action="store_true", help="Create a draft Marketing campaign in Brevo. Does NOT send.")
    parser.add_argument("--send-now", type=int, metavar="CAMPAIGN_ID", help="Send an already-reviewed campaign immediately (requires --confirm-send).")
    parser.add_argument("--confirm-send", action="store_true", help="Explicit confirmation for --send-now (real external send).")
    parser.add_argument("--list-lists", action="store_true", help="Read-only: list Brevo contact lists and subscriber counts.")
    parser.add_argument("--list-variants", action="store_true", help="Read-only: list the 3 A/B test variants, subjects, and template paths.")
    parser.add_argument("--list-id", type=int, default=None, help="Brevo list ID to target (default: BREVO_LIST_ID in .env).")
    parser.add_argument("--variant", default=None, help="Pin a specific A/B variant (a, b, c or slug like personal-reply, personal-whatsapp, personal-site).")
    parser.add_argument("--ab-mode", choices=("default", "random", "hash"), default="default", help="Variant selection when --variant/--template is omitted (default: always Variant A).")
    parser.add_argument("--ab-key", default=None, help="Key for --ab-mode hash (default: list-<LIST_ID>).")
    parser.add_argument("--template", default=None, help="Override with a specific HTML file instead of using the 3 A/B variants.")
    parser.add_argument("--subject", default=None, help="Subject override (default: the selected variant's subject line).")
    parser.add_argument("--name", default=None, help="Campaign name override.")
    args = parser.parse_args()

    action_count = sum(
        bool(x)
        for x in (
            args.dry_run,
            args.create_draft,
            args.send_now is not None,
            args.list_lists,
            args.list_variants,
        )
    )
    if action_count > 1:
        parser.error("Choose only one of --dry-run, --create-draft, --send-now, --list-lists, or --list-variants.")
    if action_count == 0:
        args.dry_run = True
    if args.confirm_send and args.send_now is None:
        parser.error("--confirm-send only makes sense together with --send-now CAMPAIGN_ID.")
    if args.template and args.variant:
        parser.error("Use either --variant or --template, not both.")

    if args.list_variants:
        print(format_variants_table())
        return 0

    api_key, sender_email, sender_name, env_list_id = load_settings()

    if args.list_lists:
        if not api_key or is_placeholder(api_key):
            print("Config error: set BREVO_API_KEY in .env.", file=sys.stderr)
            return 2
        return list_lists(api_key)

    if args.send_now is not None:
        if not args.confirm_send:
            print(
                "Refusing to send: --send-now needs --confirm-send. This would really email the campaign's list. "
                "Review it in Brevo and only add --confirm-send when you mean it.",
                file=sys.stderr,
            )
            return 2
        if not api_key or is_placeholder(api_key):
            print("Config error: set BREVO_API_KEY in .env.", file=sys.stderr)
            return 2
        status, body = api_request("POST", f"/emailCampaigns/{args.send_now}/sendNow", api_key)
        if status in (200, 204):
            print(f"Brevo accepted the send for campaign {args.send_now} (HTTP {status}). Check Brevo → Campaigns for status.")
            return 0
        print_api_error(status, body)
        return 1

    list_id = args.list_id
    if list_id is None and env_list_id.isdigit():
        list_id = int(env_list_id)

    selected_variant = None
    if args.template:
        template_path = resolve_template(args.template)
        subject = (args.subject or DEFAULT_SUBJECT).strip()
        campaign_name = (args.name or "New Year 2027 · Custom Template").strip()
        campaign_tag = CAMPAIGN_TAG
        preview_override = None
    else:
        hash_key = args.ab_key or (f"list-{list_id}" if list_id is not None else "default")
        try:
            selected_variant = pick_variant(
                variant_id=args.variant,
                mode=args.ab_mode,
                key=hash_key if args.ab_mode == "hash" else None,
            )
        except ValueError as error:
            print(f"Config error: {error}", file=sys.stderr)
            return 2
        template_path = selected_variant.template_path
        subject = (args.subject or selected_variant.subject).strip()
        campaign_name = (args.name or f"{CAMPAIGN_NAME_PREFIX} · {selected_variant.label}").strip()
        campaign_tag = selected_variant.campaign_tag
        preview_override = selected_variant.preheader  # empty string suppresses previewText

    if not subject:
        print("Config error: the subject must not be empty.", file=sys.stderr)
        return 2
    if not sender_email or is_placeholder(sender_email) or not is_valid_email(sender_email):
        print("Config error: set BREVO_SENDER_EMAIL to a verified Brevo sender.", file=sys.stderr)
        return 2
    if not template_path.is_file():
        print(f"Config error: template not found: {template_path}", file=sys.stderr)
        return 2
    template_html = template_path.read_text(encoding="utf-8")
    if not template_html.strip():
        print("Config error: template is empty.", file=sys.stderr)
        return 2
    if "{{ contact.FIRSTNAME" not in template_html or "{{ unsubscribe }}" not in template_html:
        print(
            "Warning: the template is missing a Brevo contact.FIRSTNAME or unsubscribe token. "
            "Keep both for the real marketing campaign.",
            file=sys.stderr,
        )

    preview_text = (
        preview_override
        if selected_variant is not None
        else get_preheader(template_html)
    )

    if args.create_draft:
        if not api_key or is_placeholder(api_key):
            print("Config error: set BREVO_API_KEY in .env.", file=sys.stderr)
            return 2
        if list_id is None:
            print(
                "Config error: pass --list-id N or set BREVO_LIST_ID in .env. "
                "Use --list-lists to see the lists in Brevo.",
                file=sys.stderr,
            )
            return 2
        payload = build_campaign_payload(
            template_html=template_html,
            sender_name=sender_name,
            sender_email=sender_email,
            list_id=list_id,
            subject=subject,
            campaign_name=campaign_name,
            preview_text=preview_text,
        )
        status, body = api_request("POST", "/emailCampaigns", api_key, payload)
        if status in (200, 201) and isinstance(body, dict) and body.get("id"):
            print(f"Created Brevo Marketing campaign draft #{body['id']} (HTTP {status}).")
            if selected_variant is not None:
                print(f"Variant: [{selected_variant.id.upper()}] {selected_variant.label}")
            print(f"Subject: {subject}")
            print("It has NOT been sent. Review it in Brevo → Campaigns, then send.")
            return 0
        print_api_error(status, body)
        return 1

    # DRY RUN — print only, do not mutate anything.
    print("DRY RUN — no Brevo campaign was created and no email was sent.")
    print("Action: POST /v3/emailCampaigns (create draft, not send)")
    if selected_variant is not None:
        selection = "pinned" if args.variant else f"mode={args.ab_mode}"
        print(f"Variant: [{selected_variant.id.upper()}] {selected_variant.label} ({selection})")
    print(f"Template: {template_path}")
    print(f"Sender: {sender_name} <{sender_email}>")
    print(f"Subject: {subject}")
    print(f"Campaign name: {campaign_name}")
    print(f"Tag: (omitted from payload; local label={campaign_tag})")
    print(f"Preview text: {preview_text or '(none — uses opening line naturally)'}")
    print(f"HTML size: {len(template_html.encode('utf-8')):,} bytes")
    if list_id is None:
        print("List: NOT SET — pass --list-id N or set BREVO_LIST_ID in .env (see --list-lists).")
    else:
        print(f"List: id={list_id}")
    print("Contains contact.FIRSTNAME token: yes" if "{{ contact.FIRSTNAME" in template_html else "Contains contact.FIRSTNAME token: NO")
    print("Contains {{ unsubscribe }} token: yes" if "{{ unsubscribe }}" in template_html else "Contains {{ unsubscribe }} token: NO")
    print("A real send still needs --create-draft + review + --send-now ID --confirm-send, or the Brevo UI.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
