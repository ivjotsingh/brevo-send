#!/usr/bin/env python3
"""Metadata for the active production Variant A email."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
EMAIL_DIR = BASE_DIR / "email-mocks"


@dataclass(frozen=True)
class EmailVariant:
    id: str
    slug: str
    label: str
    template_path: Path
    plain_text_path: Path
    subject: str
    campaign_tag: str
    preheader: str = ""


ACTIVE_VARIANT = EmailVariant(
    id="a",
    slug="personal-reply",
    label="Personal Note (Active — Website first + WhatsApp)",
    template_path=EMAIL_DIR / "variant-a.html",
    plain_text_path=EMAIL_DIR / "variant-a.txt",
    subject='Quick question, {{ contact.FIRSTNAME|default:"there" }}',
    campaign_tag="new-year-2027-personal-a-reply",
    preheader="",
)
