#!/usr/bin/env python3
"""Send one Brevo transactional test email.

Phase 0 only: this is a one-off test to yourself. Do not use this endpoint
for the bulk marketing campaign.

By default this script uses the approved Variant A personal template defined in
ab_variants.py (variant-a-personal-reply.html). You can also pick another
variant with --variant b|c, opt into rotation with --ab-mode random|hash, or
pass a custom file with --template. The small amount of Brevo Template
Language in it (contact.FIRSTNAME and unsubscribe) is rendered locally for this
single-recipient transactional test only. Keep the real Brevo tokens in the
source template for marketing campaigns.

Usage:
    python3 send_test.py --list-variants
    python3 send_test.py --dry-run
    python3 send_test.py --dry-run --first-name Rahul
    python3 send_test.py --dry-run --variant b
    python3 send_test.py
    python3 send_test.py --to someone@example.com
    python3 send_test.py --template email-mocks/note-variants/style-a-warm-letter.html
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

from ab_variants import format_variants_table, pick_variant

BASE_DIR = Path(__file__).resolve().parent
ENDPOINT = "https://api.brevo.com/v3/smtp/email"
DEFAULT_RECIPIENT = "ivjot.dev@gmail.com"
DEFAULT_TEMPLATE = BASE_DIR / "email-mocks" / "note-variants" / "style-a-warm-letter.html"
DEFAULT_SUBJECT = "Let's skip 'new year, new you' this year."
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
    """Read the chosen HTML template; default is the approved Style A email."""
    try:
        return template_path.read_text(encoding="utf-8")
    except FileNotFoundError:
        raise SystemExit(f"Missing template: {template_path}")


def render_template(template: str, first_name: str, recipient: str) -> str:
    """Render the merge tags needed for a single-recipient transactional test.

    Brevo's marketing campaigns resolve contact.FIRSTNAME and {{ unsubscribe }}
    themselves. This local test send cannot, so replace only those two tokens
    here. The original template files are never modified.
    """
    escaped_name = html.escape(first_name)
    rendered = re.sub(
        r"\{\{\s*contact\.FIRSTNAME(?:\|[^}]*)?\s*\}\}",
        lambda _match: escaped_name,
        template,
    )
    rendered = re.sub(r"\{\{\s*unsubscribe\s*\}\}", TEST_UNSUBSCRIBE_URL, rendered)

    # Backwards-compatible placeholders from the original setup-test template.
    rendered = rendered.replace("{{first_name}}", escaped_name)
    rendered = rendered.replace("{{recipient_email}}", html.escape(recipient))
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
) -> tuple[dict, str]:
    html_body = render_template(read_template(template_path), first_name, recipient)
    rendered_subject = render_subject(subject, first_name)
    text_body = html_to_text(html_body)

    payload = {
        "sender": {"name": sender_name, "email": sender_email},
        "to": [{"email": recipient}],
        "subject": rendered_subject,
        "htmlContent": html_body,
        "textContent": text_body,
        "replyTo": {"name": sender_name, "email": sender_email},
        "tags": ["new-year-2027", variant_tag, "single-recipient-test"],
    }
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
        "--variant",
        default=None,
        help="Pin a specific A/B variant (a, b, c or slug like personal-reply, personal-whatsapp, personal-site).",
    )
    parser.add_argument(
        "--ab-mode",
        choices=("default", "random", "hash"),
        default="default",
        help="Variant selection when --variant/--template is omitted (default: always Variant A).",
    )
    parser.add_argument(
        "--list-variants",
        action="store_true",
        help="Read-only: list the 3 A/B test variants, subjects, and template paths.",
    )
    parser.add_argument(
        "--template",
        default=None,
        help="Override with a specific HTML file instead of using the 3 A/B variants.",
    )
    parser.add_argument(
        "--subject",
        default=None,
        help="Subject override (default: the selected variant's subject line).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate configuration and print the request without sending.",
    )
    args = parser.parse_args()

    if args.list_variants:
        print(format_variants_table())
        return 0
    if args.template and args.variant:
        parser.error("Use either --variant or --template, not both.")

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

    selected_variant = None
    if args.template:
        template_path = Path(args.template).expanduser()
        if not template_path.is_absolute():
            template_path = (Path.cwd() / template_path).resolve()
            if not template_path.is_file():
                template_path = (BASE_DIR / args.template).resolve()
        subject = (args.subject or DEFAULT_SUBJECT).strip()
        variant_tag = "custom-template"
    else:
        try:
            selected_variant = pick_variant(
                variant_id=args.variant,
                mode=args.ab_mode,
                key=recipient if args.ab_mode == "hash" else None,
            )
        except ValueError as error:
            print(f"Config error: {error}", file=sys.stderr)
            return 2
        template_path = selected_variant.template_path
        subject = (args.subject or selected_variant.subject).strip()
        variant_tag = selected_variant.campaign_tag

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
    )

    if args.dry_run:
        print("DRY RUN — no email was sent.")
        print(f"Endpoint: {ENDPOINT}")
        print(f"From: {sender_name} <{sender_email}>")
        print(f"To: {recipient_name} <{recipient}>")
        if selected_variant is not None:
            print(f"Variant: [{selected_variant.id.upper()}] {selected_variant.label} (mode={args.ab_mode if not args.variant else 'pinned'})")
        print(f"Subject: {subject}")
        print(f"Template: {template_path}")
        print(f"Tags: {', '.join(payload['tags'])}")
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

    variant_note = f" (variant {selected_variant.id.upper()}: {selected_variant.slug})" if selected_variant else ""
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
