#!/usr/bin/env python3
"""Send one Brevo transactional test email.

Phase 0 only: this is a one-off test to yourself. Do not use this endpoint
for the bulk marketing campaign.

By default this script uses the active Variant A template defined in
email_variant.py. Pass --plain-text for its text/plain companion, or --template
to preview another file. The small amount of Brevo Template Language in it
(contact.FIRSTNAME and unsubscribe) is rendered locally for this
single-recipient transactional test only. Keep the real Brevo tokens in the
source template for marketing campaigns.

Usage:
    python3 send_test.py --dry-run
    python3 send_test.py --dry-run --first-name Rahul
    python3 send_test.py --plain-text --dry-run
    python3 send_test.py
    python3 send_test.py --to someone@example.com
    python3 send_test.py --template /path/to/custom.html
"""

from __future__ import annotations

import argparse
import html
import json
import os
import re
import ssl
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from email_variant import ACTIVE_VARIANT

BASE_DIR = Path(__file__).resolve().parent
ENDPOINT = "https://api.brevo.com/v3/smtp/email"
DEFAULT_RECIPIENT = "ivjot.dev@gmail.com"
DEFAULT_TEMPLATE = ACTIVE_VARIANT.template_path
PLAIN_TEXT_TEMPLATE = ACTIVE_VARIANT.plain_text_path
DEFAULT_SUBJECT = ACTIVE_VARIANT.subject
TEST_UNSUBSCRIBE_URL = (
    "mailto:nutrialimentbymansi@gmail.com"
    "?subject=Unsubscribe%20from%20NutriAliment%20emails"
)
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def load_env_file(path: Path) -> None:
    """Load KEY=VALUE lines without overriding variables already in the environment."""
    if not path.is_file():
        return
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        if line.startswith("export "):
            line = line[len("export ") :].strip()
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in {"'", '"'}:
            value = value[1:-1]
        os.environ.setdefault(key, value)


def is_valid_email(value: str) -> bool:
    return bool(EMAIL_RE.fullmatch(value))


def make_ssl_context() -> ssl.SSLContext:
    """Use a local CA bundle when the default Python install has none.

    The python.org build on this machine points at a missing certificate file.
    Prefer an explicit CA file, then common macOS/Linux locations, then certifi.
    """
    candidates: list[str] = []
    for env_name in ("SSL_CERT_FILE", "REQUESTS_CA_BUNDLE"):
        value = os.environ.get(env_name, "").strip()
        if value:
            candidates.append(value)

    default_paths = ssl.get_default_verify_paths()
    for path in (default_paths.cafile, default_paths.openssl_cafile):
        if path:
            candidates.append(path)

    candidates.extend(
        [
            "/etc/ssl/cert.pem",
            "/etc/ssl/certs/ca-certificates.crt",
            "/etc/pki/tls/certs/ca-bundle.crt",
            "/usr/local/etc/openssl/cert.pem",
            "/opt/homebrew/etc/openssl/cert.pem",
            "/opt/homebrew/etc/openssl@3/cert.pem",
        ]
    )

    seen: set[str] = set()
    for candidate in candidates:
        if candidate in seen:
            continue
        seen.add(candidate)
        if Path(candidate).is_file():
            try:
                return ssl.create_default_context(cafile=candidate)
            except (OSError, ssl.SSLError):
                continue

    try:
        import certifi
    except ImportError:
        pass
    else:
        return ssl.create_default_context(cafile=certifi.where())

    return ssl.create_default_context()


def is_placeholder(value: str) -> bool:
    lowered = value.lower()
    return "replace" in lowered or lowered.endswith("@yourdomain.com")


def read_template(template_path: Path = DEFAULT_TEMPLATE) -> str:
    """Read the chosen HTML or plain-text template; default is the Style A email."""
    try:
        return template_path.read_text(encoding="utf-8")
    except FileNotFoundError:
        raise SystemExit(f"Missing template: {template_path}")


def render_template(
    template: str,
    first_name: str,
    recipient: str,
    *,
    escape_html: bool = True,
) -> str:
    """Render the merge tags needed for a single-recipient transactional test.

    Brevo's marketing campaigns resolve contact.FIRSTNAME and {{ unsubscribe }}
    themselves. This local test send cannot, so replace only those two tokens
    here. The original template files are never modified.
    """
    safe_name = html.escape(first_name) if escape_html else first_name
    safe_recipient = html.escape(recipient) if escape_html else recipient
    rendered = re.sub(
        r"\{\{\s*contact\.FIRSTNAME(?:\|[^}]*)?\s*\}\}",
        lambda _match: safe_name,
        template,
    )
    rendered = re.sub(r"\{\{\s*unsubscribe\s*\}\}", TEST_UNSUBSCRIBE_URL, rendered)

    # Backwards-compatible placeholders from the original setup-test template.
    rendered = rendered.replace("{{first_name}}", safe_name)
    rendered = rendered.replace("{{recipient_email}}", safe_recipient)
    rendered = rendered.replace(
        "{{test_time}}", datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    )
    unresolved = re.findall(r"\{\{[^{}]{0,120}\}\}", rendered)
    if unresolved:
        raise SystemExit(f"Unresolved template token(s): {unresolved[:3]}")
    return rendered


