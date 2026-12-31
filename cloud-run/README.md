# Cloud Run + Cloud Scheduler runbook

The daily worker is deployed as one Cloud Run job with seven Cloud Scheduler
triggers. This replaces the manual `marketing_worker.py --slot N --live` step;
it does not change the worker's send logic or the 290/day plan.

Deployed on 2026-12-30 in `asia-south1` (Mumbai). **The job and all seven
triggers are currently disabled for live sending** — see [Safety gates](#safety-gates).

## Resources

| Resource | Name |
|---|---|
| Cloud Run job | `marketing-worker` |
| Artifact Registry repo | `marketing-worker` (`asia-south1-docker.pkg.dev/nutrialiment-marketing/marketing-worker`) |
| Current image | `marketing-worker:v20261230-2326` |
| Runtime service account | `marketing-worker-runtime@nutrialiment-marketing.iam.gserviceaccount.com` |
| Firestore service account | `marketing-worker-firestore@nutrialiment-marketing.iam.gserviceaccount.com` |
| Scheduler service account | `marketing-worker-scheduler@nutrialiment-marketing.iam.gserviceaccount.com` |
| Build service account | `marketing-worker-builder@nutrialiment-marketing.iam.gserviceaccount.com` |
| Brevo secret | `marketing-brevo-api-key` |
| Firestore key secret | `marketing-firestore-credentials` |
| Scheduler jobs | `marketing-worker-slot-1` … `marketing-worker-slot-7` |

IAM is deliberately narrow:

- `marketing-worker-firestore` has only `roles/datastore.user`. It replaces the
  broad Firebase Admin SDK service account for this worker. Its JSON key exists
  only in Secret Manager.
- `marketing-worker-runtime` has `roles/secretmanager.secretAccessor` on only
  the two worker secrets. It has no project-wide role.
- `marketing-worker-scheduler` has a custom project role,
  `projects/nutrialiment-marketing/roles/marketingWorkerJobRunner`, on only the
  `marketing-worker` job. It contains only `run.jobs.run` and
  `run.jobs.runWithOverrides`; the built-in Cloud Run Invoker role lacks the
  override permission needed for the per-slot args.
- `marketing-worker-builder` has `roles/cloudbuild.builds.builder` for image
  builds only.

Each execution mounts the Firestore JSON at `/secrets/firestore.json` and
injects `BREVO_API_KEY` from Secret Manager. The image itself contains only
the worker source and Variant A/B/C templates.

## Schedule

Cloud Scheduler stores the schedule in `Asia/Kolkata`; Cloud Scheduler converts
it to UTC for execution. Each trigger POSTs to the Cloud Run v2 `jobs:run`
endpoint and overrides only the container args:

| Scheduler job | Cron (Asia/Kolkata) | IST | Contacts | Args override |
|---|---|---|---:|---|
| `marketing-worker-slot-1` | `0 8 * * *` | 08:00 | 41 | `--slot 1 --live` |
| `marketing-worker-slot-2` | `30 8 * * *` | 08:30 | 41 | `--slot 2 --live` |
| `marketing-worker-slot-3` | `0 9 * * *` | 09:00 | 41 | `--slot 3 --live` |
| `marketing-worker-slot-4` | `30 9 * * *` | 09:30 | 41 | `--slot 4 --live` |
| `marketing-worker-slot-5` | `0 10 * * *` | 10:00 | 42 | `--slot 5 --live` |
| `marketing-worker-slot-6` | `30 10 * * *` | 10:30 | 42 | `--slot 6 --live` |
| `marketing-worker-slot-7` | `0 11 * * *` | 11:00 | 42 | `--slot 7 --live` |

The job's own default args are `--status`. The scheduler override is the only
thing that supplies `--live`. The endpoint is:

`https://run.googleapis.com/v2/projects/nutrialiment-marketing/locations/asia-south1/jobs/marketing-worker:run`

Trigger bodies have this shape (slot 1 shown):

```json
{"overrides":{"containerOverrides":[{"args":["--slot","1","--live"]}]}}
```

## Safety gates

1. **Code kill-switch.** `--live` is refused unless `LIVE_ENABLED=true` is set
   in the job's environment. With the switch off, the worker exits with code 2
   before loading credentials or making any Firestore/Brevo call. The deployed
   job currently has `LIVE_ENABLED=false`.
2. **Paused triggers.** All seven Cloud Scheduler jobs are `PAUSED`.
3. **Idempotency.** The worker still creates the deterministic
   `marketing_email_batches/{experiment}_{date}_{HHmm}` record and exits if it
   already exists, so a duplicate trigger cannot send the same slot twice.

Do not change both gates in the same step. First resolve the Brevo egress
blocker below and run a manual preflight; enable only after explicit approval.

## Brevo egress blocker (unresolved)

Brevo has “block unknown IP addresses” enabled for this account. The deployed
Cloud Run preflight reaches Firestore successfully but Brevo returns HTTP 401
because Cloud Run's egress address is not authorized. Cloud Run's default IPv6
egress is **not static**:

- 2026-12-30 executions came from `2600:1900:0:3905::/64`.
- After that range was allowlisted, the 2026-12-31 preflight came from
  `2600:1900:0:3902::/64`.

Allowlisting one observed `/64` therefore is not a reliable fix. A stable IPv4
address needs Direct VPC egress with a reserved static external IP and Cloud
NAT; Cloud NAT has a roughly $36/month hourly charge, and this has **not** been
created. Turning off Brevo's unknown-IP block or allowing a very broad IPv6
range would avoid the cost but would weaken the account's API-key protection;
neither was done.

The zero-extra-cost fallback is to run the worker manually from a host whose IP
is already in Brevo's authorized-IP list (for example, the Mac where the
existing local `.env` dry-run passes), not from Cloud Run. The Cloud Scheduler
triggers must remain paused. Before any manual live run, use a test-only
allowlist of Ivjot's own addresses — never the wider pending audience.

