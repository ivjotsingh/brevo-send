# AGENTS.md

Working guide for AI and coding agents in this repository. Read this before
changing, committing, sending, or deploying anything.

Last reviewed: **2026-12-31** (Asia/Kolkata). Re-check mutable facts (branch
tips, credentials, hosting) before relying on them.

## What this repository is

This is the Brevo email work for **NutriAliment by Mansi**. It is not the
website repository and not the client CRM.

- `send_test.py` sends **one transactional test email** through Brevo's API.
  This is Phase 0 only and has a real external side effect.
- `email-mocks/variant-a.html` and `variant-a.txt` are the active production
  email (HTML and plain text). `email-mocks/build.py` generates both and
  `email-mocks/qa.py` checks them.
- `contacts.xlsx` is a tracked one-row starter template. Do not fill it with
  real contact data.
- The Firestore-backed marketing worker exists (`marketing_worker.py`) and is
  deployed as a Cloud Run job with seven paused Cloud Scheduler triggers. It
  covers 18,463 Active consent contacts (18,456 pending + 7 launch-scheduled).
  Dashboard and webhook pieces do not exist yet. Do not imply they do.

The only deployment is the `marketing-worker` Cloud Run job in
`cloud-run/README.md`. There is no application server, GitHub Actions workflow,
or CI deployment. Pushing to GitHub does not publish a site or send an email.

## Get the latest code first

The source of truth is the remote **`main`** branch:

```bash
cd /Users/mansi/Desktop/brevo-send
git status --short --branch
git fetch origin --prune
git switch main
git pull --ff-only origin main
git log -1 --oneline --decorate
```

Rules:

- Always start from the latest `origin/main`; do not reuse an old branch or
  assume local `main` is current.
- For a tiny documentation-only edit, working on synced `main` is fine.
- For any non-trivial or multi-commit change, create a short-lived branch from
  the freshly fetched branch, for example:

  ```bash
  git switch -c agent/update-email origin/main
  ```

- If `main` advances while you work, inspect the new commits. Rebase your
  branch (or reapply your changes on current `main`) and rerun the checks.
  Never force-push `main` or rewrite shared history.
- Preserve work that was already in the tree. Do not delete or overwrite
  unrelated work without explicit approval.
- Do not use `git reset --hard`, `git clean -fd`, or `git checkout -- .` in a
  dirty tree.

## Editing and checks

### Phase 0 test sender

Edit `send_test.py` and/or the active template in `email-mocks/`. Run the safe,
no-send check first:

```bash
python3 -B -c 'from pathlib import Path; compile(Path("send_test.py").read_text(), "send_test.py", "exec")'
python3 send_test.py --dry-run
```

`--dry-run` validates the request and prints the payload without sending or
printing the API key. It should exit 0 on this machine. Do not run the command
without `--dry-run` unless the user explicitly asks you to send a real test
email. A real send consumes one of Brevo's 300 free-plan sends for that day.
`--to` and `--first-name` override the configured test recipient.

Use only the Python standard library in `send_test.py` and the template builder.
The system `/usr/bin/python3` is sufficient for both.

### Active email template

`email-mocks/build.py` is the source of truth for the two generated files:

- `email-mocks/variant-a.html`
- `email-mocks/variant-a.txt`

Do not hand-edit those generated files alone. Change `build.py` and regenerate:

```bash
python3 email-mocks/build.py
```

The system Python does **not** have the `lxml` package required by `qa.py`.
Use the bundled runtime Python, which was verified with lxml 6.1.3:

```bash
/Users/mansi/.dsh/dsh-runtimes/dsh-primary-runtime/dependencies/python/bin/python3 email-mocks/qa.py
```

The active HTML and plain-text companion should both print `PASS` and end with
`Active Variant A HTML and plain text passed static QA.`

`email_variant.py` holds the active template paths, subject, and campaign tag
used by the senders and worker. The preview images in `email-mocks/previews/`
are saved Chrome renders at 700px and 390px. Static QA does not replace the
real-client checks: seed-test Gmail, Outlook, and Apple Mail in light and dark
mode before a real campaign.

## Sending and "deployment"

### Real email sends require explicit approval

- A normal (`--dry-run` omitted) run of `send_test.py` sends a real email.
  Only run it when the user explicitly asks for a live test to the configured
  recipient.
- Never bulk-send marketing through `send_test.py` or the transactional
  endpoint. The real campaign must be a Brevo **Marketing campaign**.
- Never sign up, import contacts, approve a campaign, or send to a list on
  your own initiative.
- Do not use Gmail as the sender address. Use a sender/domain verified in
  Brevo, as described in `README.md`.

### Marketing campaign deployment

For the Firestore audience, the default path is `marketing_worker.py` running
as the `marketing-worker` Cloud Run job. `--live` requires
`LIVE_ENABLED=true`; all seven triggers are PAUSED and the deployment is not
yet cleared to send. The owner disabled Brevo's unknown-IP block on 2026-12-31
so the deployed dry-run now passes; the job still has `LIVE_ENABLED=false`.
Do not resume triggers or set `LIVE_ENABLED=true` without explicit approval.
Deployment, verification, activation, and rollback commands are in
`cloud-run/README.md`.

`send_campaign.py` is the guarded one-off Marketing campaign path; it creates
drafts by default and requires `--confirm-send` for a live send. A manual
Brevo UI campaign is still possible:

1. Copy the active `email-mocks/variant-a.html` into a new Brevo **Marketing**
   campaign's HTML editor.
