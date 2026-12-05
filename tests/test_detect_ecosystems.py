"""Unit tests for ecosystem detection and dependabot.yml generation."""

from __future__ import annotations

import yaml

import detect_ecosystems as de
from validate_dependabot_yml import validate_config


def test_match_paths_polyglot_and_deduplication() -> None:
    paths = [
        ".github/workflows/ci.yml",
        "pyproject.toml",
        "uv.lock",
        "services/api/requirements.txt",
        "web/package.json",
        "web/bun.lock",
        "legacy/package.json",
        "Dockerfile",
        "infra/main.tf",
        "go.mod",
        "Cargo.toml",
    ]
    ecos = de.match_paths(paths)
    assert ecos["github-actions"] == ["/"]
    assert ecos["uv"] == ["/"]
    # pip deduplicated at "/" because uv.lock is present there, kept at "/services/api"
    assert ecos["pip"] == ["/services/api"]
    assert ecos["bun"] == ["/web"]
    # npm deduplicated at "/web" because bun.lock is present there, kept at "/legacy"
    assert ecos["npm"] == ["/legacy"]
    assert ecos["docker"] == ["/"]
    assert ecos["terraform"] == ["/infra"]
    assert ecos["gomod"] == ["/"]
    assert ecos["cargo"] == ["/"]


def test_render_default_yaml_passes_validator() -> None:
    yml_text = de.render_dependabot_yaml(
        {"github-actions": ["/"], "pip": ["/"], "npm": ["/web"], "docker": ["/"]}
    )
    data = yaml.safe_load(yml_text)
    errors, warnings = validate_config(data)
    assert errors == []
    assert warnings == []
    assert "multi-ecosystem-groups" not in data
    for entry in data["updates"]:
        assert entry["cooldown"]["default-days"] == 7


def test_render_multi_ecosystem_group_includes_required_patterns() -> None:
    yml_text = de.render_dependabot_yaml(
        {"github-actions": ["/"], "pip": ["/"], "npm": ["/web"]},
        multi_ecosystem_group="all-deps",
    )
    data = yaml.safe_load(yml_text)
    errors, warnings = validate_config(data)
    assert errors == []
    assert warnings == []
    assert "all-deps" in data["multi-ecosystem-groups"]
    for entry in data["updates"]:
        if "multi-ecosystem-group" in entry:
            assert entry.get("patterns") == ["*"]
