# Needs verification

Written or configured, awaiting confirmation the agent can't perform on its own: the sync runs
only on GitLab's scheduled or manual pipelines, and the settings are the operator's.
Distinct from [backlog.md](backlog.md), which is work not yet built.

Mark each item `untested` / `partial` / `verified`. When fully confirmed, condense to a
one-line record and keep this list to what is still open.

---

## untested — The GitLab sync works end to end

Definition of done for the migration (agent-manager initiative, step 8). All of:

- [ ] A manually run schedule is green, **and** its log shows rclone finished without errors.
- [ ] The bucket shows new writes from that run.
- [ ] The secret's last-changed date moved (the refreshed token was saved).
- [x] Signed out, the job log is not readable (a request carrying no token). 2026-12-04, on
      `check` job 18635957527: API trace 401, web job page 404, raw log 403. Same visibility
      setting covers the sync job.
- [ ] After the next merge, GitHub `main` equals GitLab `main`.
- [ ] Renovate's dependency dashboard issue appears in the project.

Only after all of these does `cloud-infra-foundation` remove the GitHub role.

## untested — Parts of the sync job only stand-ins have exercised

The job's shell flow was run offline (2026-12-04) with stand-ins for these. The first
`DRY_RUN=true` run confirms them:

- [x] boto3 assumes the role: job 18648357367 (2026-12-04) read the secret in `setup` and
      saved it with `UpdateSecret` in `clean`.
- [ ] rclone assumes the role. Failed in job 18648357367: "Missing Region" on STS (rclone takes
      the STS region only from `AWS_REGION`); fixed by setting it on the job.
- [ ] `make run ARGS=setup` installs runtime deps only (`UV_NO_DEV`, `UV_LOCKED`) and writes a
      config rclone accepts against real Drive and S3.
- [ ] The dry-run counts are plausible: few transfers, deletions only for files really removed
      from Drive. A large number of either means stop and read the job's `rclone-sync.log`
      artifact before a real run.
- [ ] The `rclone-sync.log` artifact is attached to the job and members-only (signed out, its
      download is refused).
- [ ] The saved token's keys after the run (whether rclone 1.76 added fields; the code now
      passes them through either way).
