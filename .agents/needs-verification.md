# Needs verification

Written or configured, awaiting confirmation the agent can't perform on its own: the sync runs
only on GitLab's scheduled or manual pipelines, and the settings are the operator's.
Distinct from [backlog.md](backlog.md), which is work not yet built.

Mark each item `untested` / `partial` / `verified`. When fully confirmed, condense to a
one-line record and keep this list to what is still open.

---

## untested — The GitLab sync works end to end

Definition of done for the migration (agent-manager initiative, step 8). All of:

- [x] A scheduled run is green, **and** its log shows rclone finished without errors. Job
      18676694472 (schedule 4603311, 2026-12-05; started 10:48 UTC, GitLab's schedule lag): 2
      copied (1 new, 1 replaced), 0 deleted, 871 checked, no errors, 0 duplicates, token saved.
      Earlier manual real run: job 18649385108 (web, 2026-12-04).
- [ ] The bucket shows new writes from that run. rclone logged 2 copies on 2026-12-05 (and the
      `unsorted/` test file on 2026-12-04); operator to confirm in the bucket (the agent has no
      AWS access here).
- [ ] The secret's last-changed date moved (the refreshed token was saved). Both runs logged
      "Saved the refreshed Drive token."; operator to confirm in the console that it changed
      ~10:49 UTC on 2026-12-05.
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
- [x] rclone assumes the role: job 18648848123 (dry run, 2026-12-04) listed Drive and the bucket
      with no errors, after `AWS_REGION` was set (job 18648357367 had failed on "Missing Region").
- [x] `make run ARGS=setup` installed 7 runtime packages and wrote a config rclone accepted
      against real Drive and S3 (same job).
- [x] The dry-run counts are plausible. Job 18648848123: 0 to transfer, 0 to delete, 871 match.
      Operator then added a file in `unsorted/` and deleted a Sheet at the root; job 18649082317
      showed exactly 1 copy under `unsorted/` and 1 `.xlsx` delete at the root (checked in the
      artifact without printing names).
- [x] The `rclone-sync.log` artifact is attached (expires 2027-01-03). Signed out: API 403,
      web download and raw 404.
- [ ] The saved token's keys after the run (whether rclone 1.76 added fields; the code now
      passes them through either way).
