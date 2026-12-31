# NutriAliment email campaign

Brevo email work for **NutriAliment by Mansi**. The production sender is
`Mansi <mansi@nutrialiment.in>`.

## Active production email

The only production template is **Variant A**: a single-column personal note with
one website button and a WhatsApp text link.

| File | Purpose |
|---|---|
| `email-mocks/variant-a.html` | Active HTML email, 2,292 bytes |
| `email-mocks/variant-a.txt` | Plain-text companion, 892 bytes |
| `email-mocks/build.py` | Source of truth for both files |
| `email-mocks/qa.py` | Static QA for both files |
| `email-mocks/previews/` | Desktop and mobile preview images |

Subject: `Quick question, {{ contact.FIRSTNAME|default:"there" }}`

The HTML keeps the Brevo `{{ contact.FIRSTNAME|default:"there" }}` and
`{{ unsubscribe }}` tokens. It has no images, tables, scripts, `<style>` blocks,
or UTM links. Change `email-mocks/build.py`, then regenerate; do not hand-edit the
two generated files:

```bash
python3 email-mocks/build.py
/Users/mansi/.dsh/dsh-runtimes/dsh-primary-runtime/dependencies/python/bin/python3 email-mocks/qa.py
```

The bundled Python has the `lxml` dependency used by QA. Static QA does not replace
seed-testing in Gmail, Outlook, and Apple Mail before a real campaign.

## One-recipient test

`send_test.py` sends one transactional test through Brevo and defaults to the active
Variant A HTML. Copy `.env.example` to `.env` and fill in the Brevo API key and
verified sender before sending.

```bash
python3 send_test.py --dry-run
python3 send_test.py --to ivjot.dev@gmail.com --first-name Ivjot --dry-run
python3 send_test.py --to ivjot.dev@gmail.com --first-name Ivjot
python3 send_test.py --plain-text --dry-run
```

A normal run sends a real email and consumes one daily send from the free plan. Only
run it when the user explicitly asks for a live test. `--plain-text` uses the
text/plain companion, `--template` accepts a custom HTML file, and `--subject`
overrides the subject. For the test send only, the script renders the first-name and
unsubscribe tokens locally; the source templates keep the real Brevo tokens.

Never use the transactional endpoint for bulk marketing. The real campaign must be a
Brevo **Marketing** campaign.

## Manual Marketing campaign

`send_campaign.py` creates a Brevo Marketing campaign draft from the active Variant A
email. It keeps the Brevo merge tokens intact and never sends without explicit
confirmation.

```bash
python3 send_campaign.py --list-lists
python3 send_campaign.py --dry-run
python3 send_campaign.py --create-draft --list-id 2
python3 send_campaign.py --send-now <CAMPAIGN_ID> --confirm-send
```

`--create-draft` creates a draft only. Review it in **Brevo → Campaigns** before
using `--send-now`; that command needs `--confirm-send` and is a real external send.
`--template`, `--subject`, and `--name` allow an explicit custom campaign.

## Firestore audience and Cloud Run worker

`marketing_worker.py` sends the active Variant A template as Brevo Marketing
campaigns to the `nutrialiment-marketing` Firestore audience. On 2026-12-31 the
audience had 18,456 `pending` contacts plus seven first-slot `launch_scheduled`
contacts, all with `consentStatus: Active`.

Daily plan in Asia/Kolkata is **91/day** — 13 contacts at each of
08:00, 08:30, 09:00, 09:30, 10:00, 10:30, and 11:00. Slot 1 includes the
`launch_scheduled` contacts (key `slot-1`), then fills the rest from the random
pending pool. Batches are recorded in `marketing_email_batches` so the same
experiment/date/slot cannot send twice.

```bash
python3 -B marketing_worker.py --status             # read-only counts
python3 -B marketing_worker.py --slot 1 --dry-run   # full preflight, no writes, no send
LIVE_ENABLED=true python3 -B marketing_worker.py --slot 1 --live  # REAL send to 13 contacts
```

`--live` is blocked unless `LIVE_ENABLED=true`. The worker is deployed as the
`marketing-worker` Cloud Run job in `asia-south1`, with seven Cloud Scheduler
triggers. As of 2026-12-31 all triggers are **PAUSED** and the job has
`LIVE_ENABLED=false`: do not enable or trigger a live send without explicit
approval. Deployment, verification, activation, and rollback commands are in
[`cloud-run/README.md`](cloud-run/README.md).

The only cloud deployment is that Cloud Run job and its schedulers. There is no
application server, GitHub Actions workflow, dashboard, or webhook receiver; pushing
to GitHub does not deploy or send anything.

## Sending constraints

1. **Brevo free plan:** 300 sends/day, no rollover. Keep each campaign to ≤300
   recipients and use a separate consumer list for each batch.
2. **Marketing vs transactional:** `send_test.py` is for one-recipient tests only.
   The real campaign must use Brevo Marketing with unsubscribe handling.
3. **Consent:** send only to opted-in contacts. Keep complaint and bounce suppression
   in place.

Gmail Primary-tab placement is not guaranteed by HTML alone; sender reputation,
authentication, recipient engagement, and content all matter.

## Repository files

| Path | Purpose |
|---|---|
| `email_variant.py` | Metadata and paths for the active Variant A template |
| `send_test.py` | One-recipient Brevo transactional test |
| `send_campaign.py` | Guarded Brevo Marketing draft/send path |
| `marketing_worker.py` | Firestore-backed Cloud Run campaign worker |
| `cloud-run/README.md` | Deployment, schedule, verification, and rollback |
| `contacts.xlsx` | One-row contact starter template — do not add real contacts |
| `.env.example` | Required environment variable names |
| `Dockerfile`, `.dockerignore` | Runtime image and its allowlisted source files |
