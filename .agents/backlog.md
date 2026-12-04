# Backlog

Deferred work. Each entry: what it is, why it is parked, and what would pull it forward.
If it is not here and is not in flight, it does not exist.

---

## Cap deletions per run with `--max-delete`

**What:** add `--max-delete N` to the sync, so a run that would delete more than N files stops
deleting and fails. Guards against an empty or wrong Drive listing (bad token, wrong account,
scope change) wiping `Documents/` in one run. Cheaper and narrower than the versioning item below.

**Why parked:** N should come from a normal week, which the first dry run shows. Approach
confirmed by the operator (2026-12-04).

**Pull forward:** after the first `DRY_RUN=true` run's counts are read.

## Deletions in Drive are deleted from the backup

**What:** `rclone sync` makes the bucket match Drive, and the role can delete objects. A file
deleted in Drive, by accident or by ransomware, is gone from the backup on the next weekly run.
Options: bucket versioning with a lifecycle rule for old versions, Object Lock, or
`rclone copy` / `--backup-dir` instead of a plain sync.

**Why parked:** behind the GitLab migration. The bucket's current versioning settings aren't
visible from this repo, and any change to the bucket or role belongs to `cloud-infra-foundation`.

**Pull forward:** once the GitLab sync is verified, or sooner if anything is lost from Drive.
