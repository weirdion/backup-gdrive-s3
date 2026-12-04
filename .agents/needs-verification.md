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
- [ ] Signed out, the job log is not readable (a request carrying no token).
- [ ] After the next merge, GitHub `main` equals GitLab `main`.
- [ ] Renovate's dependency dashboard issue appears in the project.

Only after all of these does `cloud-infra-foundation` remove the GitHub role.
