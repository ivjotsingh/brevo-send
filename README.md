# Brevo 30k campaign — starter kit

## TL;DR

Start with **one test email to `ivjot.dev@gmail.com`** — not the 30k send.

- **Phase 0 (now):** send one transactional test through Brevo's API. This proves the API key, sender, and delivery path work.
- **Phase 1:** contact intake → dedupe, email verification, suppression → SQLite master. (The separate consent-check module is deferred.)
- **Phase 2:** daily worker → one Brevo **marketing campaign** per day with **≤300 recipients** → local send ledger.
- **Phase 3:** Brevo webhooks → delivery/bounce/unsubscribe history, then a Streamlit dashboard behind auth.

The working 30k list is **not** in this folder yet. `contacts.xlsx` is a one-row starter template.

## Three constraints that shape the build

1. **Free plan campaign mechanics.** Brevo allows 300 sends/day, with no rollover. A campaign with more than 300 recipients sends to only 300 that day; the rest must go through the manual **Requeue** action. Once the daily limit is hit, you cannot schedule the next day's campaign. I found no documented Requeue API endpoint, so we should validate this with a 301-contact test before building the scheduler. The safe design is **daily campaigns of ≤300**, each with its own list.
2. **Marketing vs. transactional.** Phase 0 uses Brevo's transactional API because it is a one-off test to yourself. The real 30k send must use the marketing campaign API, which handles list membership and unsubscribe compliance. Do not bulk-send marketing through the transactional/SMTP endpoint.
3. **Consent (deferred).** No separate consent-check module is being built right now. Brevo's anti-spam policy still applies to the real campaign, so keep unsubscribe, complaint, and bounce suppression in place.

Other free-plan details: 100,000 stored contacts, one user, no A/B testing, no embedded images, no dedicated IPs, no landing pages, a max of 2,000 unique contacts entering automations, and the "Sent with Brevo" footer.

