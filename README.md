# JSI Depend Manager

Composite GitHub Action and CLI for validating `.github/dependabot.yml`, enforcing 7-day supply-chain cooldowns (Semgrep CWE-829), auto-merging safe Dependabot PRs, and prioritizing Dependabot security alerts across 21 ecosystems.

[![Test & Validate](https://github.com/jsoehner/jsi-depend-manager/actions/workflows/test.yml/badge.svg)](https://github.com/jsoehner/jsi-depend-manager/actions/workflows/test.yml)
[![Release](https://img.shields.io/github/v/release/jsoehner/jsi-depend-manager)](https://github.com/jsoehner/jsi-depend-manager/releases)

## About

Maintaining inline Dependabot workflows across dozens of repositories creates drift, silent `.github/dependabot.yml` schema errors, and unprioritized security alerts. `jsi-depend-manager` replaces duplicated workflow files with a single SHA-pinned composite action that validates configs on PRs, gates Critical and High alerts, surfaces one-command merge instructions for Medium alerts, and auto-merges passing `minor`/`patch` updates.

## Features

- **Config Validation (`validate`)**: Runs 10 schema and security checks on `.github/dependabot.yml` before merge, including missing `patterns` on `multi-ecosystem-group` entries and Semgrep CWE-829 `cooldown.default-days >= 7` enforcement across every ecosystem.
- **Severity-Tiered Alert Gate (`alert-gate` / `audit`)**: Separates open alerts into Critical/High (priority remediation queue, optional CI failure) and Medium (one-click PR link + `gh pr merge` command), distinguishing `0` alerts from `403`/`404` permission errors.
- **Hardened Auto-Merge (`auto-merge`)**: Wraps SHA-pinned `dependabot/fetch-metadata`, auto-approves and squash-merges `minor`/`patch` updates once CI passes, escalates Critical/High `major` security PRs, and comments merge guidance on Medium security PRs.
- **21-Ecosystem Detection (`generate-config`)**: Detects `pip`, `uv`, `npm`, `bun`, `maven`, `gradle`, `gomod`, `cargo`, `nuget`, `bundler`, `composer`, `swift`, `pub`, `mix`, `github-actions`, `docker`, `docker-compose`, `terraform`, `helm`, `devcontainers`, and `gitsubmodule`, with automatic `uv`/`pip` and `bun`/`npm` deduplication and 7-day cooldowns on every entry.

## How It Works (15 Checks & 6 Automated Fixes)

![How JSI Depend Manager Works](docs/assets/how-it-works.png)

```mermaid
flowchart LR
    Repo["Repository Manifests & PRs<br/>(21 Ecosystems)"] --> Dispatch{"action.yml<br/>(5 Modes)"}

    subgraph Checks["15 Automated Checks"]
        direction TB
        C1["validate (10 checks)<br/>Schema, groups, patterns,<br/>7d cooldown (CWE-829)"]
        C2["generate-config / audit (3 checks)<br/>21 ecosystems, fork/archival,<br/>NO_CI guardrail"]
        C3["alert-gate / auto-merge (2 checks)<br/>Severity tiers (Crit/High/Med/Low),<br/>PR SemVer + CVSS + CI rollup"]
    end

    subgraph Fixes["6 Automated Fixes & Remediations"]
        direction TB
        F1["Generate schema-valid<br/>dependabot.yml"]
        F2["Deduplicate uv/pip &<br/>bun/npm manifests"]
        F3["Inject 7d cooldown &<br/>minor/patch grouping"]
        F4["Auto-approve & squash-merge<br/>safe minor/patch PRs"]
        F5["Block major PRs & post<br/>CVSS/GHSA triage comments"]
        F6["Emit merge commands &<br/>lockfile upgrade hints"]
    end

    Dispatch -->|validate| C1
    Dispatch -->|generate-config / audit| C2
    Dispatch -->|alert-gate / auto-merge| C3

    C1 -.->|Pass / Warn| F1
    C2 --> F1
    C2 --> F2
    C2 --> F3
    C3 -->|minor / patch + CI green| F4
    C3 -->|major / CVSS| F5
    C3 -->|open alerts| F6
```

### Coverage Breakdown

| Category | Count | What `jsi-depend-manager` Covers |
| :--- | :---: | :--- |
| **Schema & Security Checks (`validate`)** | **10** | Root YAML mapping, `version: 2`, non-empty `updates`, required `package-ecosystem`, `directory`/`directories` exclusivity, duplicate `(ecosystem, directory)`, `multi-ecosystem-groups` schedule, `multi-ecosystem-group` reference integrity, required sibling `patterns`, and Semgrep CWE-829 `cooldown.default-days >= 7` on every ecosystem. |
| **Repo Hygiene Checks (`generate-config` / `audit`)** | **3** | 21-ecosystem manifest scan, active-fork / archived-repo guardrail (>18 months inactivity threshold), and `NO_CI` workflow detection. |
| **Alert & PR Checks (`alert-gate` / `audit` / `auto-merge`)** | **2** | Severity-tiered Dependabot alert query (with `403`/`404` vs `0` distinction) and PR metadata inspection (SemVer bump, CVSS, alert-state, CI check rollup). |
| **Automated Fixes & Remediations** | **6** | (1) Generate compliant `.github/dependabot.yml`, (2) deduplicate `uv`/`pip` & `bun`/`npm`, (3) inject `cooldown: default-days: 7` + `minor`/`patch` groups + `patterns: ["*"]`, (4) auto-approve & squash-merge passing `minor`/`patch` PRs, (5) block `major` auto-merge with CVSS/GHSA triage comments, (6) output copy-paste `gh pr merge` & lockfile upgrade remediation queues. |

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
      - uses: jsoehner/jsi-depend-manager@6acdbd2da492ee0c96197b2896c90d0fe1cc43a0 # v1.2.1
        with:
          mode: validate
          strict-warnings: 'true'

  alert-gate:
    if: github.event_name == 'schedule' || github.event_name == 'workflow_dispatch'
    runs-on: ubuntu-latest
    permissions:
      contents: read
      pull-requests: read
      security-events: read
    steps:
      - uses: jsoehner/jsi-depend-manager@6acdbd2da492ee0c96197b2896c90d0fe1cc43a0 # v1.2.1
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
      - uses: jsoehner/jsi-depend-manager@6acdbd2da492ee0c96197b2896c90d0fe1cc43a0 # v1.2.1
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
| `strict-warnings` | `false` | Fail `validate` on advisory warnings (e.g., missing `cooldown` or `default-days < 7`). |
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
- **[Semgrep `dependabot-missing-cooldown` (CWE-829)](docs/GOTCHAS.md#semgrep-dependabot-missing-cooldown-cwe-829):** Set `cooldown: { default-days: 7 }` on every `updates` entry (including `github-actions`, `docker`, and `terraform`).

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
