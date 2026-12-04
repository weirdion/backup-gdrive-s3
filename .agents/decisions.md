# Decisions

Settled choices about this repo, with date and rationale. Append-only — a decision stands
unless a later dated entry deliberately revisits it. Records *why this and not that*.

Entries dated by when they were made where history shows it; reasons are taken from the
README and commits, not reconstructed.

---

## 2024-05 — rclone does the sync; Python only manages its config and token

**Decision:** rclone copies Google Drive to S3. The Python scripts only build `.rclone.conf`
from the stored token (`setup`) and save the refreshed token afterwards (`clean`).

**Why (README):** rclone already handles both ends; the scripts exist only to get configuration
and access into and out of the run.

## 2024-05 — Read-only Drive scope

**Decision:** The Drive remote uses `drive.readonly`.

**Why (README):** the backup only reads from Drive, so it is never given the ability to change it.

## 2024-05 — S3 Glacier Instant Retrieval as the storage class

**Decision:** Objects are written with `GLACIER_IR` to a private bucket.

**Why (README):** the data is mostly cold storage but may be needed at a moment's notice;
Instant Retrieval keeps storage cheap without a restore delay.

## 2024-05 — The Drive token lives in Secrets Manager and is written back after every run

**Decision:** The token is stored as key-value pairs in Secrets Manager, read at the start of
the run, and the copy rclone refreshed is written back at the end, even when the sync fails.

**Why (README, `191df83`):** rclone refreshes the token during a run; if the new token isn't
saved, the stored one goes stale. The save runs on failure too for the same reason.

## 2026-11 — GitLab is primary; GitHub becomes a read-only push mirror

**Decision:** Move the repo, its CI and the scheduled sync to GitLab, with dependency updates
from Renovate and GitHub kept in sync by a push mirror.

**Why:** decided in agent-manager (D-009, D-018, D-019); the plan and its reasoning are in
agent-manager's initiative `backup-gdrive-s3-gitlab_2026_11_27_20_05.md`. This entry is a
pointer, not a copy.

## 2026-12-03 — Tooling: uv, ruff, mypy, Python 3.14

**Decision:** uv replaces Poetry; ruff replaces black and isort; mypy runs in `lint-ci` (src fully
typed, tests body-checked); Python 3.14 (not 3.15).

**Why:** Poetry was broken locally, and the GitLab CI was about to be written, so its install steps
are written once, on the tool the repo keeps. uv is one pinned binary in the CI image, and
`uv.lock` is Renovate-managed. 3.14 over 3.15: more time in the field, low risk either way.
New dev tools were added with `--exclude-newer` two weeks back, then relocked without it so the
date doesn't hold Renovate back (Renovate's `minimumReleaseAge` carries the age rule).

## 2026-12-04 — The sync job's shape on GitLab

**Decision:** `.gitlab-ci.yml` with `check` (lint, mypy, tests) on merge requests and `main`,
`verify-rclone` when the CI pins change, and `sync` only for `schedule` / `web` pipelines on
`main`. The refreshed token is saved at the end of `script` (so a failed save fails the job) and
from `after_script` when the job didn't succeed. Files `after_script` needs live in
`$CI_PROJECT_DIR/.ci-run/`. The uv image is pinned by digest, rclone by release and SHA256
(checked against its PGP-signed `SHA256SUMS`). `DRY_RUN` defaults to `false`.

**Why:** the brief's constraints (agent-manager initiative, step 4), plus three found in testing:
`after_script` may run in a fresh container that shares only the project dir; rclone reads any
`RCLONE_*` variable as a flag; a failed save in `after_script` would not fail the job.
`DRY_RUN` defaults to `false` because a forgotten schedule variable must not turn every weekly
run into a silent no-op.

**Pending operator confirmation:** the full rclone log (which names Drive files) goes to
`sync-logs/<job id>.log` in the bucket instead of a job artifact, so file names never reach
GitLab. The job log shows counts only.

## 2026-12-04 — Renovate onboarding: what a Renovate branch can reach

**Decision:** onboard onto renovate-runner with its `renovate.json` template (14-day minimum age,
no automerge), plus a custom manager for the rclone pin; Python packages grouped into one merge
request; `.python-version` excluded (Python moves with the image's `python3.X` tag).

**Why it's safe** (renovate-runner `PROJECTS.md` §2): a Renovate branch runs only `check` and
maybe `verify-rclone`, neither of which has an OIDC token or uses AWS. The AWS variables are
protected, so unprotected branches don't get them, and the role's trust accepts only protected
`main` in `schedule` / `web` pipelines, enforced in AWS rather than in the CI file. A Renovate
rclone bump can't update the checksum; `verify-rclone` fails its merge request until a human does.

**Cost:** the runner's minutes are the runner's. Here, about 1 minute of `check` per merge
request; the image is ~1.2 GB, so the pull dominates.

## 2026-12-04 — The full rclone log is a members-only job artifact (revisits the S3 log)

**Decision:** the sync job keeps the full rclone log as an artifact (`when: always`,
`access: developer`, `expire_in: 30 days`) instead of uploading it to `sync-logs/` in the bucket.
The job log still shows counts only. Operator's choice.

**Why:** the first dry run (job 18648357367) failed on AWS credentials, and the S3 upload failed
the same way, so the log that would explain the failure was lost. An artifact needs no AWS
access, is one click to read, and expires on its own. **Trade-off accepted:** Drive file names
now sit on GitLab, readable by project members only.

## 2026-12-04 — Operator confirmations

- `--max-delete` per run: yes; the number comes from the dry run's counts (backlog).
- The lint-and-test job stays named `check`.
