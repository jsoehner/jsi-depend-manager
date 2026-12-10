# Changelog

All notable changes to `jsi-depend-manager` are documented in this file.

## [1.2.2] - 2026-12-10

### Added
- `strict-warnings` input on `action.yml` (`validate` mode) so workflows can fail CI on advisory warnings such as missing `cooldown` or `cooldown.default-days < 7`.

### Changed
- Updated `scripts/install_to_repo.sh` to validate generated `.github/dependabot.yml` files with `--strict-warnings`.
- Updated `README.md` Quick Start examples to pin `v1.2.1` (`6acdbd2da492ee0c96197b2896c90d0fe1cc43a0`) with `strict-warnings: 'true'` and synced `pyproject.toml` version to `1.2.1`.
- Expanded `docs/GOTCHAS.md` to explain why Dependabot does not auto-remediate Semgrep Code Scanning alerts on `.github/dependabot.yml`.

## [1.2.1] - 2026-12-05

### Fixed
- Added `commitlint.config.mjs` (relaxing `header-max-length` to 150 and disabling `body-max-line-length` / `footer-max-line-length`) so Dependabot PR commits with long compare URLs pass `commit-lint.yml`.
- Hardened `mode: auto-merge` in `action.yml` and `.github/workflows/dependabot-auto-merge.yml` so `gh pr review --approve` emits a non-fatal warning instead of aborting `gh pr merge --auto --squash` when *"Allow GitHub Actions to create and approve pull requests"* is disabled.

### Documentation
- Documented `commitlint` Dependabot body-length configuration and Actions PR approval permissions in `docs/GOTCHAS.md`.

## [1.2.0] - 2026-12-05

### Security & Fixed
- Standardized supply-chain `cooldown: { default-days: 7 }` across **all** 21 ecosystems (including `github-actions`, `docker`, `docker-compose`, `terraform`, `helm`, `devcontainers`, and `gitsubmodule`) in `scripts/detect_ecosystems.py`, `.github/dependabot.yml`, and bundled skill templates to resolve Semgrep OSS `dependabot-missing-cooldown` (CWE-829 / OWASP A08:2021) findings.
- Enhanced `scripts/validate_dependabot_yml.py` to warn on any `updates` entry omitting `cooldown` or configuring `cooldown.default-days < 7` (or non-integer values).

### Documentation
- Added hand-drawn visual architecture illustration (`docs/assets/how-it-works.png`), Mermaid workflow diagram, and complete Checks vs. Fixes breakdown (15 checks, 6 automated fixes across 5 modes and 21 ecosystems) to `README.md`.
- Documented Semgrep `dependabot-missing-cooldown` (CWE-829) remediation in `docs/GOTCHAS.md`.

## [1.1.1] - 2026-12-05

### Fixed
- Restricted `release.yml` and `sbom-cbom.yml` tag triggers from `v*` to `v*.*.*` so floating major alias tags (`v1`) do not trigger SemVer release failures.

### Documentation
- Rewrote `README.md` with complete action input/output tables, SHA-pinned workflow examples, and status badges.
- Added `docs/GOTCHAS.md` covering `multi-ecosystem-group`/`patterns`, floating major tag triggers, `NO_CI` repos, and `security-events` permissions.

## [1.1.0] - 2026-12-05

### Added
- Added `mode: auto-merge` to composite `action.yml` wrapping SHA-pinned `dependabot/fetch-metadata`, `minor`/`patch` auto-merge, Critical/High major security escalation, and Medium easy manual-merge comments so downstream repositories can replace inline `dependabot-auto-merge.yml` workflows with a single thin caller.

## [1.0.0] - 2026-12-05

### Added
- Promoted `jsi-depend-manager` from `skills-backup` to a standalone composite GitHub Action and reusable workflow repository.
- Composite `action.yml` supporting `alert-gate`, `validate`, `generate-config`, and `audit` modes.
- Reusable workflow `.github/workflows/dependabot-guard.yml` and hardened `.github/workflows/dependabot-auto-merge.yml` with CVSS/alert-state awareness.
- `scripts/validate_dependabot_yml.py` to validate `.github/dependabot.yml` before merge (including catching missing `patterns` when `multi-ecosystem-group` is set).
- `scripts/evaluate_alerts.py` for severity-tiered Dependabot security alert gating (Critical/High priority removal + Medium easy manual PR acceptance summary).
- Full Repository Governance baseline (`CONTRIBUTING.md`, PR template, `commit-lint.yml`, `security-testing.yml`, dual-engine `sbom-cbom.yml`, `release.yml`, and `pytest` test suite).

### Fixed
- Fixed Dependabot v2 schema bug where `multi-ecosystem-group` was emitted without the required sibling `patterns:` property (`The property '#/updates/<N>/patterns' is required when 'multi-ecosystem-group' is set`). Default config generation now uses per-ecosystem `schedule:` + `groups:`, while opt-in `--multi-ecosystem-group` emits schema-valid `patterns: ["*"]`.
