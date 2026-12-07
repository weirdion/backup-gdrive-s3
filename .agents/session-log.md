# Session log

Live state. Newest first — read the top first, write the top last. When a later session
proves an entry wrong, mark it superseded rather than deleting it.

Settled choices go to [decisions.md](decisions.md); deferred work to [backlog.md](backlog.md);
things awaiting a real run to [needs-verification.md](needs-verification.md).

---

## 2026-12-07 — First scheduled run read

- **Job 18676694472** (schedule, 2026-12-05, started 10:48 UTC rather than 10:15: GitLab's
  schedule lag): green; 2 copied, 0 deleted, 871 checked, no errors, token saved. Artifact
  members-only (signed out 403/404). **0 duplicates**: backlog item closed.
- Still logs the shared client_id notice; that move is next.
- **Open for the operator:** bucket writes and the secret's date (needs-verification).

## 2026-12-04 (midday) — Paused before the client_id move

- **Done since the entry below:** first real sync (job 18649385108); schedule 4603311 created
  (Build → Pipeline schedules; README now says schedules live there, not in the YAML); operator
  fixed the 3 Drive duplicates.
- **Open for the operator:** confirm in the AWS console that the test file reached
  `Documents/unsorted/` and the secret changed ~13:09 UTC (needs-verification).
- **Next when resumed:** the client_id move (backlog, top): operator works through rclone's
  guide; decide CI variables (recommended) vs inside the secret; agent prepares `setup` on a
  branch. On 2026-12-05 after 10:15 UTC: read the first scheduled run (rclone result, 0
  duplicates, artifact) and tick step 8 items. Then steps 6–8.

## 2026-12-04 (later) — First dry run failed on rclone's AWS region

- **Job 18648357367** (web, `DRY_RUN=true`): `setup` worked (boto3 assumed the role, read the
  secret); rclone failed on every S3 call with "STS: AssumeRoleWithWebIdentity … Missing
  Region", so no sync and no log upload. `clean` in after_script saved the token (guard held).
- **Fix:** `AWS_REGION: us-east-1` on the sync job. Reproduced offline: without it, the same
  endpoint error; with it, rclone moves on to calling STS.
- **Blind spot seen:** when rclone fails before printing stats, the job log says only "No stats
  in the rclone log", and the log upload uses the same credentials, so the cause was visible
  only because the upload failed loudly. Raised with the operator.
- **Schedule:** GitLab schedules can't be declared in `.gitlab-ci.yml` (project setting, UI or
  API). Hold it until a dry run passes: the first Saturday run would be real.
- **Operator decisions:** full log as a members-only job artifact (30 days), not S3; that also
  closes the blind spot above. `--max-delete` yes, number after the dry run. Job stays `check`.
- **Dry runs passed:** job 18648848123 (0 copies, 0 deletes, 871 match) and, after the operator
  added one file and deleted one Sheet, job 18649082317 (exactly those two). Artifact
  members-only (signed out: 403/404). Every stand-in item in needs-verification is now real
  except the token keys.
- **`--max-delete 50`** added (operator's number). Tested offline on v1.76.0: over the limit it
  deletes up to 50, then exits 7; copies still land.
- **New, urgent:** rclone warns its shared Drive client_id is being retired during 2026. Backlog
  item at the top; needs the operator in Google Cloud.
- **First real sync passed:** job 18649385108 (web): 1 copied, 1 deleted, 871 match, no errors,
  token saved. First backup since 2026-11-27. Bucket object and secret date are the operator's
  to confirm (the agent's AWS access doesn't reach this account).
- **Step 5 done:** schedule 4603311 created by the agent with `glab` at the operator's OK,
  `15 10 * * 6` UTC on `main`; first run 2026-12-05 10:15 UTC.
- **Found:** 3 Drive files skipped every run as same-name duplicates (backlog).
- **Next:** check the 2026-12-05 scheduled run; the client_id move; then steps 6–8.

## 2026-12-04 — Paused, waiting on the operator (steps 5 and the dry run)

- **Where things stand:** step 4 is on GitLab `main`. First pipeline (3151781284, push) green,
  and the logs show the work: `check` ran ruff, mypy and 14 tests on Python 3.14.10;
  `verify-rclone` matched the v1.76.0 checksum. Signed out, that job's log is refused
  (API 401, web page 404, raw log 403).
- **No backup has run since 2026-11-27.** The sync job has never run against real AWS or Drive.
- **Waiting on the operator:**
  1. Step 5: pipeline schedule on `main`, `15 10 * * 6`, UTC.
  2. A manual run with `DRY_RUN=true`.
- **Then, together:** read the dry run's counts in the job log (few transfers; deletions only for
  files really removed from Drive; anything large → read `sync-logs/<job id>.log` before a real
  run) and tick the items in needs-verification. Then the first real run, then steps 6–8.
