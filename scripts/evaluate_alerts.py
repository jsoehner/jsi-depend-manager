#!/usr/bin/env python3
"""Evaluate open Dependabot security alerts with severity-tiered CI gating.

- Exports critical-count, high-count, medium-count, low-count to GITHUB_OUTPUT
- Writes the severity-tiered Markdown report (Priority Critical/High queue +
  Easy Manual PR Acceptance table for Medium alerts) to GITHUB_STEP_SUMMARY
- Optionally fails CI (--fail-on-critical-high) when any Critical or High alert is open
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

from detect_ecosystems import inspect_remote, render_alerts_report


def write_github_outputs(counts: dict[str, int]) -> None:
    out_path = os.environ.get("GITHUB_OUTPUT")
    if not out_path:
        return
    with Path(out_path).open("a", encoding="utf-8") as fh:
        fh.write(f"critical-count={counts.get('critical', 0)}\n")
        fh.write(f"high-count={counts.get('high', 0)}\n")
        fh.write(f"medium-count={counts.get('medium', 0)}\n")
        fh.write(f"low-count={counts.get('low', 0)}\n")


def write_step_summary(markdown: str) -> None:
    summary_path = os.environ.get("GITHUB_STEP_SUMMARY")
    if not summary_path:
        return
    with Path(summary_path).open("a", encoding="utf-8") as fh:
        fh.write(markdown + "\n")


def main() -> int:
    parser = argparse.ArgumentParser(description="Severity-tiered Dependabot security alert gate.")
    parser.add_argument("--repo", required=True, help="GitHub repository slug (org/repo)")
    parser.add_argument(
        "--fail-on-critical-high",
        action="store_true",
        help="Return exit code 1 if any Critical or High Dependabot alerts are open",
    )
    args = parser.parse_args()

    result = inspect_remote(args.repo, include_alerts=True)
    report = render_alerts_report([result])
    print(report)
    write_step_summary(report)

    if "error" in result:
        print(f"::error::Failed to inspect {args.repo}: {result['error']}", file=sys.stderr)
        return 1

    if not result.get("alerts_available"):
        print(
            f"::warning::Dependabot alerts unavailable for {args.repo}: "
            f"{result.get('alerts_error', 'check security_events permission')}"
        )
        write_github_outputs({"critical": 0, "high": 0, "medium": 0, "low": 0})
        return 0

    counts = result.get("severity_counts") or {}
    write_github_outputs(counts)

    crit_high = counts.get("critical", 0) + counts.get("high", 0)
    if args.fail_on_critical_high and crit_high > 0:
        print(
            f"::error::{args.repo} has {counts.get('critical', 0)} Critical and "
            f"{counts.get('high', 0)} High open Dependabot alerts.",
            file=sys.stderr,
        )
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
