"""Unit tests for .github/dependabot.yml schema validator."""

from __future__ import annotations

from pathlib import Path

import yaml

from validate_dependabot_yml import validate_config


def test_missing_patterns_with_multi_ecosystem_group_fails() -> None:
    bad_cfg = {
        "version": 2,
        "multi-ecosystem-groups": {
            "all-minor-and-patch": {"schedule": {"interval": "weekly"}}
        },
        "updates": [
            {
                "package-ecosystem": "github-actions",
                "directory": "/",
                "schedule": {"interval": "daily"},
            },
            {
                "package-ecosystem": "pip",
                "directory": "/",
                "multi-ecosystem-group": "all-minor-and-patch",
                "cooldown": {"default-days": 4},
            },
        ],
    }
    errors, _warnings = validate_config(bad_cfg)
    assert any(
        "The property '#/updates/1/patterns' is required when 'multi-ecosystem-group' is set." in e
        for e in errors
    )


def test_multi_ecosystem_group_with_patterns_passes() -> None:
    good_cfg = {
        "version": 2,
        "multi-ecosystem-groups": {
            "all-deps": {"schedule": {"interval": "weekly"}}
        },
        "updates": [
            {
                "package-ecosystem": "pip",
                "directory": "/",
                "multi-ecosystem-group": "all-deps",
                "patterns": ["*"],
                "cooldown": {"default-days": 4},
            }
        ],
    }
    errors, warnings = validate_config(good_cfg)
    assert errors == []
    assert warnings == []


def test_repo_own_dependabot_yml_is_valid() -> None:
    repo_cfg = Path(__file__).resolve().parent.parent / ".github" / "dependabot.yml"
    data = yaml.safe_load(repo_cfg.read_text(encoding="utf-8"))
    errors, warnings = validate_config(data)
    assert errors == []
    assert warnings == []