## Verify the deployment

```bash
export PROJECT=nutrialiment-marketing REGION=asia-south1 JOB=marketing-worker

# What the job/templates are configured to do (safe, read-only).
gcloud run jobs describe "$JOB" --region="$REGION" \
  --format='yaml(spec.template.spec.template.spec.containers[0].image,spec.template.spec.template.spec.containers[0].args,spec.template.spec.template.spec.containers[0].env)'

# Counts from Firestore inside the real container (read-only).
gcloud run jobs execute "$JOB" --region="$REGION" --args='--status' --wait

# Full preflight with current secrets (read-only; no Firestore writes, no Brevo list/campaign, no send).
gcloud run jobs execute "$JOB" --region="$REGION" --args='--slot=1,--dry-run' --wait

# Confirm the live gate is closed (expected exit 1 from Cloud Run because the worker exits 2).
gcloud run jobs execute "$JOB" --region="$REGION" --args='--slot=1,--live' --wait

# Recent worker output.
gcloud logging read \
  'resource.type="cloud_run_job" AND resource.labels.job_name="marketing-worker"' \
  --limit=50 --freshness=1d --format='value(timestamp,severity,textPayload)'

# Scheduler state should show PAUSED for all seven.
gcloud scheduler jobs list --location="$REGION" \
  --format='table(name.basename(),schedule,timeZone,state)'
```

## Enable after approval

```bash
export PROJECT=nutrialiment-marketing REGION=asia-south1

# 1. Open the kill-switch (future executions only).
gcloud run jobs update marketing-worker --region="$REGION" \
  --update-env-vars=LIVE_ENABLED=true

# 2. Unpause the seven triggers.
for i in 1 2 3 4 5 6 7; do
  gcloud scheduler jobs resume "marketing-worker-slot-$i" --location="$REGION"
done
```