def html_to_text(html_body: str) -> str:
    """Make a simple plain-text fallback from the HTML body (no external deps)."""
    text = re.sub(r"(?s)<!--.*?-->", "", html_body)
    text = re.sub(r"(?is)<(head|style|script)\b[^>]*>.*?</\1>", "", text)
    text = re.sub(
        r'(?is)<div[^>]*style="[^"]*(?:display\s*:\s*none|mso-hide\s*:\s*all)[^"]*"[^>]*>.*?</div>',
        "",
        text,
    )
    text = re.sub(r"(?i)<br\s*/?>", "\n", text)
    text = re.sub(r"(?i)</(?:p|div|tr|h[1-6]|table|li)>", "\n", text)
    text = re.sub(r"(?s)<[^>]+>", "", text)
    text = html.unescape(text)
    text = text.replace("\u200c", "").replace("\u200d", "").replace("\u00a0", " ")
    text = re.sub(r"[ \t]+", " ", text)
    lines = (line.strip() for line in text.splitlines())
    return "\n".join(line for line in lines if line)


def render_subject(subject: str, first_name: str) -> str:
    """Resolve contact.FIRSTNAME locally for single-recipient transactional tests."""
    rendered = re.sub(
        r"\{\{\s*contact\.FIRSTNAME(?:\|[^}]*)?\s*\}\}",
        lambda _match: first_name,
        subject,
    )
    rendered = rendered.replace("{{first_name}}", first_name)
    return rendered


def build_payload(
    sender_name: str,
    sender_email: str,
    recipient: str,
    first_name: str,
    template_path: Path = DEFAULT_TEMPLATE,
    subject: str = DEFAULT_SUBJECT,
    variant_tag: str = "note-style-a",
    plain_text_only: bool = False,
) -> tuple[dict, str]:
    rendered_subject = render_subject(subject, first_name)

    payload = {
        "sender": {"name": sender_name, "email": sender_email},
        "to": [{"email": recipient}],
        "subject": rendered_subject,
        "replyTo": {"name": sender_name, "email": sender_email},
        "tags": ["new-year-2027", variant_tag, "single-recipient-test"],
    }
    if plain_text_only:
        payload["textContent"] = render_template(
            read_template(template_path),
            first_name,
            recipient,
            escape_html=False,
        )
    else:
        html_body = render_template(read_template(template_path), first_name, recipient)
        payload["htmlContent"] = html_body
        payload["textContent"] = html_to_text(html_body)
    return payload, rendered_subject


