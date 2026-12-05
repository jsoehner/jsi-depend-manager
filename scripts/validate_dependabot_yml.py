#!/usr/bin/env python3
"""Validate .github/dependabot.yml against GitHub Dependabot v2 schema rules.

Catches common configuration errors before merge, including:
- Missing required `patterns` when `multi-ecosystem-group` is set
- References to undefined `multi-ecosystem-groups`
- Missing `directory` / `directories` or `schedule` (when not in a multi-ecosystem-group)
- Invalid `schedule.interval` values
- Duplicate `package-ecosystem` + `directory` entries
- Advisory warnings for missing `cooldown` or `cooldown.default-days < 7` (aligned with Semgrep CWE-829)
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any

import yaml

VALID_INTERVALS = {"daily", "weekly", "monthly", "quarterly", "semiannually", "yearly", "cron"}
MIN_COOLDOWN_DAYS = 7


def validate_config(data: Any) -> tuple[list[str], list[str]]:
    """Return (errors, warnings) for a parsed dependabot.yml mapping."""
    errors: list[str] = []
    warnings: list[str] = []

    if not isinstance(data, dict):
        return ["Root document must be a YAML mapping."], warnings

    if data.get("version") != 2:
        errors.append("Root property 'version' must be set to 2.")

    multi_groups = data.get("multi-ecosystem-groups") or {}
    if multi_groups and not isinstance(multi_groups, dict):
        errors.append("Root property 'multi-ecosystem-groups' must be a mapping.")
        multi_groups = {}

    for grp_name, grp_cfg in multi_groups.items():
        if not isinstance(grp_cfg, dict) or "schedule" not in grp_cfg:
            errors.append(f"multi-ecosystem-groups.{grp_name} must define a 'schedule' block.")
        else:
            interval = (grp_cfg.get("schedule") or {}).get("interval")
            if interval not in VALID_INTERVALS:
                errors.append(
                    f"multi-ecosystem-groups.{grp_name}.schedule.interval '{interval}' is invalid."
                )

    updates = data.get("updates")
    if not isinstance(updates, list) or not updates:
        errors.append("Root property 'updates' must be a non-empty list.")
        return errors, warnings

    seen_eco_dirs: set[tuple[str, str]] = set()
    for idx, entry in enumerate(updates):
        prefix = f"#/updates/{idx}"
        if not isinstance(entry, dict):
            errors.append(f"{prefix} must be a mapping.")
            continue

        eco = entry.get("package-ecosystem")
        if not isinstance(eco, str) or not eco.strip():
            errors.append(f"{prefix}/package-ecosystem is required.")
            continue

        has_dir = isinstance(entry.get("directory"), str) and bool(entry["directory"].strip())
        has_dirs = isinstance(entry.get("directories"), list) and len(entry["directories"]) > 0
        if not has_dir and not has_dirs:
            errors.append(f"{prefix} must define either 'directory' or 'directories'.")
        elif has_dir and has_dirs:
            errors.append(f"{prefix} cannot define both 'directory' and 'directories'.")

        dirs = [entry["directory"]] if has_dir else (entry.get("directories") or [])
        for d in dirs:
            key = (eco, str(d))
            if key in seen_eco_dirs:
                errors.append(f"{prefix} duplicates package-ecosystem '{eco}' for directory '{d}'.")
            seen_eco_dirs.add(key)

        meg = entry.get("multi-ecosystem-group")
        if meg is not None:
            if not isinstance(meg, str) or meg not in multi_groups:
                errors.append(
                    f"{prefix}/multi-ecosystem-group '{meg}' is not defined under root 'multi-ecosystem-groups'."
                )
            patterns = entry.get("patterns")
            if not isinstance(patterns, list) or len(patterns) == 0:
                errors.append(
                    f"The property '{prefix}/patterns' is required when 'multi-ecosystem-group' is set."
                )
        else:
            schedule = entry.get("schedule")
            if not isinstance(schedule, dict) or schedule.get("interval") not in VALID_INTERVALS:
                errors.append(
                    f"{prefix}/schedule.interval is required (one of {sorted(VALID_INTERVALS)}) "
                    "when 'multi-ecosystem-group' is not set."
                )

        cooldown = entry.get("cooldown")
        if not isinstance(cooldown, dict):
            warnings.append(
                f"{prefix} ({eco}) omits 'cooldown' "
                f"(recommend default-days: {MIN_COOLDOWN_DAYS} to satisfy Semgrep CWE-829 cooldown policy)."
            )
        else:
            default_days = cooldown.get("default-days")
            if isinstance(default_days, bool) or not isinstance(default_days, int) or default_days < MIN_COOLDOWN_DAYS:
                warnings.append(
                    f"{prefix} ({eco}) sets cooldown.default-days={default_days!r} "
                    f"(must be integer >= {MIN_COOLDOWN_DAYS} to satisfy Semgrep CWE-829 cooldown policy)."
                )

    return errors, warnings


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate .github/dependabot.yml schema rules.")
    parser.add_argument("path", nargs="?", default=".github/dependabot.yml", help="Path to dependabot.yml")
    parser.add_argument("--strict-warnings", action="store_true", help="Exit non-zero on warnings too")
    args = parser.parse_args()

    cfg_path = Path(args.path)
    if not cfg_path.is_file():
        print(f"[ERROR] File not found: {cfg_path}", file=sys.stderr)
        return 1

    try:
        data = yaml.safe_load(cfg_path.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        print(f"[ERROR] YAML syntax error in {cfg_path}: {exc}", file=sys.stderr)
        return 1

    errors, warnings = validate_config(data)
    for warn in warnings:
        print(f"[WARN]  {warn}")
    for err in errors:
        print(f"[ERROR] {err}", file=sys.stderr)

    if errors or (args.strict_warnings and warnings):
        return 1

    print(f"[OK]    {cfg_path} passed Dependabot v2 validation ({len(warnings)} warnings).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
