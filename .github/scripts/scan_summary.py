"""Summarize Trivy JSON reports for CI (standard library only).

Used twice by .github/workflows/ci.yml:

- in the `security` job, with --gate: writes the summary to the job summary and fails the
  job on a blocking finding;
- in the `record` job (pushes to main only), with --append: adds the run's entry, including
  every job's result, to scanresults.md.

A finding blocks when it is
- a secret (any severity), or
- a HIGH or CRITICAL vulnerability that has a fixed version, or
- a HIGH or CRITICAL misconfiguration.

Secret values are never printed: only the rule, file and line.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

SEVERITIES = ("CRITICAL", "HIGH", "MEDIUM", "LOW", "UNKNOWN")
BLOCKING = {"CRITICAL", "HIGH"}


@dataclass
class ScanCounts:
    name: str
    found: bool = True
    vulns: dict[str, int] = field(default_factory=lambda: dict.fromkeys(SEVERITIES, 0))
    secrets: int = 0
    misconfigs: int = 0
    blocking: list[list[str]] = field(default_factory=list)
    unfixed_high: list[list[str]] = field(default_factory=list)


def read_report(path: Path, name: str) -> ScanCounts:
    counts = ScanCounts(name)
    if not path.is_file():
        counts.found = False
        return counts
    report = json.loads(path.read_text(encoding="utf-8"))
    for result in report.get("Results") or []:
        target = result.get("Target", "?")
        for v in result.get("Vulnerabilities") or []:
            sev = v.get("Severity", "UNKNOWN")
            counts.vulns[sev if sev in counts.vulns else "UNKNOWN"] += 1
            row = [sev, v.get("VulnerabilityID", "?"), v.get("PkgName", "?"),
                   v.get("InstalledVersion", "?"), v.get("FixedVersion") or "none", target]
            if sev in BLOCKING and v.get("FixedVersion"):
                counts.blocking.append(["vulnerability", *row])
            elif sev in BLOCKING:
                counts.unfixed_high.append(row)
        for sct in result.get("Secrets") or []:
            counts.secrets += 1
            counts.blocking.append(["secret", sct.get("Severity", "?"), sct.get("RuleID", "?"),
                                    sct.get("Title", "?"), f"line {sct.get('StartLine', '?')}", "-", target])
        for m in result.get("Misconfigurations") or []:
            if m.get("Status", "FAIL") != "FAIL":
                continue
            counts.misconfigs += 1
            if m.get("Severity") in BLOCKING:
                counts.blocking.append(["misconfiguration", m.get("Severity", "?"), m.get("ID", "?"),
                                        m.get("Title", "?"), "-", "-", target])
    return counts


def _table(header: list[str], rows: list[list[str]]) -> list[str]:
    out = ["| " + " | ".join(header) + " |", "|" + " --- |" * len(header)]
    out += ["| " + " | ".join(str(c).replace("|", "\\|") for c in r) + " |" for r in rows]
    return out


def render(scans: list[ScanCounts], jobs: dict[str, str], meta: dict[str, str]) -> tuple[str, bool]:
    blocking = [row for s in scans for row in s.blocking]
    missing = [s.name for s in scans if not s.found]
    gate_ok = not blocking and not missing
    overall_ok = gate_ok and all(r == "success" for r in jobs.values())
    status = "PASSED" if overall_ok else "FAILED"

    lines = [f"## {meta['when']} · `{meta['sha'][:7]}` · {status}", ""]
    lines.append(f"Run: {meta['run_url']} · Event: {meta['event']} on `{meta['ref']}`")
    lines.append("")
    if jobs:
        lines += _table(["Check", "Result"], [[k, v] for k, v in jobs.items()])
        lines.append("")
    rows = []
    for s in scans:
        if not s.found:
            rows.append([s.name, "report missing", "", "", "", "", "", ""])
            continue
        rows.append([s.name, *[str(s.vulns[x]) for x in SEVERITIES], str(s.secrets), str(s.misconfigs)])
    lines += _table(["Scan", "Critical", "High", "Medium", "Low", "Unknown", "Secrets", "Misconfigs"], rows)
    lines.append("")
    if blocking:
        lines.append(f"**Blocking findings ({len(blocking)}):**")
        lines.append("")
        lines += _table(["Kind", "Severity", "ID", "Package / title", "Installed / where", "Fixed in", "Target"],
                        blocking)
    elif missing:
        lines.append(f"**Blocking:** report missing for {', '.join(missing)} (the scan did not finish).")
    else:
        lines.append("**Blocking findings:** none.")
    unfixed = [r for s in scans for r in s.unfixed_high]
    if unfixed:
        lines += ["", f"HIGH/CRITICAL with no fix available yet (not blocking, {len(unfixed)}):", ""]
        lines += _table(["Severity", "ID", "Package", "Installed", "Fixed in", "Target"], unfixed[:20])
        if len(unfixed) > 20:
            lines.append(f"... and {len(unfixed) - 20} more (see the run's scan-reports artifact).")
    lines.append("")
    return "\n".join(lines) + "\n", gate_ok


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--fs", type=Path, required=True, help="trivy fs JSON report")
    p.add_argument("--image", type=Path, required=True, help="trivy image JSON report")
    p.add_argument("--job", action="append", default=[], help="name=result, e.g. lint=success")
    p.add_argument("--out", type=Path, help="write the summary here")
    p.add_argument("--append", type=Path, help="append the entry to this file (scanresults.md)")
    p.add_argument("--gate", action="store_true", help="exit 1 on a blocking finding")
    args = p.parse_args(argv)

    env = os.environ
    meta = {
        # timezone.utc, not datetime.UTC, so the script also runs on Python 3.9 (macOS python3).
        "when": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),  # noqa: UP017
        "sha": env.get("GITHUB_SHA", "local"),
        "event": env.get("GITHUB_EVENT_NAME", "local"),
        "ref": env.get("GITHUB_REF_NAME", "local"),
        "run_url": (f"{env['GITHUB_SERVER_URL']}/{env['GITHUB_REPOSITORY']}/actions/runs/{env['GITHUB_RUN_ID']}"
                    if "GITHUB_RUN_ID" in env else "local run"),
    }
    jobs = dict(j.split("=", 1) for j in args.job)
    scans = [read_report(args.fs, "Repository (code, dependencies, Dockerfile)"),
             read_report(args.image, "Docker image")]
    text, gate_ok = render(scans, jobs, meta)

    if args.out:
        args.out.write_text(text, encoding="utf-8")
    if summary := env.get("GITHUB_STEP_SUMMARY"):
        with open(summary, "a", encoding="utf-8") as f:
            f.write(text)
    if args.append:
        with open(args.append, "a", encoding="utf-8") as f:
            f.write("\n" + text)
    print(text)
    return 1 if args.gate and not gate_ok else 0


if __name__ == "__main__":
    sys.exit(main())
