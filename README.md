# JSI Depend Manager

Composite GitHub Action and CLI for validating `.github/dependabot.yml`, auto-merging safe Dependabot PRs, and prioritizing Dependabot security alerts across 18+ ecosystems.

[![Test & Validate](https://github.com/jsoehner/jsi-depend-manager/actions/workflows/test.yml/badge.svg)](https://github.com/jsoehner/jsi-depend-manager/actions/workflows/test.yml)
[![Release](https://img.shields.io/github/v/release/jsoehner/jsi-depend-manager)](https://github.com/jsoehner/jsi-depend-manager/releases)

## About

Maintaining inline Dependabot workflows across dozens of repositories creates drift, silent `.github/dependabot.yml` schema errors, and unprioritized security alerts. `jsi-depend-manager` replaces duplicated workflow files with a single SHA-pinned composite action that validates configs on PRs, gates Critical and High alerts, surfaces one-command merge instructions for Medium alerts, and auto-merges passing `minor`/`patch` updates.

## Features

- **Config Validation (`validate`)**: Checks `.github/dependabot.yml` against Dependabot v2 schema rules before merge, including missing `patterns` on `multi-ecosystem-group` entries and missing `cooldown` warnings.
- **Severity-Tiered Alert Gate (`alert-gate` / `audit`)**: Separates open alerts into Critical/High (priority remediation queue, optional CI failure) and Medium (one-click PR link + `gh pr merge` command), distinguishing `0` alerts from `403`/`404` permission errors.
- **Hardened Auto-Merge (`auto-merge`)**: Wraps SHA-pinned `dependabot/fetch-metadata`, auto-approves and squash-merges `minor`/`patch` updates once CI passes, escalates Critical/High `major` security PRs, and comments merge guidance on Medium security PRs.
- **18+ Ecosystem Detection (`generate-config`)**: Detects `pip`, `uv`, `npm`, `bun`, `maven`, `gradle`, `gomod`, `cargo`, `nuget`, `bundler`, `composer`, `swift`, `pub`, `mix`, `github-actions`, `docker`, `docker-compose`, `terraform`, `helm`, `devcontainers`, and `gitsubmodule`, with automatic `uv`/`pip` and `bun`/`npm` deduplication.

## Quick Start

Add `.github/workflows/dependabot-governance.yml` to any repository (pin to the verified 40-character commit SHA):

```yaml
name: Dependabot Governance

on:
  pull_request:
    types: [opened, synchronize, reopened]
  schedule:
    - cron: '0 7 * * 1'
  workflow_dispatch:

permissions:
  contents: read

jobs:
  validate-config:
    if: github.event_name == 'pull_request' || github.event_name == 'workflow_dispatch'
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
      - uses: jsoehner/jsi-depend-manager@a7e261255c8310474f45108fbbb9994c69b5626b # v1.1.0
        with:
          mode: validate

  alert-gate:
    if: github.event_name == 'schedule' || github.event_name == 'workflow_dispatch'
    runs-on: ubuntu-latest
    permissions:
      contents: read
      pull-requests: read
      security-events: read
    steps:
      - uses: jsoehner/jsi-depend-manager@a7e261255c8310474f45108fbbb9994c69b5626b # v1.1.0
        with:
          mode: alert-gate
          fail-on-critical-high: 'false'

  auto-merge:
    if: >-
      github.event_name == 'pull_request' &&
      github.event.pull_request.head.repo.full_name == github.repository &&
      github.event.pull_request.user.login == 'dependabot[bot]'
    runs-on: ubuntu-latest
    permissions:
      contents: write
      pull-requests: write
    steps:
      - uses: jsoehner/jsi-depend-manager@a7e261255c8310474f45108fbbb9994c69b5626b # v1.1.0
        with:
          mode: auto-merge
```

## Action Reference

### Inputs

| Input | Default | Description |
| :--- | :--- | :--- |
| `mode` | `alert-gate` | Execution mode: `alert-gate`, `validate`, `generate-config`, `audit`, or `auto-merge`. |
| `repo` | `github.repository` | Target `org/repo` slug for `alert-gate` and `audit`. |
| `config-path` | `.github/dependabot.yml` | Dependabot config path for `validate`. |
| `fail-on-critical-high` | `false` | Exit non-zero in `alert-gate` mode if any Critical or High alert is open. |
| `multi-ecosystem-group` | `""` | Optional group name for `generate-config` (emits required `patterns: ["*"]`). |
| `python-version` | `3.12` | Python runtime version for non-`auto-merge` modes. |
| `github-token` | `${{ github.token }}` | Token for GitHub API calls. |

### Outputs

| Output | Mode | Description |
| :--- | :--- | :--- |
| `critical-count`, `high-count`, `medium-count`, `low-count` | `alert-gate` | Open Dependabot alert counts by severity. |
| `config-valid` | `validate` | `true` if `.github/dependabot.yml` passes validation, otherwise `false`. |

## CLI Usage

```bash
# Generate a schema-valid .github/dependabot.yml for a local directory
python3 scripts/detect_ecosystems.py --local . --format yaml

# Validate an existing .github/dependabot.yml
python3 scripts/validate_dependabot_yml.py .github/dependabot.yml

# Audit Dependabot alerts across a fleet (one org/repo per line in repos.txt)
python3 scripts/detect_ecosystems.py --repos-file repos.txt --format alerts
```

## Gotchas & Troubleshooting

- **[`multi-ecosystem-group` Requires `patterns`](docs/GOTCHAS.md#multi-ecosystem-group-requires-patterns):** Every `updates` entry using `multi-ecosystem-group` must declare a sibling `patterns` array, or use per-ecosystem `schedule` + `groups`.
- **[Floating Major Tags Triggering `release.yml`](docs/GOTCHAS.md#floating-major-tags-triggering-releaseyml):** Use `tags: ['v*.*.*']` instead of `'v*'` so floating aliases like `v1` do not fail SemVer release checks.
- **[`NO_CI` Repositories and `github-actions`](docs/GOTCHAS.md#no_ci-repositories-and-github-actions):** Omit `package-ecosystem: github-actions` on repos without workflows or `action.yml` to avoid `dependency_file_not_found`.
- **[`403` on Dependabot Alerts API](docs/GOTCHAS.md#403-on-dependabot-alerts-api):** Grant `security-events: read` in workflows (or `gh auth refresh -s security_events` locally) so alerts report real counts instead of `UNAVAILABLE`.

See [docs/GOTCHAS.md](docs/GOTCHAS.md) for root causes and full remediation steps.

## Development & Testing

Requirements: Python >= 3.10 and GitHub CLI (`gh`) for remote queries.

```bash
python3 -m pip install -e ".[dev]"
pytest -v
python3 scripts/validate_dependabot_yml.py .github/dependabot.yml
```

## Bundled Agent Skill & Contributing

- Canonical AI agent skill: [skills/jsi-depend-manager/SKILL.md](skills/jsi-depend-manager/SKILL.md)
- Contribution guidelines: [CONTRIBUTING.md](CONTRIBUTING.md)
- Release history: [CHANGELOG.md](CHANGELOG.md)

*Last reviewed: 2026-12-05*
