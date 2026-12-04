# Backlog

Deferred work. Each entry: what it is, why it is parked, and what would pull it forward.
If it is not here and is not in flight, it does not exist.

---

## Drive: move off rclone's shared OAuth client_id — urgent

**What:** rclone 1.76 logs "This remote uses rclone's shared Google Drive client_id, which is
being retired and will stop working during 2026" (job 18649082317). The stored token was issued
to that client, so when Google turns it off, the token can't refresh and every backup stops.
Fix: the operator creates a Google Cloud OAuth client (Desktop app, Drive API on, consent screen
**published to Production**: in Testing, refresh tokens expire after 7 days), authorises a new
`drive.readonly` token with it, and the job passes the client ID and secret to rclone.
Open choice: client ID and secret as protected CI variables or inside the Secrets Manager secret
(changes the secret's shape and the token round-trip).

Guide: https://rclone.org/drive/#making-your-own-client-id (the operator found it more involved
than the summary above; follow the guide, not this list). No hosted endpoint is needed: a Desktop
app client returns to `127.0.0.1` on the machine running `rclone config`. Cutover: new token into
the secret and client ID/secret into CI in one window between Saturday runs, then a dry run;
Secrets Manager's previous version is the rollback. Agent can prepare the `setup` change on a
branch (CI-variables option) once the operator picks where the client ID/secret live.

**Why parked:** needs the operator in Google Cloud; picked up later on 2026-12-04.

**Pull forward:** right after the first real sync. It's December, so "during 2026" is now.

## Three Drive files are skipped as duplicates

**What:** every run logs "Duplicate object found in source - ignoring" for 3 files: Drive allows
two files with the same name in one folder, S3 doesn't, so rclone backs up one and skips the
other. Fix in Drive: the operator renames or removes the copies (the scope is read-only, so
`rclone dedupe` can't do it from here). Paths are in any sync job's log artifact.

**Status:** operator fixed the copies in Drive (2026-12-04). Close this entry once the next
run's artifact shows 0 duplicates.

## Deletions in Drive are deleted from the backup

**What:** `rclone sync` makes the bucket match Drive, and the role can delete objects. A file
deleted in Drive, by accident or by ransomware, is gone from the backup on the next weekly run.
Options: bucket versioning with a lifecycle rule for old versions, Object Lock, or
`rclone copy` / `--backup-dir` instead of a plain sync.

**Why parked:** behind the GitLab migration. The bucket's current versioning settings aren't
visible from this repo, and any change to the bucket or role belongs to `cloud-infra-foundation`.

**Pull forward:** once the GitLab sync is verified, or sooner if anything is lost from Drive.
