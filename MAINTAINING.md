# Maintaining an OpenBot app release

Home Assistant installs the contents of **main**. Merging a version change is the publication step. GitHub tags and Releases are optional. No binary image is republished by this repository.

## One-time setup

- Keep GitHub Actions and Issues enabled. In **Settings → Actions → General → Workflow permissions**, allow GitHub Actions to create pull requests if repository policy permits. No personal token is required. The updater never approves or merges its own PR.
- Watch Actions failures and Issues. If PR creation is unavailable, use the published update branch to open the PR yourself. Do not expand repository permissions to bypass an organization policy.
- Confirm **Review upstream release** is active after a long quiet period. [GitHub pauses public schedules after 60 days without repository activity](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule). Re-enable it in Actions and select **Run workflow** on main.

## Upstream release

The scheduled job runs at minute 17 every six hours UTC. GitHub may delay runs. You can also run it manually from main. The job compares the latest stable GitHub release with the Dockerfile and app configuration. A release must have a plain vX.Y.Z tag.

1. If a PR already exists for the candidate, including a deliberately closed one, the job skips it. Reopen a closed PR to reconsider it.
2. Changes to Compose, the Dockerfile, seccomp, container entrypoint, CLI or license stop automatic staging. Read the linked run and review the diff before changing the wrapper. An unchanged CLI does not guarantee a stable protocol.
3. Both native runners must build the new tag, verify the upstream version label and pass the server, Ingress, restart, backup and recovery tests. The release can precede its images. Wait for the next run when a tag is missing.
4. The write job stages the same version on a clean checkout. It refuses to overwrite a different existing branch. If PR creation fails after pushing, the next run reuses an identical branch. A failed workflow attempts to open one tracking issue per version or release-check failure. Close it once resolved.
5. Review the upstream migration and license notes, the full diff and the linked run. Approve any pending GitHub Actions runs on a trusted generated PR. Bring stale branches up to date and retest. Merge only the intended candidate, then close superseded PRs.

## Manual or wrapper-only release

Start a branch from current main. For an upstream change run `bash tests/bump.sh X.Y.Z` with the newer numeric version. Review all files listed in scripts/release.py. For changed seccomp rules, inspect the full policy, verify the supported operators and capabilities in start.py and update the SHA-256 in the Dockerfile only after review. Keep AppArmor, the unprivileged user, no-new-privileges and the Chromium sandbox.

For a wrapper-only change increment the suffix in openbot/config.yaml, keep the same upstream pin and prepend a matching heading in openbot/CHANGELOG.md. A documentation-only change outside the app needs no version bump. Never reuse a published version.

## Release verification

Run `python3 tests/release_test.py` and `bash tests/propose_test.sh` for offline updater checks. On an isolated Linux Docker host with bash, curl, Python 3, PyYAML and libseccomp, run `bash tests/smoke.sh`. Reserve the container name ha-openbot-test, network openbot-ci and subnet 172.30.32.0/24. **Never run that suite on a Home Assistant host.** It creates temporary containers and volumes and removes them on exit. The AMD64 workflow also runs Chromium with a simulated account.

Before declaring stable support for an architecture, use a disposable Home Assistant OS installation and account. Record hardware, HA OS, Supervisor and app versions. Check installation, sign-in, a provider turn, restart and an upgrade from the previous release. Create an encrypted HA backup, stop the original and restore into a separate test environment. Confirm the same conversation and provider are usable. Never run two copies with the same identity. Never restore over a live household system to test a release.

## Incident response

If a published update fails, warn users on the issue tracker, stop promoting it and ship a corrected higher revision. Reverting a config version cannot reverse database migrations. Restore only complete pre-upgrade data with a compatible build. Keep credentials, account names, Ingress tokens and real backup archives out of GitHub.