- **Open for the operator to confirm** (decisions.md, 2026-12-04): full rclone log to the bucket
  rather than a job artifact; `--max-delete` once the dry run shows a normal week (backlog).
- **Working agreement:** the operator's tool approver rejects long chained shell commands. Write
  multi-step logic to a script in the scratchpad and run it with one short command.

## 2026-12-04 — Step 4: GitLab CI (`9dc4c4c`)

- **Built:** `.gitlab-ci.yml` (`check` = lint + mypy + tests on MRs and main; `verify-rclone`
  when the CI pins change; `sync` on schedule/web on `main` only, `id_tokens` aud
  `https://gitlab.com`, `resource_group: sync`), `ci/install-rclone.sh`, `ci/rclone-summary.sh`,
  `renovate.json` (runner template + rclone manager; Python packages grouped; `.python-version`
  left to humans). `.github/` removed; README rewritten for GitLab; code reads `AWS_SECRET_ARN`.
- **Pins:** uv image `0.13.9-python3.14-trixie` by digest (uv released 2026-11-17); rclone
  v1.76.0 (2026-11-06), SHA256 taken from its `SHA256SUMS` after checking the PGP signature
  (key `FBF737EC…54FA`) and re-hashing the zip.
- **Caught before commit:**
  - rclone reads every `RCLONE_<NAME>` env var as a flag; `RCLONE_VERSION` would have made every
    rclone call `--version`. Pins are `PINNED_RCLONE_*`; the log path is `SYNC_LOG`.
  - `GDrive: ` in a plain YAML script line parsed as a mapping (GitLab lint). Quoted.
  - `after_script` may run in a fresh container; token file, rclone binary and log moved from
    `/tmp` and `/usr/local/bin` to `$CI_PROJECT_DIR/.ci-run/` (gitignored).
- **Verified offline** in the pinned image: script and after_script in separate containers sharing
  only the project dir, for dry-run, real, rclone-fails and setup-fails. Correct in all four:
  dry run leaves `Documents/` alone; counts only in the job log; log saved to `sync-logs/`;
  token saved in script on success, from after_script on failure. AWS, Drive and `make run`
  were stand-ins — see needs-verification.
- **Decisions taken here, flagged to the operator:** full rclone log to `sync-logs/<job id>.log`
  in the bucket rather than a job artifact (keeps file names out of GitLab entirely); job named
  `check` (runs tests too) rather than `lint`.
- **Next:** push; confirm the first `main` pipeline (`check`, `verify-rclone`) is green; then
  step 5 (schedule) and the first manual run with `DRY_RUN=true`.

## 2026-12-03 (modernization) — ruff, 3.14, config rework, typed secrets, mypy