def main() -> int:
    parser = argparse.ArgumentParser(description="Send one Brevo transactional test email.")
    parser.add_argument(
        "--to",
        default=None,
        help=f"Recipient override (default: TEST_RECIPIENT or {DEFAULT_RECIPIENT})",
    )
    parser.add_argument(
        "--first-name",
        default=None,
        help="Recipient first name for the greeting.",
    )
    parser.add_argument(
        "--template",
        default=None,
        help="Override with a custom HTML file instead of the active Variant A template.",
    )
    parser.add_argument(
        "--plain-text",
        action="store_true",
        help="Send the plain-text-only Variant A copy: textContent only, with no htmlContent.",
    )
    parser.add_argument(
        "--subject",
        default=None,
        help="Subject override (default: the active Variant A subject line).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate configuration and print the request without sending.",
    )
    args = parser.parse_args()

    if args.plain_text and args.template:
        parser.error("Use --plain-text by itself to keep the copy and subject matched to Variant A.")

    load_env_file(BASE_DIR / ".env")

    api_key = os.environ.get("BREVO_API_KEY", "").strip()
    sender_name = os.environ.get("BREVO_SENDER_NAME", "").strip() or "Test Sender"
    sender_email = os.environ.get("BREVO_SENDER_EMAIL", "").strip()
    recipient = (args.to or os.environ.get("TEST_RECIPIENT") or DEFAULT_RECIPIENT).strip()
    recipient_name = (
        args.first_name
        or ("" if args.to else os.environ.get("TEST_RECIPIENT_NAME", ""))
        or "there"
    ).strip()

    plain_text_only = bool(args.plain_text)
    if args.template:
        template_path = Path(args.template).expanduser()
        if not template_path.is_absolute():
            template_path = (Path.cwd() / template_path).resolve()
            if not template_path.is_file():
                template_path = (BASE_DIR / args.template).resolve()
        subject = (args.subject or DEFAULT_SUBJECT).strip()
        variant_tag = "custom-template"
    else:
        template_path = PLAIN_TEXT_TEMPLATE if plain_text_only else ACTIVE_VARIANT.template_path
        subject = (args.subject or ACTIVE_VARIANT.subject).strip()
        variant_tag = (
            f"{ACTIVE_VARIANT.campaign_tag}-plain-text"
            if plain_text_only
            else ACTIVE_VARIANT.campaign_tag
        )

    errors: list[str] = []
    if not sender_email or is_placeholder(sender_email) or not is_valid_email(sender_email):
        errors.append(
            "Set BREVO_SENDER_EMAIL in .env to a sender you verified in Brevo "
            "(not the placeholder)."
        )
    if not recipient or not is_valid_email(recipient):
        errors.append("Set TEST_RECIPIENT (or --to) to a valid email address.")
    if not template_path.is_file():
        errors.append(f"Template not found: {template_path}")
    if not subject:
        errors.append("The email subject must not be empty.")
    if errors:
        for error in errors:
            print(f"Config error: {error}", file=sys.stderr)
        return 2

    if sender_email.lower().endswith(("@gmail.com", "@googlemail.com")):
        print(
            "Warning: a Gmail From address is not recommended for sending through an ESP. "
            "Use a domain you own for the real campaign.",
            file=sys.stderr,
        )

    payload, subject = build_payload(
        sender_name,
        sender_email,
        recipient,
        recipient_name,
        template_path=template_path,
        subject=subject,
        variant_tag=variant_tag,
        plain_text_only=plain_text_only,
    )

    if args.dry_run:
        print("DRY RUN — no email was sent.")
        print(f"Endpoint: {ENDPOINT}")
        print(f"From: {sender_name} <{sender_email}>")
        print(f"To: {recipient_name} <{recipient}>")
        if not args.template:
            print(f"Variant: [{ACTIVE_VARIANT.id.upper()}] {ACTIVE_VARIANT.label}")
        print(f"Subject: {subject}")
        print(f"Template: {template_path}")
        print(f"Tags: {', '.join(payload['tags'])}")
        if plain_text_only:
            print("Body: text/plain only (htmlContent omitted)")
            print(f"Text: {len(payload['textContent']):,} characters")
        else:
            print(f"HTML: {len(payload['htmlContent']):,} characters")
        key_status = "configured" if api_key and not is_placeholder(api_key) else "not configured"
        print(f"API key: {key_status}")
        print("Payload:")
        print(json.dumps(payload, indent=2, ensure_ascii=False))
        return 0

    if not api_key or is_placeholder(api_key):
        print(
            "Config error: set BREVO_API_KEY in .env to a real Brevo API key. "
            "Run with --dry-run to inspect the request without a key.",
            file=sys.stderr,
        )
        return 2

    request = urllib.request.Request(
        ENDPOINT,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "accept": "application/json",
            "content-type": "application/json",
            "api-key": api_key,
        },
        method="POST",
    )

    variant_note = "" if args.template else f" (variant {ACTIVE_VARIANT.id.upper()}: {ACTIVE_VARIANT.slug})"
    if plain_text_only:
        variant_note += " — text/plain only"
    print(f"Sending test to {recipient}{variant_note}...")
    try:
        with urllib.request.urlopen(request, timeout=30, context=make_ssl_context()) as response:
            response_body = response.read().decode("utf-8", errors="replace")
            print(f"Brevo responded HTTP {response.status}.")
    except urllib.error.HTTPError as error:
        response_body = error.read().decode("utf-8", errors="replace")
        print(
            f"Brevo API error (HTTP {error.code}): {response_body}",
            file=sys.stderr,
        )
        return 1
    except urllib.error.URLError as error:
        print(f"Could not reach Brevo: {error.reason}", file=sys.stderr)
        return 1

    try:
        parsed = json.loads(response_body)
    except json.JSONDecodeError:
        print(response_body)
    else:
        message_id = parsed.get("messageId")
        if message_id:
            print(f"Message ID: {message_id}")
            print(f"Check the inbox and spam folder for {recipient}.")
        else:
            print(json.dumps(parsed, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
