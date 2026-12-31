#!/usr/bin/env python3
"""Daily NutriAliment marketing sender.

The audience lives in Firestore (nutrialiment-marketing -> marketing_emails).
This worker takes a random block of pending contacts for one slot, creates a
dedicated Brevo Marketing list and campaign, sends it, and records the result
in Firestore so the same slot / experiment can never be selected again.
Contacts with status=launch_scheduled and launchSlotKey=slot-1 are pinned to
the first slot; they join the normal pending picks and are also marked sent.

The default mode is read-only (--dry-run).

Schedule (Asia/Kolkata), 91/day (13 contacts per slot):
    08:00  13
    08:30  13
    09:00  13
    09:30  13
    10:00  13
    10:30  13
    11:00  13

Examples:
    python3 marketing_worker.py --status
    python3 marketing_worker.py --slot 1 --dry-run
    python3 marketing_worker.py --slot 1 --live
    python3 marketing_worker.py --slot 1 --date 2026-12-31 --live

Live mode sends real email to real people. Only run it with an explicit
go-ahead. It additionally requires the deployment kill-switch
LIVE_ENABLED=true, so a scheduler or typo cannot send by itself. Firestore
credentials come from NUTRIALIMENT_FIREBASE_CREDENTIALS, from firestore.json
in this repo, or from the marketing service-account JSON in ~/Downloads. The
Brevo key/sender come from .env / the environment.
"""

from __future__ import annotations

import argparse
import base64
import datetime as dt
import glob
import json
import os
import secrets
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from email_variant import ACTIVE_VARIANT
from send_campaign import (
    CAMPAIGN_NAME_PREFIX,
    api_request as brevo_api_request,
    build_campaign_payload,
    load_settings,
)
from send_test import is_placeholder, is_valid_email


BASE_DIR = Path(__file__).resolve().parent
FIRESTORE_BASE = "https://firestore.googleapis.com/v1"
PROJECT = "nutrialiment-marketing"
DB = f"projects/{PROJECT}/databases/(default)"
DOCS = f"{FIRESTORE_BASE}/{DB}/documents"
EMAILS = "marketing_emails"
BATCHES = "marketing_email_batches"
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))

SLOTS = [
    (1, "08:00", 13),
    (2, "08:30", 13),
    (3, "09:00", 13),
    (4, "09:30", 13),
    (5, "10:00", 13),
    (6, "10:30", 13),
    (7, "11:00", 13),
]

LAUNCH_SLOT = 1
LAUNCH_SLOT_KEY = "slot-1"


# ---------------------------------------------------------------------------
# Firestore REST
# ---------------------------------------------------------------------------

class FirestoreNotFound(RuntimeError):
    pass