Agreed scope and order with the operator; each is one commit, tested, lint and mypy clean.
New dev tools were added with `--exclude-newer 2026-11-19` (the steer's two-week age rule),
then relocked without it so the date doesn't hold back Renovate.

- `44255ff` ruff replaces black + isort.
- `2326631` Python 3.12 → 3.14 (`requires-python`, `.python-version`).
- `b5d3b5c` `rclone_config.py` rewritten: the token passes through unchanged (closes the
  `expires_in` risk from the entry below; a round-trip test carries an unknown field); config
  merged generically so local overrides and rclone-added keys survive; interpolation off.
  Output matches the old code's apart from `env_auth = true` (was `True`) and key order.
- `3c5d981` `secret_manager.py`: typed client, `get_drive_token` / `save_drive_token`, errors
  carry a note. **Stays on `UpdateSecret`:** the role doesn't grant `PutSecretValue`; a test
  fails if that changes.
- `0f8d436` mypy in `lint-ci`; it caught a non-object secret passing unchecked.
  `src/__init__.py` removed.
- 14 tests; mutation checks (interpolation on, refresh-token check off, defaults winning,
  `put_secret_value`) each fail at least one.
- **Next:** step 4. Carry into it: the code still reads `SECRET_NAME` (variable is
  `AWS_SECRET_ARN`); the README's broken Glacier IR link; the dry-run switch for the first run.

## 2026-12-03 (later) — Steps 1–2 done; uv; token guard

- **Step 1 done:** operator merged !108 (GitLab `main` now contains GitHub `main`) and allowed
  maintainers to push to `main`; the agent setup is pushed.
- **Step 2 done:** CI variables `AWS_ROLE_ARN`, `AWS_SECRET_ARN`, `S3_BUCKET_NAME` are set,
  protected, masked, hidden and raw (checked by key and flags only). Note: the code still reads
  `SECRET_NAME`; step 4 reconciles the name.
- **Poetry → uv** (`a2f30a4`): same Python floor, same 20 locked versions as `poetry.lock`
  (compared package by package). `make install`, `lint-ci`, `run` and
  `uv sync --locked --no-dev` all work.
- **Token guard** (`6865cf8`): `clean` exits without saving when the config is missing, the
  token isn't JSON, or there is no refresh token. 4 tests; all fail against the old `clean`.
- **Operator decisions:** the backup gap is small (few new Drive files), so modernizing before
  the first GitLab run is acceptable; **the first GitLab sync is a dry run**.
- **Risk to check on the dry run:** `setup` builds `GDriveToken(**secret)`, which rejects any
  key it doesn't know. A current rclone may write extra token fields (e.g. `expires_in`) that
  the 2024 apt version didn't; once saved, the next `setup` would fail. Not confirmed — look at
  the token keys after the first run.
- **Next:** agree the modernization scope, then step 4 (`.gitlab-ci.yml` on uv, dry-run switch,
  `.github/` removed, `renovate.json`).

## 2026-12-03 — Agent setup; GitLab migration starts here

- **Context:** first agent session in this repo, from agent-manager's initiative brief
  (`backup-gdrive-s3-gitlab_2026_11_27_20_05.md`). No backup has run since 2026-11-27; the
  GitLab sync is the only way back.
- **Done:** fast-forwarded local `main` to GitHub `main` (26 Dependabot commits, only
  `pyproject.toml` and `poetry.lock`). Added this agent directory and a `CLAUDE.md` pointer.
  No `.agents/local/`: nothing needs it yet; it gets created on first need.
- **Found, to fix before the GitLab sync runs:** if `setup` fails before writing
  `.rclone.conf`, `clean` loads the default empty token and overwrites the stored one
  (`src/main.py` `clean()`, `src/rclone_config.py` defaults). In GitLab this save goes in
  `after_script`, which runs on failure, so a failed first run could wipe the only token.
  Plan: a guard in `clean`, as its own commit ahead of the CI commit.
- **Lint is fine on black 26:** `black --check` and `isort --check` pass on `main` with the
  locked versions (26.5.1, 8.0.1). Local Poetry is broken (its pipx venv lost its Python), so
  this ran in a throwaway venv.
- **Step 1:** GitHub side needed nothing (no open PRs; Dependabot security updates and
  vulnerability alerts already off). GitLab's stale `dependabot/*` branches deleted. A direct
  push to `main` is refused (protected, push: no one) and MRs were disabled; the operator
  enabled MRs (members only), and GitHub `main` goes in through MR !108 for the operator to
  merge.
- **Step 2, partly done:** CI/CD and MRs are members only (operator); `public_jobs` turned off
  (agent, at the operator's request). Signed out: the API returns 403 for pipelines and MRs and
  401 for jobs; the web pipelines page returns 404. **Still open:** the three protected,
  masked variables (none set yet), and a signed-out check against a real job log at step 8.
- **Next:** operator merges !108 and sets the variables; then this scaffold goes in by MR, then
  the token guard in `clean`, then step 4.
