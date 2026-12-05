# JSI Depend Manager

Reusable GitHub Action, reusable workflow, and CLI toolkit for multi-language GitHub Dependabot governance across 18+ ecosystems — combining schema-valid `.github/dependabot.yml` generation/validation, hardened SHA-pinned auto-merge, and severity-tiered Dependabot security alert remediation.

## Capabilities

- **Multi-Language Ecosystem Detection (18+ ecosystems)**: Detects `pip`, `uv`, `npm`, `bun`, `maven`, `gradle`, `gomod`, `cargo`, `nuget`, `bundler`, `composer`, `swift`, `pub`, `mix`, `github-actions`, `docker`, `docker-compose`, `terraform`, `helm`, `devcontainers`, and `gitsubmodule`.
- **Dependabot v2 Schema Validator**: Validates `.github/dependabot.yml` on PRs and catches breaking schema bugs before merge (including missing `patterns` when `multi-ecosystem-group` is set).
- **Severity-Tiered Dependabot Alert Remediation**:
  - **Critical & High**: Priority remediation queue with fast-track merge commands, major-bump escalation, and lockfile upgrade hints when no Dependabot PR exists; optional CI gate (`fail-on-critical-high: true`).
  - **Medium**: Dedicated **Easy Manual PR Acceptance** table in `$GITHUB_STEP_SUMMARY` showing semver risk, CI pass ratio, clickable PR link, and 1-command `gh pr merge`.
- **Fork & Supply-Chain Safety Gates**: Enforces fork guardrails (skips active forks), 4-day supply-chain `cooldown` on public registries, `NO_CI` auto-merge blocks, and 40-character SHA pinning.

## Quick Start (GitHub Action)

### 1. Validate `.github/dependabot.yml` & Gate Critical/High Alerts

```yaml
name: Dependabot Governance

on:
  pull_request:
    paths:
      - '.github/dependabot.yml'
  schedule:
    - cron: '0 7 * * 1'
  workflow_dispatch:

permissions:
  contents: read
  pull-requests: read
  security-events: read

jobs:
  dependabot-guard:
    uses: jsoehner/jsi-depend-manager/.github/workflows/dependabot-guard.yml@v1
    with:
      fail-on-critical-high: true
```

### 2. Direct Composite Action Usage

```yaml
- name: Validate Dependabot configuration
  uses: jsoehner/jsi-depend-manager@v1
  with:
    mode: validate
    config-path: .github/dependabot.yml

- name: Severity-tiered Dependabot alert check
  uses: jsoehner/jsi-depend-manager@v1
  with:
    mode: alert-gate
    fail-on-critical-high: 'true'
```

## CLI Usage

```bash
# Generate a schema-valid .github/dependabot.yml for a local repo
python3 scripts/detect_ecosystems.py --local . --format yaml

# Validate an existing .github/dependabot.yml
python3 scripts/validate_dependabot_yml.py .github/dependabot.yml

# Run a severity-tiered Dependabot alert & PR remediation audit across a fleet
python3 scripts/detect_ecosystems.py --repos-file repos.txt --format alerts
```

## Bundled Agent Skill

The canonical AI agent skill definition is maintained under [`skills/jsi-depend-manager/`](skills/jsi-depend-manager/SKILL.md).
