#!/usr/bin/env python3
"""Send one Brevo transactional test email.

Phase 0 only: this is a one-off test to yourself. Do not use this endpoint
for the bulk marketing campaign.

Usage:
    python3 send_test.py --dry-run
    python3 send_test.py
    python3 send_test.py --to someone@example.com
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

BASE_DIR = Path(__file__).resolve().parent
ENDPOINT = "https://api.brevo.com/v3/smtp/email"
DEFAULT_RECIPIENT = "ivjot.dev@gmail.com"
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


def read_template() -> str:
    template_path = BASE_DIR / "email_template.html"
    try:
        return template_path.read_text(encoding="utf-8")
    except FileNotFoundError:
        raise SystemExit(f"Missing template: {template_path}")


def build_payload(
    sender_name: str,
    sender_email: str,
    recipient: str,
    first_name: str,
) -> tuple[dict, str]:
    now = datetime.now(timezone.utc)
    sent_at = now.strftime("%Y-%m-%d %H:%M UTC")
    subject = "Quick email test from NutriAliment"

    html_body = (
        read_template()
        .replace("{{first_name}}", html.escape(first_name))
        .replace("{{recipient_email}}", html.escape(recipient))
        .replace("{{test_time}}", html.escape(sent_at))
    )
    text_body = (
        f"Hi {first_name},\n\n"
        "This is a quick test to confirm the new NutriAliment email setup is working.\n\n"
        "If this arrived and looks right, the sender domain and HTML template are working. "
        "If anything looks off, just reply to this email.\n\n"
        "Mansi\n\n"
        "Mansi Chadha\n"
        "Clinical & Sports Nutritionist\n"
        "NutriAliment by Mansi\n"
        "nutrialiment.in\n\n"
        f"One-off setup test · {sent_at}"
    )

    payload = {
        "sender": {"name": sender_name, "email": sender_email},
        "to": [{"email": recipient}],
        "subject": subject,
        "htmlContent": html_body,
        "textContent": text_body,
        "replyTo": {"name": sender_name, "email": sender_email},
        "tags": ["setup-test"],
    }
    return payload, subject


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
        "--dry-run",
        action="store_true",
        help="Validate configuration and print the request without sending.",
    )
    args = parser.parse_args()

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

    errors: list[str] = []
    if not sender_email or is_placeholder(sender_email) or not is_valid_email(sender_email):
        errors.append(
            "Set BREVO_SENDER_EMAIL in .env to a sender you verified in Brevo "
            "(not the placeholder)."
        )
    if not recipient or not is_valid_email(recipient):
        errors.append("Set TEST_RECIPIENT (or --to) to a valid email address.")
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

    payload, subject = build_payload(sender_name, sender_email, recipient, recipient_name)

    if args.dry_run:
        print("DRY RUN — no email was sent.")
        print(f"Endpoint: {ENDPOINT}")
        print(f"From: {sender_name} <{sender_email}>")
        print(f"To: {recipient_name} <{recipient}>")
        print(f"Subject: {subject}")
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

    print(f"Sending test to {recipient}...")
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
