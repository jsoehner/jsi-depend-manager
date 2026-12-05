"""Unit tests for severity-tiered Dependabot alert remediation reporting."""

from __future__ import annotations

import detect_ecosystems as de


def test_classify_semver_from_title() -> None:
    assert de.classify_semver_from_title("Bump requests from 2.31.0 to 2.32.3") == "minor"
    assert de.classify_semver_from_title("Bump urllib3 from 2.2.1 to 2.2.2") == "patch"
    assert de.classify_semver_from_title("Bump cryptography from 42.0.0 to 43.0.1") == "major"
    assert de.classify_semver_from_title("Update dependencies") == "unknown"


def test_summarize_ci_checks() -> None:
    assert de.summarize_ci_checks([]) == ("NO_CI", 0, 0)
    assert de.summarize_ci_checks([{"conclusion": "SUCCESS"}, {"conclusion": "SKIPPED"}]) == ("PASSING", 2, 2)
    assert de.summarize_ci_checks([{"conclusion": "SUCCESS"}, {"conclusion": "FAILURE"}]) == ("FAILING", 1, 2)
    assert de.summarize_ci_checks([{"status": "IN_PROGRESS", "conclusion": ""}]) == ("PENDING", 0, 1)


def test_render_alerts_report_separates_critical_high_and_medium() -> None:
    sample = [
        {
            "target": "jsoehner/demo-app",
            "alerts_available": True,
            "severity_counts": {"critical": 1, "high": 0, "medium": 1, "low": 0},
            "alerts": [
                {
                    "number": 10,
                    "severity": "critical",
                    "ghsa_id": "GHSA-xxxx-1111",
                    "cve_id": "CVE-2026-0001",
                    "package": "cryptography",
                    "ecosystem": "pip",
                    "manifest_path": "pyproject.toml",
                    "patched_version": "43.0.1",
                    "html_url": "https://github.com/jsoehner/demo-app/security/dependabot/10",
                    "matched_pr": None,
                    "recommended_action": "NO PR OPEN: uv lock --upgrade-package cryptography",
                },
                {
                    "number": 11,
                    "severity": "medium",
                    "ghsa_id": "GHSA-yyyy-2222",
                    "cve_id": "CVE-2026-0002",
                    "package": "urllib3",
                    "ecosystem": "pip",
                    "manifest_path": "pyproject.toml",
                    "patched_version": "2.2.2",
                    "html_url": "https://github.com/jsoehner/demo-app/security/dependabot/11",
                    "matched_pr": {
                        "number": 42,
                        "title": "Bump urllib3 from 2.2.1 to 2.2.2",
                        "url": "https://github.com/jsoehner/demo-app/pull/42",
                        "mergeable": "MERGEABLE",
                        "semver_bump": "patch",
                        "ci_status": "PASSING",
                        "ci_passed": 3,
                        "ci_total": 3,
                    },
                    "recommended_action": "EASY MANUAL MERGE (patch, 3/3 CI green): gh pr merge 42 --repo jsoehner/demo-app --squash --auto",
                },
            ],
        }
    ]
    report = de.render_alerts_report(sample)
    assert "### Critical & High Priority Remediation Queue" in report
    assert "CVE-2026-0001" in report
    assert "### Medium Alerts — Easy Manual PR Acceptance" in report
    assert "gh pr merge 42 --repo jsoehner/demo-app --squash --auto" in report
    assert "PASSING (3/3)" in report