The next scheduled slot will then send real email to real recipients: 290/day
at 08:00, 08:30, 09:00, 09:30, 10:00, 10:30, and 11:00 IST.

For a manual live run after enabling, use
`gcloud scheduler jobs run marketing-worker-slot-1 --location=asia-south1`.
Do not also manually run the same slot/date with
`gcloud run jobs execute --args=...`; the batch guard is the final safety net,
not a reason to duplicate a live trigger. All manual sends still need explicit
approval.

## Stop / rollback

Pause first so no new executions start, then close the kill-switch:

```bash
export PROJECT=nutrialiment-marketing REGION=asia-south1
for i in 1 2 3 4 5 6 7; do
  gcloud scheduler jobs pause "marketing-worker-slot-$i" --location="$REGION"
done
gcloud run jobs update marketing-worker --region="$REGION" \
  --update-env-vars=LIVE_ENABLED=false
```

An execution already in `sendNow`/`send_uncertain` must be checked in Brevo and
Firestore; do not rerun it blindly. The worker leaves those contacts
`in_batch` / `send_uncertain` for manual review by design.

## Rebuild and redeploy

The image was built from a clean staging copy containing only `Dockerfile`, the
four Python files, and the three approved Variant HTML files — never `.env`,
the service-account JSON, or the rest of the working tree.

```bash
export PROJECT=nutrialiment-marketing REGION=asia-south1
TAG="v$(date -u +%Y%m%d-%H%M)"
IMAGE="asia-south1-docker.pkg.dev/$PROJECT/marketing-worker/marketing-worker:$TAG"

# Build the image with the narrow builder account.
gcloud builds submit .deploy-tools/build-context \
  --region="$REGION" \
  --service-account="projects/$PROJECT/serviceAccounts/marketing-worker-builder@$PROJECT.iam.gserviceaccount.com" \
  --tag="$IMAGE" --timeout=20m

# Point the existing job at the new image. Env, secrets, service account and args stay in place.
gcloud run jobs update marketing-worker --region="$REGION" --image="$IMAGE"
```

Update the image tag in the table above after a redeploy. To rotate a credential,
add a new Secret Manager version (`gcloud secrets versions add ...`) and update
the job's secret reference from `:latest` to the pinned version when stability
is preferred.

## Operational notes

- Cloud Scheduler's retry settings apply to delivery of the `jobs:run` HTTP
  request. They do not retry a job that Cloud Run accepted and then failed. The
  Cloud Run job has `maxRetries: 2` for task-level retries; Firestore batch
  records stop a retry from re-sending a completed or uncertain batch.
- Logs are in Cloud Logging under `resource.type="cloud_run_job"` and
  `resource.labels.job_name="marketing-worker"`. No alerting policy is
  configured yet.
- The runtime container runs as UID 10001, with only the Python standard
  library plus `openssl` and CA certificates installed. The Firestore JSON is
  mounted read-only from Secret Manager; the Brevo key is a secret env var.

## Verification record (2026-12-30 UTC)

- Local `marketing_worker.py --status`: 18,456 pending + Active.
- Local slot-1 dry-run: all preflight checks passed.
- Deployed `--status`: succeeded and read 18,456 from Firestore through the
  least-privilege key.
- Deployed slot-1 dry-run: Firestore and template checks passed; Brevo returned
  HTTP 401 because the Cloud Run egress was not in the account's authorized-IP
  list.
- 2026-12-31 re-run after allowlisting the first observed `/64`: Brevo still
  returned HTTP 401, now from `2600:1900:0:3902::/64`. Firestore still showed
  18,456 pending, 0 in_batch, 0 sent, 0 send_uncertain, and 0 batch records.
- Deployed and scheduler-triggered `--live` with `LIVE_ENABLED=false`: each
  execution exited 2 with the `REFUSED` message. No Firestore write or Brevo
  call happened.
- All seven scheduler jobs are PAUSED and the job still has `LIVE_ENABLED=false`.
