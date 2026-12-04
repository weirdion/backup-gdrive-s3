# Boot

## Read first

0. **STEER** — read `../agent-steer/INDEX.md` (assumes `agent-steer` is checked out alongside
   this repo; ask for its location if that path is absent), load the spine, and pull
   `ways-of-working/` and `preferences/` only when a hook fires. Everything below states only
   what is **local** to this repo or a deliberate **override**.
1. [session-log.md](session-log.md) — live state. What just happened, what is in flight.
2. [needs-verification.md](needs-verification.md) — what is written but not yet confirmed in a
   real run. **Read this before believing the backup works.**
3. [decisions.md](decisions.md) and [backlog.md](backlog.md) — before starting new work.

Durable context — what this does, how it is set up, what it costs — lives in
[../README.md](../README.md).

## Local — true for this repo

- LOCAL: **The repo is public; the run is not.** No role ARN, bucket name, secret name, account
  ID or Drive file path in any committed file, and none printed to a job log. They live in
  protected, masked CI variables. — *Why:* a public blog post links here, and the old GitHub
  job logs exposed Drive file paths to anyone.
- LOCAL: **The stored Drive token is the only one.** The sync reads it from Secrets Manager and
  writes rclone's refreshed copy back after every run. Never write an empty or default token
  back, and never change that round-trip without a way to recover. — *Why:* overwriting it
  stops every later backup until the operator re-authorises Drive by hand, and there is no
  other backup path.
- LOCAL: **The AWS role trusts only protected `main` and `schedule` or `web` pipelines.** Test
  the sync with the UI's "Run pipeline" or by playing the schedule; an API-triggered run
  (`glab ci run`) is refused by AWS. Lint jobs get no AWS credentials. — *Why:* the trust is
  defined in `cloud-infra-foundation`, not here; it is narrowed to what the backup needs.
- LOCAL: **A green job is not a backup.** The sync is verified by rclone's own result, new writes
  in the bucket, and the secret's last-changed date moving. — *Why:* the token save runs even
  when the sync fails, so the job can look fine while nothing was copied.
- LOCAL: Toolchain is uv + `make` (`make install`, `make lint`, `make lint-ci`, `make test`,
  `make run ARGS=...`). ruff formats and lints at line length 100; mypy runs in `lint-ci`.
  Python 3.14.