2. Keep the Brevo first-name merge tag and `{{ unsubscribe }}` intact.
3. Use the configured sender (`mansi@nutrialiment.in`) — it must be verified
   in Brevo — and a test/seed list.
4. Test appearance, links, and unsubscribe behaviour before any real send.

Keep each daily campaign to at most 300 recipients on the free plan. The
content must be opted-in marketing, not a transactional send. Do not invent
an automated "deploy" step or use the transactional endpoint to get around
the marketing rules.

### Hosting and related repositories

- This repo’s only cloud deployment is the `marketing-worker` Cloud Run job plus
  its Cloud Scheduler triggers (see `cloud-run/README.md`). There are no
  `.github/workflows`, Vercel/Netlify/Cloudflare config, or systemd unit. A
  GitHub push does not deploy or send anything.
- The live site's source is the separate repository at
  `/Users/mansi/Desktop/nutrialiment` (remote
  `https://github.com/ivjotsingh/nutrialiment.git`). Its README says it is
  deployed through Cloudflare Pages (`npm run build`, output `dist/`). Work
  there only when the user asks; changes in this repo do not update the site.
- The active email links to pages on `nutrialiment.in`. Verify those URLs if
  the site changes, but do not edit the site as part of an email-only task.
- `/Users/mansi/Desktop/nutriCRM` is a separate app. Its
  `docs/DEPLOY_ORACLE.md` and `docs/DEPLOY_CLOUD_RUN.md` are deployment
  examples containing placeholders such as `YOUR_VM_IP`; they do **not**
  document a live server for this repository. Do not assume its credentials,
  hostnames, or deployment steps apply here.

## Git, GitHub, and SSH access

| Item | Value verified on 2026-12-26 |
| --- | --- |
| Repository path | `/Users/mansi/Desktop/brevo-send` |
| Remote `origin` | `git@github.com:ivjotsingh/brevo-send.git` (SSH) |
| HTTPS URL | `https://github.com/ivjotsingh/brevo-send.git` |
| Default / only remote branch | `main` |
| Private SSH key | `/Users/mansi/.ssh/id_ed25519` |
| Public SSH key | `/Users/mansi/.ssh/id_ed25519.pub` |
| Key comment | `mansi-github-ssh` |
| SSH config file | none at `~/.ssh/config` |
| `known_hosts` | contains GitHub (`github.com`) only |
| `gh` CLI | not installed |

SSH authentication to GitHub was verified as the `ivjotsingh` account:

```bash
ssh -T git@github.com
# Hi ivjotsingh! You've successfully authenticated, but GitHub does not provide shell access.
git ls-remote --symref origin HEAD
# ref: refs/heads/main HEAD
```

The remote is configured to use the verified SSH endpoint. The HTTPS URL has
no stored credentials in this environment, so non-interactive pushes over
HTTPS failed. If the remote is ever changed back to HTTPS, restore SSH with:

```bash
git remote set-url origin git@github.com:ivjotsingh/brevo-send.git
```

Never copy, print, or upload the private key. Do not change global SSH or Git
settings. There is **no SSH deployment server** recorded in this workspace:
`known_hosts` contains only GitHub and the repository has no SSH/server
config. Never guess a host, username, or path; if deployment access is added,
record the verified details here.

### Commit checklist

This working copy has a repo-local identity configured for the consistent
author in the repository history and GitHub owner: `Ivjot Singh
<ivjotofficial@gmail.com>`. Do not change it without permission, and do not
modify global Git config. A fresh clone will not carry this repo-local config:
confirm the human committer and set an identity locally, for example:

```bash
git config user.name "Name"
git config user.email "email@example.com"
```

Before committing:

```bash
git fetch origin --prune
git status --short
git diff
git diff --check
git add AGENTS.md path/to/intended-file   # explicit paths only
git diff --cached
git diff --cached --check
git commit -m "Short, imperative summary"
```

Stage explicit paths; do not sweep in local or temporary files. Never commit:

- `.env` or any API key/token/password;
- private SSH keys or credentials;
- real contact lists/PII, databases, or generated reports;
- temporary screenshots, browser profiles, or deployment scratch files.

`.env` exists locally, is populated enough for the dry run, and is ignored by
Git. Use `.env.example` for documentation. Never print `.env`, dump the
environment, or enable shell tracing while secret-bearing commands run.

There are no pre-commit hooks or CI checks in this repository. Run the checks
in this file yourself. Do not claim a test or send ran if it did not.

Push only when the task calls for it:

```bash
git push origin main                    # when working on main
git push -u origin agent/<short-topic>  # for a topic branch
```

If a push is rejected, fetch and integrate the new `origin/main` work,
re-run the checks, and push again. Never use `git push --force` on `main`.
When a topic branch is ready, bring it up to date with the latest
`origin/main` before merging. Do not present a stale branch as deployed.

## Safety rules for agents

- Do not send email, import contacts, or create/approve a Brevo campaign
  without explicit user approval.
- Do not put 30k contacts or marketing content through the transactional
  endpoint; the free plan allows only 300 sends/day and the real send needs
  Brevo marketing/unsubscribe handling.
- Do not expose secrets or personal data in output, commits, screenshots, or
  logs.
- Do not touch unrelated user changes, other repos, or remote servers without
  being asked.
- Do not invent deployment commands, remote hosts, branch names, or test
  results.
- Finish by reporting what changed, the checks run and their results, and any
  remaining risk or manual step (especially real email/client testing).
