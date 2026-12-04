# Backlog

Deferred work. Each entry: what it is, why it is parked, and what would pull it forward.
If it is not here and is not in flight, it does not exist.

---

## Deletions in Drive are deleted from the backup

**What:** `rclone sync` makes the bucket match Drive, and the role can delete objects. A file
deleted in Drive, by accident or by ransomware, is gone from the backup on the next weekly run.
Options: bucket versioning with a lifecycle rule for old versions, Object Lock, or
`rclone copy` / `--backup-dir` instead of a plain sync.

**Why parked:** behind the GitLab migration. The bucket's current versioning settings aren't
visible from this repo, and any change to the bucket or role belongs to `cloud-infra-foundation`.

**Pull forward:** once the GitLab sync is verified, or sooner if anything is lost from Drive.
