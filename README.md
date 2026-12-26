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

`email_template.html` is the test email body. You can edit it before sending; it supports `{{recipient_email}}` and `{{test_time}}` placeholders.

## What happens after it passes

1. Confirm the test arrived in the inbox (not spam), and check the sender/domain authentication in Brevo.
2. Agree on the sender domain and the real list source.
3. Load and clean the 30k list in **Phase 1**, then run the 301-recipient campaign test.
4. Build the daily worker, ledger, webhook receiver, and dashboard in that order.

## Current files

| File | Purpose |
|---|---|
| `contacts.xlsx` | One-row contact template, instructions, and an empty send log |
| `send_test.py` | Sends one Brevo transactional test email to the configured recipient |
| `email_template.html` | Editable HTML body for the test email |
| `.env.example` | Config placeholders; copy to `.env` and fill in |
| `.gitignore` | Keeps `.env`, databases, and caches out of git |

## Open decisions

- Which verified sender address/domain should we use?
- Where did the 30k list come from?
- Is the 30k send marketing content or transactional notifications?
- Is there a deadline? At 300/day, 30k takes 100 days of perfect sends — plan for 110–120.
