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