def _b64url(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode("ascii")


def find_credentials() -> Path:
    override = os.environ.get("NUTRIALIMENT_FIREBASE_CREDENTIALS", "").strip()
    candidates = []
    if override:
        candidates.append(Path(override).expanduser())
    candidates.append(BASE_DIR / "firestore.json")
    candidates.extend(
        Path(p)
        for p in sorted(
            glob.glob(str(Path.home() / "Downloads" / "nutrialiment-marketing-firebase-adminsdk-*.json"))
        )
    )
    for path in candidates:
        if path.is_file():
            return path
    raise SystemExit(
        "Firestore credentials not found. Set NUTRIALIMENT_FIREBASE_CREDENTIALS "
        "or put the service-account JSON at firestore.json."
    )


def firestore_token() -> str:
    sa = json.loads(find_credentials().read_text(encoding="utf-8"))
    if sa.get("type") != "service_account":
        raise RuntimeError("Credential file is not a service-account JSON")
    if sa.get("project_id") != PROJECT:
        raise RuntimeError(
            f"Credential project {sa.get('project_id')!r} is not {PROJECT!r}"
        )
    now = int(time.time())
    header = _b64url(
        json.dumps({"alg": "RS256", "typ": "JWT"}, separators=(",", ":")).encode()
    )
    claims = {
        "iss": sa["client_email"],
        "scope": "https://www.googleapis.com/auth/datastore",
        "aud": sa.get("token_uri", "https://oauth2.googleapis.com/token"),
        "iat": now,
        "exp": now + 3600,
    }
    payload = _b64url(json.dumps(claims, separators=(",", ":")).encode())
    signing_input = f"{header}.{payload}".encode("ascii")
    fd, keyfile = tempfile.mkstemp(prefix="fs-key-", suffix=".pem")
    os.close(fd)
    os.chmod(keyfile, 0o600)
    try:
        Path(keyfile).write_text(sa["private_key"], encoding="utf-8")
        signature = subprocess.run(
            ["/usr/bin/openssl", "dgst", "-sha256", "-sign", keyfile],
            input=signing_input,
            capture_output=True,
            check=True,
            timeout=30,
        ).stdout
    finally:
        Path(keyfile).unlink(missing_ok=True)
    assertion = f"{header}.{payload}.{_b64url(signature)}"
    data = urllib.parse.urlencode(
        {
            "grant_type": "urn:ietf:params:oauth:grant-type:jwt-bearer",
            "assertion": assertion,
        }
    ).encode("ascii")
    request = urllib.request.Request(
        sa.get("token_uri", "https://oauth2.googleapis.com/token"),
        data=data,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    with urllib.request.urlopen(request, timeout=60) as response:
        return json.load(response)["access_token"]


def fs_request(token: str, method: str, url: str, body=None, attempts: int = 5):
    data = None if body is None else json.dumps(body).encode("utf-8")
    for attempt in range(attempts):
        request = urllib.request.Request(
            url,
            data=data,
            method=method,
            headers={
                "Authorization": "Bearer " + token,
                "Content-Type": "application/json",
            },
        )
        try:
            with urllib.request.urlopen(request, timeout=120) as response:
                raw = response.read()
                return json.loads(raw) if raw else {}
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", "replace")
            if exc.code == 404:
                raise FirestoreNotFound(detail) from exc
            if exc.code not in (429, 500, 502, 503, 504) or attempt == attempts - 1:
                raise RuntimeError(f"Firestore HTTP {exc.code}: {detail[:1200]}") from exc
        except (urllib.error.URLError, TimeoutError) as exc:
            if attempt == attempts - 1:
                raise
        time.sleep(2 ** attempt)
    raise RuntimeError("unreachable")


def fs_get_optional(token: str, document_name: str):
    try:
        return fs_request(token, "GET", f"{FIRESTORE_BASE}/{document_name}")
    except FirestoreNotFound:
        return None


def fs_string(value: str) -> dict:
    return {"stringValue": value}


def fs_timestamp(value: str) -> dict:
    return {"timestampValue": value}


def fs_null() -> dict:
    return {"nullValue": None}


def now_utc() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat().replace(
        "+00:00", "Z"
    )


def live_enabled() -> bool:
    """Global kill-switch for real sends.

    --live alone is not enough: the process must also be explicitly switched
    on with LIVE_ENABLED=true. Read-only modes are never gated by this.
    """
    return os.environ.get("LIVE_ENABLED", "").strip().lower() == "true"


def pending_filter() -> dict:
    return {
        "compositeFilter": {
            "op": "AND",
            "filters": [
                {
                    "fieldFilter": {
                        "field": {"fieldPath": "status"},
                        "op": "EQUAL",
                        "value": fs_string("pending"),
                    }
                },
                {
                    "fieldFilter": {
                        "field": {"fieldPath": "consentStatus"},
                        "op": "EQUAL",
                        "value": fs_string("Active"),
                    }
                },
            ],
        }
    }


def count_pending(token: str) -> int:
    body = {
        "structuredAggregationQuery": {
            "structuredQuery": {
                "from": [{"collectionId": EMAILS}],
                "where": pending_filter(),
            },
            "aggregations": [{"alias": "total", "count": {}}],
        }
    }
    result = fs_request(token, "POST", DOCS + ":runAggregationQuery", body)
    return int(result[0]["result"]["aggregateFields"]["total"]["integerValue"])


def field_string(document: dict, path: str) -> str:
    return document.get("fields", {}).get(path, {}).get("stringValue", "")


def choose_sample(token: str, take: int):
    """Return (pending_count, docs). Uniform random block of the pending queue.

    Firestore returns the pending set in document-id order. Picking a uniformly
    random offset from the current pending count gives every pending contact
    the same chance of being in this slot, without needing a composite index.
    """
    pending = count_pending(token)
    if take <= 0 or pending == 0:
        return pending, []
    take = min(take, pending)
    offset = secrets.randbelow(pending - take + 1)
    query = {
        "from": [{"collectionId": EMAILS}],
        "where": pending_filter(),
        "offset": offset,
        "limit": take,
        "select": {
            "fields": [
                {"fieldPath": "email"},
                {"fieldPath": "firstName"},
                {"fieldPath": "name"},
                {"fieldPath": "consentStatus"},
                {"fieldPath": "status"},
            ]
        },
    }
    result = fs_request(token, "POST", DOCS + ":runQuery", {"structuredQuery": query})
    docs = [item["document"] for item in result if isinstance(item, dict) and "document" in item]
    if len(docs) != take:
        raise RuntimeError(f"Expected {take} documents from Firestore, got {len(docs)}")
    names = {d["name"] for d in docs}
    if len(names) != take:
        raise RuntimeError("Firestore returned duplicate document names")
    for d in docs:
        if field_string(d, "consentStatus") != "Active":
            raise RuntimeError("Selected a non-Active consent record; refusing to send")
    return pending, docs


def choose_launch_docs(token: str, slot: int) -> list[dict]:
    """Return the pinned first-slot contacts, if any.

    Launch contacts use status=launch_scheduled, so they never enter the
    regular pending pool. The first slot includes them alongside its random
    pending picks, and the normal claim/send flow marks them sent so a later
    slot or day cannot reuse them.
    """
    if slot != LAUNCH_SLOT:
        return []
    query = {
        "from": [{"collectionId": EMAILS}],
        "where": {
            "fieldFilter": {
                "field": {"fieldPath": "status"},
                "op": "EQUAL",
                "value": fs_string("launch_scheduled"),
            }
        },
        "limit": 100,
    }
    result = fs_request(token, "POST", DOCS + ":runQuery", {"structuredQuery": query})
    docs = [item["document"] for item in result if isinstance(item, dict) and "document" in item]
    docs = [
        doc
        for doc in docs
        if field_string(doc, "launchSlotKey") == LAUNCH_SLOT_KEY
    ]
    if not docs:
        return []
    if len({doc["name"] for doc in docs}) != len(docs):
        raise RuntimeError("Launch cohort contains duplicate document names")
    for doc in docs:
        if field_string(doc, "status") != "launch_scheduled":
            raise RuntimeError(
                f"Launch contact has unexpected status {field_string(doc, 'status')!r}"
            )
        if field_string(doc, "consentStatus") != "Active":
            raise RuntimeError(
                "Launch contact is not consentStatus Active; refusing to send"
            )
    return docs


def batch_doc_name(batch_id: str) -> str:
    return f"{DB}/documents/{BATCHES}/{batch_id}"


def build_claim_writes(docs, batch_id, experiment, slot, date_str, slot_time):
    now = now_utc()
    writes = []
    contact_ids = []
    for d in docs:
        cid = d["name"].rsplit("/", 1)[-1]
        contact_ids.append(cid)
        writes.append(
            {
                "update": {
                    "name": d["name"],
                    "fields": {
                        "status": fs_string("in_batch"),
                        "batchId": fs_string(batch_id),
                        "experimentId": fs_string(experiment),
                        "updatedAt": fs_timestamp(now),
                    },
                },
                "updateMask": {
                    "fieldPaths": ["status", "batchId", "experimentId", "updatedAt"]
                },
                # A precondition is oneof: use the read updateTime, not exists.
                "currentDocument": {"updateTime": d["updateTime"]},
            }
        )
    batch_fields = {
        "batchId": fs_string(batch_id),
        "experimentId": fs_string(experiment),
        "slotDate": fs_string(date_str),
        "slotIndex": {"integerValue": str(slot)},
        "slotTime": fs_string(slot_time),
        "timezone": fs_string("Asia/Kolkata"),
        "count": {"integerValue": str(len(docs))},
        "contactIds": {"arrayValue": {"values": [fs_string(x) for x in contact_ids]}},
        "status": fs_string("claimed"),
        "createdAt": fs_timestamp(now),
        "updatedAt": fs_timestamp(now),
    }
    writes.append(
        {
            "update": {
                "name": f"{DB}/documents/{BATCHES}/{batch_id}",
                "fields": batch_fields,
            },
            "currentDocument": {"exists": False},
        }
    )
    return writes


def update_batch(token: str, batch_id: str, fields: dict):
    writes = [
        {
            "update": {
                "name": f"{DB}/documents/{BATCHES}/{batch_id}",
                "fields": fields,
            },
            "updateMask": {"fieldPaths": list(fields.keys())},
        }
    ]
    fs_request(token, "POST", DOCS + ":commit", {"writes": writes})


def release_contacts(token: str, docs, batch_id: str, reason: str):
    now = now_utc()
    writes = []
    for d in docs:
        prior_status = field_string(d, "status") or "pending"
        writes.append(
            {
                "update": {
                    "name": d["name"],
                    "fields": {
                        "status": fs_string(prior_status),
                        "batchId": fs_null(),
                        "updatedAt": fs_timestamp(now),
                    },
                },
                "updateMask": {"fieldPaths": ["status", "batchId", "updatedAt"]},
            }
        )
    if writes:
        fs_request(token, "POST", DOCS + ":commit", {"writes": writes})
    update_batch(
        token,
        batch_id,
        {
            "status": fs_string("failed_pre_send"),
            "lastError": fs_string(reason[:900]),
            "updatedAt": fs_timestamp(now),
        },
    )


def mark_sent(token: str, docs, batch_id: str, campaign_id: str):
    now = now_utc()
    writes = []
    for d in docs:
        writes.append(
            {
                "update": {
                    "name": d["name"],
                    "fields": {
                        "status": fs_string("sent"),
                        "campaignId": fs_string(campaign_id),
                        "sentAt": fs_timestamp(now),
                        "updatedAt": fs_timestamp(now),
                    },
                },
                "updateMask": {
                    "fieldPaths": ["status", "campaignId", "sentAt", "updatedAt"]
                },
            }
        )
    fs_request(token, "POST", DOCS + ":commit", {"writes": writes})
    update_batch(
        token,
        batch_id,
        {
            "status": fs_string("sent"),
            "campaignId": fs_string(campaign_id),
            "sentAt": fs_timestamp(now),
            "updatedAt": fs_timestamp(now),
        },
    )


# ---------------------------------------------------------------------------
# Brevo
# ---------------------------------------------------------------------------

def brevo_call(method: str, path: str, api_key: str, payload=None):
    status, body = brevo_api_request(method, path, api_key, payload)
    if status == 0 or status >= 300:
        raise RuntimeError(f"Brevo {method} {path} failed: HTTP {status} {str(body)[:700]}")
    return body


def create_brevo_list(api_key: str, name: str) -> int:
    folder_id = int(os.environ.get("BREVO_FOLDER_ID", "1"))
    body = brevo_call("POST", "/contacts/lists", api_key, {"name": name, "folderId": folder_id})
    return int(body["id"])


def import_brevo_contacts(api_key: str, list_id: int, docs) -> int:
    json_body = []
    for d in docs:
        email = field_string(d, "email").strip().lower()
        first = field_string(d, "firstName").strip() or field_string(d, "name").split()[0].title()
        json_body.append({"email": email, "attributes": {"FIRSTNAME": first}})
    body = brevo_call(
        "POST",
        "/contacts/import",
        api_key,
        {
            "jsonBody": json_body,
            "listIds": [list_id],
            "updateExistingContacts": True,
            "disableNotification": True,
        },
    )
    return int(body.get("processId", 0) or 0)


def wait_for_list(api_key: str, list_id: int, expected: int) -> dict:
    last = {}
    for _ in range(60):
        last = brevo_call("GET", f"/contacts/lists/{list_id}", api_key)
        if int(last.get("uniqueSubscribers", 0) or 0) >= expected:
            return last
        time.sleep(2)
    raise RuntimeError(
        f"Brevo list {list_id} did not reach {expected} subscribers "
        f"(last uniqueSubscribers={last.get('uniqueSubscribers')})"
    )


def create_and_send_campaign(api_key: str, list_id: int, batch_id: str, count: int):
    # Approved active template only (Variant A = variant-a.html).
    variant = ACTIVE_VARIANT
    template_html = variant.template_path.read_text(encoding="utf-8")
    if "{{ contact.FIRSTNAME" not in template_html or "{{ unsubscribe }}" not in template_html:
        raise RuntimeError(f"Template {variant.template_path} is missing required Brevo tokens")
    payload = build_campaign_payload(
        template_html=template_html,
        sender_name=os.environ.get("BREVO_SENDER_NAME", "").strip() or "Mansi",
        sender_email=os.environ.get("BREVO_SENDER_EMAIL", "").strip(),
        list_id=list_id,
        subject=variant.subject,
        campaign_name=f"{CAMPAIGN_NAME_PREFIX} · {batch_id}",
        tag=variant.campaign_tag,
        preview_text=variant.preheader,
    )
    # This Brevo account's plan rejects the optional campaign `tag` field
    # (HTTP 405 "not allowed to avail tag option"). Tags are only internal
    # reporting labels, so omit it for the automated sends.
    payload.pop("tag", None)
    body = brevo_call("POST", "/emailCampaigns", api_key, payload)
    campaign_id = str(body["id"])
    return campaign_id, variant


def send_campaign_now(api_key: str, campaign_id: str) -> None:
    brevo_call("POST", f"/emailCampaigns/{campaign_id}/sendNow", api_key)


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def slot_for_number(number: int):
    for slot in SLOTS:
        if slot[0] == number:
            return slot
    raise ValueError(f"Unknown slot {number}")


def parse_date(value: str | None) -> str:
    if value:
        dt.date.fromisoformat(value)
        return value
    return dt.datetime.now(IST).date().isoformat()


def print_status(token: str):
    print("marketing_emails pending + Active:", count_pending(token))
    print("  status=pending:", _aggregate_one(token, "status", "pending"))
    print("  status=launch_scheduled:", _aggregate_one(token, "status", "launch_scheduled"))
    print("  consentStatus=Active:", _aggregate_one(token, "consentStatus", "Active"))


def _aggregate_one(token: str, field: str, value: str) -> int:
    body = {
        "structuredAggregationQuery": {
            "structuredQuery": {
                "from": [{"collectionId": EMAILS}],
                "where": {
                    "fieldFilter": {
                        "field": {"fieldPath": field},
                        "op": "EQUAL",
                        "value": fs_string(value),
                    }
                },
            },
            "aggregations": [{"alias": "total", "count": {}}],
        }
    }
    result = fs_request(token, "POST", DOCS + ":runAggregationQuery", body)
    return int(result[0]["result"]["aggregateFields"]["total"]["integerValue"])


def preflight_checks(
    token: str,
    docs,
    batch_id: str,
    date_str: str,
    slot: int,
    slot_time: str,
    count: int,
    launch_count: int = 0,
):
    """Read-only checks that exercise the worker's full configuration path."""
    problems = []

    def check(label: str, condition: bool, detail: str = ""):
        print(("PASS  " if condition else "FAIL  ") + label + (f" — {detail}" if detail else ""))
        if not condition:
            problems.append(label)

    daily_total = sum(x[2] for x in SLOTS)
    check(
        f"slot plan is 13 per slot ({daily_total}/day)",
        [x[2] for x in SLOTS] == [13] * 7,
        str([x[2] for x in SLOTS]),
    )
    expected_selected = launch_count + min(count - launch_count, mw_pending_count(token))
    check("selected contact count matches slot", len(docs) == expected_selected,
          f"{len(docs)} selected, slot target {count}")
    check("all selected emails are syntactically valid",
          all(is_valid_email(field_string(d, "email")) for d in docs))
    check("all selected contacts have firstName",
          all(field_string(d, "firstName").strip() for d in docs))
    check("all selected contacts are consentStatus Active",
          all(field_string(d, "consentStatus") == "Active" for d in docs))
    check("all selected documents are distinct", len({d["name"] for d in docs}) == len(docs))
    check("claim payload is buildable", len(build_claim_writes(docs, batch_id, "preflight-only", slot, date_str, slot_time)) == len(docs) + 1)
    check("experiment batch does not already exist",
          fs_get_optional(token, batch_doc_name(batch_id)) is None, batch_id)

    try:
        variant = ACTIVE_VARIANT
        html_text = variant.template_path.read_text(encoding="utf-8")
        check("template exists and has required Brevo tokens",
              "{{ contact.FIRSTNAME" in html_text and "{{ unsubscribe }}" in html_text,
              f"variant {variant.id.upper()} · {variant.template_path.name}")
        payload = build_campaign_payload(
            template_html=html_text,
            sender_name=os.environ.get("BREVO_SENDER_NAME", "").strip() or "Mansi",
            sender_email=os.environ.get("BREVO_SENDER_EMAIL", "").strip(),
            list_id=0,
            subject=variant.subject,
            campaign_name=f"{CAMPAIGN_NAME_PREFIX} · {batch_id}",
            tag=variant.campaign_tag,
            preview_text=variant.preheader,
        )
        payload.pop("tag", None)  # this Brevo plan rejects the tag option
        check("campaign payload is buildable",
              payload.get("recipients", {}).get("listIds") == [0]
              and payload.get("sender", {}).get("email")
              and bool(payload.get("htmlContent")))
        check("subject is present", bool(variant.subject))
    except Exception as exc:
        check("template + campaign payload build", False, f"{type(exc).__name__}: {exc}")

    sender_email = os.environ.get("BREVO_SENDER_EMAIL", "").strip()
    api_key = os.environ.get("BREVO_API_KEY", "").strip()
    check("configured sender email is valid",
          bool(sender_email) and not is_placeholder(sender_email) and is_valid_email(sender_email),
          sender_email)
    if not api_key or is_placeholder(api_key):
        check("Brevo API key is configured", False)
    else:
        try:
            account = brevo_call("GET", "/account", api_key)
            check("Brevo API key is accepted", True,
                  ", ".join(str(p.get("type")) for p in account.get("plan", []) if isinstance(p, dict)))
            senders = brevo_call("GET", "/senders", api_key).get("senders", [])
            matches_sender = any(
                str(s.get("email", "")).lower() == sender_email.lower() and s.get("active") is True
                for s in senders if isinstance(s, dict)
            )
            check("configured sender is verified + active in Brevo", matches_sender)
            domains = brevo_call("GET", "/senders/domains", api_key).get("domains", [])
            domain = sender_email.rsplit("@", 1)[-1].lower() if "@" in sender_email else ""
            domain_ok = any(
                str(x.get("domain_name", "")).lower() == domain
                and x.get("authenticated") is True and x.get("verified") is True
                for x in domains if isinstance(x, dict)
            )
            check("sender domain is authenticated + verified", domain_ok, domain)
            folder_id = int(os.environ.get("BREVO_FOLDER_ID", "1"))
            folders = brevo_call("GET", "/contacts/folders?limit=50", api_key).get("folders", [])
            check("Brevo list folder exists", any(int(x.get("id", -1)) == folder_id for x in folders),
                  f"folderId={folder_id}")
        except Exception as exc:
            check("Brevo read-only preflight", False, f"{type(exc).__name__}: {exc}")

    print(f"PRE-FLIGHT {'FAILED' if problems else 'PASSED'}: "
          f"{len(docs)} contact(s) selected for slot {slot} at {slot_time} IST on {date_str} "
          f"(pending pool: {mw_pending_count(token)}).")
    return problems


def mw_pending_count(token: str) -> int:
    return count_pending(token)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--slot", type=int, choices=range(1, 8))
    parser.add_argument("--date", default=None, help="YYYY-MM-DD in Asia/Kolkata; default today")
    parser.add_argument(
        "--experiment",
        default=os.environ.get("MARKETING_EXPERIMENT_ID", "new-year-2027"),
        help="Experiment id stored on docs + batches (default new-year-2027)",
    )
    parser.add_argument("--status", action="store_true", help="Read-only counts")
    parser.add_argument("--dry-run", action="store_true", help="Select a sample but change nothing")
    parser.add_argument(
        "--live",
        action="store_true",
        help="REAL SEND: create Brevo list/campaign, send, mark Firestore",
    )
    args = parser.parse_args()

    if args.dry_run and args.live:
        parser.error("choose either --dry-run or --live")
    if args.live and not live_enabled():
        print(
            "REFUSED: --live requires LIVE_ENABLED=true (global kill-switch). "
            "No Firestore write, no Brevo call, no email sent.",
            file=sys.stderr,
        )
        return 2

    load_settings()
    token = firestore_token()

    if args.status:
        print_status(token)
        return 0

    if args.slot is None:
        parser.error("--slot is required unless --status is used")

    _, slot_time, count = slot_for_number(args.slot)
    date_str = parse_date(args.date)
    batch_id = f"{args.experiment}_{date_str}_{slot_time.replace(':', '')}"
    print(f"batch={batch_id} slot={args.slot} time={slot_time} IST count={count} experiment={args.experiment}")

    existing = fs_get_optional(token, batch_doc_name(batch_id))
    if existing is not None:
        status = field_string(existing, "status")
        print(f"SKIP: batch {batch_id} already exists (status={status}). Not sending again.")
        return 0

    launch_docs = choose_launch_docs(token, args.slot)
    if len(launch_docs) > count:
        print(
            f"ERROR: {len(launch_docs)} launch contacts are pinned to slot {args.slot}, "
            f"but the slot target is {count}.",
            file=sys.stderr,
        )
        return 1
    if launch_docs:
        pending, extra = (
            choose_sample(token, count - len(launch_docs))
            if count > len(launch_docs)
            else (count_pending(token), [])
        )
        docs = launch_docs + extra
        print(
            f"pending before: {pending}; selected: {len(docs)}; "
            f"{len(launch_docs)} launch contact(s) pinned for slot {args.slot}"
        )
    else:
        pending, docs = choose_sample(token, count)
        print(f"pending before: {pending}; selected: {len(docs)}; random offset was used")
    if not args.live:
        problems = preflight_checks(
            token,
            docs,
            batch_id,
            date_str,
            args.slot,
            slot_time,
            count,
            launch_count=len(launch_docs),
        )
        print("DRY RUN: no Firestore write, no Brevo list/campaign, no email sent.")
        return 1 if problems else 0

    if not docs:
        print("No pending contacts; nothing to send.")
        return 0
    api_key = os.environ.get("BREVO_API_KEY", "").strip()
    if not api_key:
        raise SystemExit("BREVO_API_KEY is not configured")

    # Atomically claim: each selected doc gets status=in_batch and the batch marker
    # is created with exists=false. A concurrent/second run cannot claim it again.
    claim = build_claim_writes(docs, batch_id, args.experiment, args.slot, date_str, slot_time)
    fs_request(token, "POST", DOCS + ":commit", {"writes": claim})
    print(f"claimed {len(docs)} contacts in Firestore as in_batch")

    stage = "claimed"
    list_id = None
    campaign_id = None
    try:
        list_name = f"NutriAliment · {args.experiment} · {date_str} {slot_time} · {len(docs)}"
        list_id = create_brevo_list(api_key, list_name)
        update_batch(
            token,
            batch_id,
            {"brevoListId": fs_string(str(list_id)), "updatedAt": fs_timestamp(now_utc())},
        )
        print(f"Brevo list created: {list_id}")
        stage = "list_created"

        process_id = import_brevo_contacts(api_key, list_id, docs)
        print(f"Brevo import queued: processId={process_id}")
        wait_for_list(api_key, list_id, len(docs))
        stage = "imported"

        campaign_id, variant = create_and_send_campaign(api_key, list_id, batch_id, len(docs))
        update_batch(
            token,
            batch_id,
            {
                "campaignId": fs_string(campaign_id),
                "variant": fs_string(variant.id),
                "subject": fs_string(variant.subject),
                "status": fs_string("campaign_created"),
                "updatedAt": fs_timestamp(now_utc()),
            },
        )
        print(f"Brevo campaign created: {campaign_id} (variant {variant.id.upper()})")
        stage = "campaign_created"

        stage = "send_invoked"
        send_campaign_now(api_key, campaign_id)
        print("Brevo accepted sendNow")
        stage = "sent"
        mark_sent(token, docs, batch_id, campaign_id)
        print(f"DONE: marked {len(docs)} contacts sent; batch {batch_id}")
        return 0
    except Exception as exc:
        reason = f"{type(exc).__name__}: {exc}"
        print("ERROR:", reason, file=sys.stderr)
        try:
            if stage in ("claimed", "list_created", "imported", "campaign_created"):
                release_contacts(token, docs, batch_id, reason)
                print("Rolled back contacts to their prior status; batch marked failed_pre_send.")
            else:
                update_batch(
                    token,
                    batch_id,
                    {
                        "status": fs_string("send_uncertain"),
                        "lastError": fs_string(reason[:900]),
                        "updatedAt": fs_timestamp(now_utc()),
                    },
                )
                print("Send result uncertain. Contacts stay in_batch; check Brevo before retrying.")
        except Exception as second:
            print("ALSO failed to record error:", second, file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
