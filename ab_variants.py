#!/usr/bin/env python3
"""Shared A/B/C test variant registry and selection logic.

Used by both send_test.py (one-recipient transactional preview) and
send_campaign.py (Brevo Marketing campaigns) so the three revamped templates,
their matching subject lines, preheaders, and tags stay in one place.

Selection modes:
    default (default) Always use Variant A (the approved active template).
    random            Pick any of the 3 variants uniformly at random.
    hash              Deterministically bucket by key (e.g. recipient email or
                      campaign/list identifier) using SHA-256 modulo 3.
"""

from __future__ import annotations

import hashlib
import random
from dataclasses import dataclass
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
AB_DIR = BASE_DIR / "email-mocks" / "ab-variants"


@dataclass(frozen=True)
class EmailVariant:
    id: str
    slug: str
    label: str
    template_path: Path
    subject: str
    preheader: str
    campaign_tag: str
    utm_prefix: str
    aliases: tuple[str, ...] = ()


DEFAULT_VARIANT_ID = "a"

AB_VARIANTS: tuple[EmailVariant, ...] = (
    EmailVariant(
        id="a",
        slug="personal-reply",
        label="A · Personal Note (Active — Website first + WhatsApp)",
        template_path=AB_DIR / "variant-a-personal-reply.html",
        subject='Quick question, {{ contact.FIRSTNAME|default:"there" }}',
        preheader="",
        campaign_tag="new-year-2027-personal-a-reply",
        utm_prefix="personal-a",
        aliases=("reply", "personal-a", "ab-a", "variant-a"),
    ),
    EmailVariant(
        id="b",
        slug="personal-whatsapp",
        label="B · Personal Note (1 WhatsApp link)",
        template_path=AB_DIR / "variant-b-personal-whatsapp.html",
        subject="Thought of you this week",
        preheader="",
        campaign_tag="new-year-2027-personal-b-whatsapp",
        utm_prefix="personal-b",
        aliases=("whatsapp", "wa", "personal-b", "ab-b", "variant-b"),
    ),
    EmailVariant(
        id="c",
        slug="personal-site",
        label="C · Personal Note (1 site link)",
        template_path=AB_DIR / "variant-c-personal-note.html",
        subject='Honest thought, {{ contact.FIRSTNAME|default:"there" }}',
        preheader="",
        campaign_tag="new-year-2027-personal-c-site",
        utm_prefix="personal-c",
        aliases=("site", "note", "personal-c", "ab-c", "variant-c"),
    ),
)

_RNG = random.SystemRandom()


def list_variants() -> tuple[EmailVariant, ...]:
    return AB_VARIANTS


def get_variant(variant_id: str) -> EmailVariant:
    needle = variant_id.strip().lower()
    for variant in AB_VARIANTS:
        if needle in {variant.id, variant.slug, variant.campaign_tag, *variant.aliases}:
            return variant
    valid = ", ".join(f"{v.id} ({v.slug})" for v in AB_VARIANTS)
    raise ValueError(f"Unknown variant {variant_id!r}. Choose one of: {valid}")


def pick_variant(
    *,
    variant_id: str | None = None,
    mode: str = "default",
    key: str | None = None,
) -> EmailVariant:
    """Select an email variant.

    - If variant_id is provided, return that exact variant.
    - If mode == "default", return the approved active Variant A.
    - If mode == "hash" and key is non-empty, bucket deterministically via SHA-256.
    - If mode == "random", pick uniformly at random across all 3 variants.
    """
    if variant_id:
        return get_variant(variant_id)
    if mode not in {"default", "random", "hash"}:
        raise ValueError(f"Unsupported A/B mode {mode!r}. Use 'default', 'random', or 'hash'.")
    if mode == "default":
        return get_variant(DEFAULT_VARIANT_ID)
    if mode == "hash":
        if not key or not key.strip():
            raise ValueError("Hash mode requires a non-empty key (e.g. recipient email or list ID).")
        digest = hashlib.sha256(key.strip().lower().encode("utf-8")).digest()
        index = int.from_bytes(digest[:8], "big") % len(AB_VARIANTS)
        return AB_VARIANTS[index]
    return _RNG.choice(AB_VARIANTS)


def format_variants_table() -> str:
    lines = [f"A/B test variants ({len(AB_VARIANTS)}):"]
    for v in AB_VARIANTS:
        size = f"{v.template_path.stat().st_size:,} bytes" if v.template_path.is_file() else "MISSING"
        lines.append(f"  [{v.id.upper()}] {v.label}")
        lines.append(f"      Subject:   {v.subject}")
        if v.preheader:
            lines.append(f"      Preheader: {v.preheader}")
        lines.append(f"      Tag:       {v.campaign_tag}")
        lines.append(f"      File:      {v.template_path.relative_to(BASE_DIR)} ({size})")
    return "\n".join(lines)