References: [Free-plan limits](https://help.brevo.com/hc/en-us/articles/208580669-FAQs-What-are-the-limits-of-the-Free-plan) · [Anti-spam policy](https://www.brevo.com/legal/antispampolicy/) · [API docs](https://developers.brevo.com/).

## Run the one-recipient test

1. Create a free Brevo account.
2. Add and verify a sender under **Senders, Domains & Dedicated IPs → Senders**. Prefer a domain you own; don't use a Gmail address as the `From` address.
3. Create an API key under **SMTP & API → API keys**. Copy it once — Brevo will not show it again.
4. Create your local config:
   ```bash
   cp .env.example .env
   ```
5. Fill in `.env`:
   ```dotenv
   BREVO_API_KEY=xkeysib-...
   BREVO_SENDER_EMAIL=you@yourdomain.com
   BREVO_SENDER_NAME=Your Name
   TEST_RECIPIENT=ivjot.dev@gmail.com
   ```
6. Preview the request without sending:
   ```bash
   python3 send_test.py --dry-run
   ```
7. Send the test:
   ```bash
   python3 send_test.py
   ```

The script uses only the Python standard library. It prints the Brevo response and message ID, and never prints the API key. Treat the test as consuming one of the 300 daily sends.

`send_test.py` and `send_campaign.py` now default to **Variant A** (the approved
minimal, personal 1-to-1 template — no tables, no images, no `<style>` blocks,
no UTMs; light inline typography and one primary button for Gmail Primary-tab feel):

| Variant | File | Subject | Links (excl. unsubscribe) |
|---|---|---|---|
| **A (active default)** | `email-mocks/ab-variants/variant-a-personal-reply.html` | `Quick question, {{ contact.FIRSTNAME\|default:"there" }}` | **2 content links** — primary `Explore NutriAliment` button, secondary WhatsApp text link (no UTMs) |
| B *(inactive)* | `email-mocks/ab-variants/variant-b-personal-whatsapp.html` | `Thought of you this week` | 1 plain WhatsApp text link |
| C *(inactive)* | `email-mocks/ab-variants/variant-c-personal-note.html` | `Honest thought, {{ contact.FIRSTNAME\|default:"there" }}` | 1 clean `nutrialiment.in` text link |

Variant A is single-column, uses Arial, and contains no images. Its primary CTA
is a clickable website button; WhatsApp is an inline text link labelled
“Message me on WhatsApp →” with a prefilled consultation message. The configured
From and Reply-To address is `mansi@nutrialiment.in` with the display name `Mansi`.

When `--variant` and `--template` are omitted, both scripts **always pick Variant A**
(`--ab-mode default`). Use `--variant b|c` to preview an inactive variant,
`--ab-mode random|hash` if you ever want rotation again, `--list-variants` to inspect
all three, or `--template <path>` to override with an older file such as
`email-mocks/note-variants/style-a-warm-letter.html` or `email_template.html`.

For the one-recipient test, `send_test.py` renders the two Brevo tokens locally so the
message is readable without a contact record:

- `{{ contact.FIRSTNAME|default:"there" }}` → the `--first-name` value or `there`
- `{{ unsubscribe }}` → a `mailto:` unsubscribe link

The source templates keep the original Brevo tokens. Use `--subject` or `--template` to
override the defaults for a preview.

## Sending the A/B/C campaign

`send_campaign.py` uses **Brevo Marketing Campaigns** (`/v3/emailCampaigns`), not the
transactional `/v3/smtp/email` endpoint. It targets one Brevo list and keeps the
`contact.FIRSTNAME` and `unsubscribe` tokens intact for Brevo to resolve per recipient.

```bash
python3 send_campaign.py --list-variants          # read-only: inspect A/B/C variants & subjects
python3 send_campaign.py --list-lists             # read-only: see list IDs + subscriber counts
python3 send_campaign.py --dry-run                # defaults to Variant A; no external change
python3 send_campaign.py --dry-run --variant b    # pin Variant B
python3 send_campaign.py --dry-run --ab-mode hash --ab-key list-2
python3 send_campaign.py --create-draft --list-id 2   # creates a DRAFT in Brevo, does not send
python3 send_campaign.py --send-now <CAMPAIGN_ID> --confirm-send   # real send, only after review
```

`--send-now` refuses to run without `--confirm-send`. The normal flow is: create the
draft, review it in **Brevo → Campaigns**, confirm the recipient list, then send from
Brevo or use the guarded command. As of 27 Dec 2026 the Brevo account has one list,
**Your first list** (ID 2), with **0 subscribers** — add opted-in contacts before any
send. Do not use `send_test.py` for bulk/list sending.

### Inline HTML vs a saved Brevo template

Both preserve the design; the difference is workflow:

- **Inline `htmlContent` through `/v3/emailCampaigns`** (what `send_campaign.py` does):
  reproducible from Git, easy to diff, regenerated by `email-mocks/build.py`, and still
  a proper Marketing campaign with list membership and Brevo unsubscribe handling.
  Copy changes require a developer/edit to the build source.
- **Save the HTML as a Brevo template with `{{ contact.FIRSTNAME|default:"there" }}`
  and `{{ unsubscribe }}` variables**, then create the campaign from `templateId`:
  nicer for editing and previewing in Brevo outside code, but it creates a second copy
  of the HTML that can drift from Git, and Brevo's HTML editor can normalise markup.

**Recommended for the 30k campaign:** keep `email-mocks/build.py` + the Style A HTML as
the source of truth, publish that generated HTML to a Brevo template (manual HTML-editor
paste or API), use **contact variables** there, and create the Marketing campaign from
the template. That is better for a non-developer editing copy and for consistent
campaign handling. For this early phase, the inline `htmlContent` script is simpler and
still valid; just pick one source of truth and test the merge tokens with a seed email.

## What happens after it passes

1. Confirm the test arrived in the inbox (not spam), and check the sender/domain authentication in Brevo.
2. Agree on the sender domain and the real list source.
3. Load and clean the 30k list in **Phase 1**, then run the 301-recipient campaign test.
4. Build the daily worker, ledger, webhook receiver, and dashboard in that order.

## Current files

| File | Purpose |
|---|---|
| `contacts.xlsx` | One-row contact template, instructions, and an empty send log |
| `ab_variants.py` | Shared variant registry and selector (defaults to Variant A; optional `random`/`hash`) |
| `send_test.py` | Sends one Brevo transactional test email; picks A/B/C by default (`--variant`/`--template` to override) |
| `send_campaign.py` | Creates a Brevo Marketing campaign draft from A/B/C; guarded `--send-now` after review |
| `email-mocks/ab-variants/` | Three minimal, personal Primary-tab A/B/C HTML templates + `qa.py` (generated by `email-mocks/build.py`) |
| `email_template.html` | Older setup-test HTML; kept for `--template email_template.html` |
| `email-mocks/note-variants/style-a-warm-letter.html` | Previous Round 2 Style A source template (preserved unchanged) |
| `.env.example` | Config placeholders; copy to `.env` and fill in |
| `.gitignore` | Keeps `.env`, databases, and caches out of git |

## Open decisions

- Which verified sender address/domain should we use?
- Where did the 30k list come from?
- Is the 30k send marketing content or transactional notifications?
- Is there a deadline? At 300/day, 30k takes 100 days of perfect sends — plan for 110–120.

## Firestore marketing automation (Cloud Run; triggers paused)

`marketing_worker.py` drives the cleaned audience in the `nutrialiment-marketing`
Firestore project, collection `marketing_emails` (18,456 Inactive, non-suspicious
contacts; `consentStatus: Active`). It never uses the transactional email endpoint.

Daily split in Asia/Kolkata, 290/day:

| Slot | Time | Count |
|---:|---|---:|
| 1 | 08:00 | 41 |
| 2 | 08:30 | 41 |
| 3 | 09:00 | 41 |
| 4 | 09:30 | 41 |
| 5 | 10:00 | 42 |
| 6 | 10:30 | 42 |
| 7 | 11:00 | 42 |

Each run picks a random block of `status=pending` + `consentStatus=Active`
contacts, atomically sets them `in_batch` with a `batchId` and `experimentId`,
creates a dedicated Brevo Marketing list + campaign from the approved personal
Variant A template (`email-mocks/ab-variants/variant-a-personal-reply.html`,
2,494 bytes; subject “Quick question, …”), sends with `sendNow`, then marks the contacts `sent` with
`campaignId` + `sentAt`. A deterministic `marketing_email_batches/{experiment}_{date}_{HHMM}`
record is created before the Brevo call; a rerun of that experiment/date/slot
exits without sending. Pre-send failures revert contacts to `pending`; an
uncertain result after `sendNow` is left as `send_uncertain` for manual review.

```bash
python3 -B marketing_worker.py --status             # read-only counts
python3 -B marketing_worker.py --slot 1 --dry-run   # full preflight, no writes, no send
LIVE_ENABLED=true python3 -B marketing_worker.py --slot 1 --live  # REAL send to 41 contacts
LIVE_ENABLED=true python3 -B marketing_worker.py --slot 1 --date 2026-12-31 --live
```

`--live` is additionally gated by `LIVE_ENABLED=true` (a global kill-switch).
With it unset, `--live` exits with code 2 before touching Firestore or Brevo;
`--status` and `--dry-run` keep working.

Firestore credentials come from `NUTRIALIMENT_FIREBASE_CREDENTIALS`, a local
`firestore.json`, or the downloaded `nutrialiment-marketing-...json`. Shared
sender/key config stays in `.env`. The `--dry-run` preflight checks the slot
plan, random selection, email syntax, `firstName`, consent, template tokens,
Brevo key, verified sender, authenticated domain and list folder. It performs
**no Firestore writes, no list/campaign creation, and no email send**.

The worker is containerized (`Dockerfile`) and deployed to Google Cloud as one
Cloud Run job (`marketing-worker`, `asia-south1`). Seven Cloud Scheduler jobs
override its args to `--slot N --live` at the times above, in timezone
`Asia/Kolkata`. They are all **PAUSED**, and the job has `LIVE_ENABLED=false`.

The deployed preflight was initially blocked by Brevo's authorized-IP setting.
Cloud Run's default IPv6 egress is not static: the observed `/64` changed from
`2600:1900:0:3905::/64` on 30 Dec to `2600:1900:0:3902::/64` on 31 Dec. Rather
than add VPC + Cloud NAT (about $36/month), the account owner disabled Brevo's
unknown-IP blocking on 31 Dec. The deployed dry-run then passed all checks.

Both safety gates remain closed while a test restricted to Ivjot's own
address(es) is arranged. The deployment, verification, activation and rollback
commands are in [cloud-run/README.md](cloud-run/README.md).
