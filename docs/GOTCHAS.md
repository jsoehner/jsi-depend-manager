# Gotchas & Troubleshooting

Operational issues encountered while rolling out `jsi-depend-manager` across polyglot GitHub fleets, with root causes and fixes.

## `multi-ecosystem-group` Requires `patterns`

**Symptom:** Dependabot rejects `.github/dependabot.yml` with:
`The property '#/updates/<N>/patterns' is required when 'multi-ecosystem-group' is set.`

**Cause:** GitHub's Dependabot v2 schema requires a sibling `patterns` array directly under each `updates` entry that sets `multi-ecosystem-group`. Placing `patterns` only inside a nested `groups:` block does not satisfy the schema.

**Fix:** Either add `patterns: ["*"]` directly under the `updates` entry, or use per-ecosystem `schedule:` + `groups:` (the default output of `scripts/detect_ecosystems.py --format yaml`), which batches `minor`/`patch` updates while keeping `major` updates isolated.

## Floating Major Tags Triggering `release.yml`

**Symptom:** Pushing the floating major alias tag `v1` fails `Publish GitHub Release` with:
`[ERROR] Tag 'v1' does not match semantic version pattern vX.Y.Z`

**Cause:** A workflow trigger of `tags: ['v*']` matches both full SemVer tags (`v1.1.0`) and major alias tags (`v1`).

**Fix:** Restrict `release.yml` and `sbom-cbom.yml` tag triggers to `tags: ['v*.*.*']`.

## `NO_CI` Repositories and `github-actions`

**Symptom:** Dependabot fails with `dependency_file_not_found: /action.yml or /.github/workflows/<anything>.yml not found`.

**Cause:** Adding `package-ecosystem: github-actions` to a repository that has neither `.github/workflows/*.yml` nor a root `action.yml`.

**Fix:** Omit `github-actions` from `.github/dependabot.yml` on `NO_CI` repositories until a workflow or action file exists.

## `403` on Dependabot Alerts API

**Symptom:** `detect_ecosystems.py --format alerts` or `evaluate_alerts.py` reports `UNAVAILABLE` for a repository.

**Cause:** Dependabot vulnerability alerts are disabled on the repository, or the token lacks `security-events: read` (workflow) / `security_events` (CLI PAT) scope.

**Fix:**
- In workflows, set `permissions: { security-events: read }` on the `alert-gate` job.
- Locally, run `gh auth refresh -s security_events`.
- Enable alerts via `gh api -X PUT repos/<org>/<repo>/vulnerability-alerts`.

## Semgrep `dependabot-missing-cooldown` (CWE-829)

**Symptom:** Semgrep OSS code scanning flags `.github/dependabot.yml` with `package_managers.dependabot.dependabot-missing-cooldown.dependabot-missing-cooldown` on `github-actions` or on entries with `default-days: 4`.

**Cause:** The Semgrep rule requires **every** `package-ecosystem` entry under `updates:` (including `github-actions`, `docker`, and `terraform`) to declare a `cooldown:` block with integer `default-days >= 7`.

**Fix:** Set `cooldown: { default-days: 7 }` on every `updates` entry (do not use SemVer-specific keys like `semver-major-days` on non-SemVer ecosystems such as `github-actions`, `docker`, or `terraform`). Dependabot automatically bypasses cooldown for security updates. Run `scripts/validate_dependabot_yml.py --strict-warnings .github/dependabot.yml` to verify before merge.
