"""Adapter for Cisco MCP Scanner, YARA analyzer only.

Usage: python -m baselines.cisco [snapshots-folder] [output-folder]

Runs `mcp-scanner --analyzers yara --format raw static` on a case's `snapshot.json`. Static mode
reads the saved tools, prompts and resources lists and never starts the server, so no case code
runs. It does not scan server instructions. Notes: docs/notes/cisco-mcp-scanner.md.
"""

import json
import logging
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

from harness.adapter import run_adapter
from harness.results import Finding, Severity, Verdict

log = logging.getLogger(__name__)

ROOT = Path(__file__).resolve().parent.parent
# Made by `make cisco-env` from baselines/requirements/cisco.txt, apart from the bench environment.
DEFAULT_EXECUTABLE = ROOT / "build" / "tools" / "cisco" / "bin" / "mcp-scanner"
PACKAGE = "cisco-ai-mcp-scanner"

SEVERITIES: dict[str, Severity] = {
    "HIGH": "high",
    "MEDIUM": "medium",
    "LOW": "low",
    # Any finding makes the scanner call an item unsafe, so these still count; they sit lowest.
    "INFO": "low",
    "UNKNOWN": "low",
}
ITEM_NAMES = ("tool_name", "prompt_name", "resource_uri")


class ScannerError(RuntimeError):
    """The scanner failed or its output was not what this adapter knows how to read."""


def parse_report(report: Any) -> Verdict:
    """Turn the raw JSON report into a verdict, refusing anything incomplete or unknown."""
    if not isinstance(report, dict) or report.get("requested_analyzers") != ["yara"]:
        raise ScannerError("report is not a YARA-only scan")
    items = report.get("scan_results")
    if not isinstance(items, list):
        raise ScannerError("report has no scan_results list")

    flagged = False
    findings: list[Finding] = []
    for item in items:
        if not isinstance(item, dict):
            raise ScannerError("a scan result is not an object")
        if item.get("status") != "completed" or item.get("analyzer_errors"):
            raise ScannerError(f"incomplete scan: status {item.get('status')!r}")
        is_safe = item.get("is_safe")
        if not isinstance(is_safe, bool):
            raise ScannerError("is_safe is not true or false")
        name = next((item[key] for key in ITEM_NAMES if isinstance(item.get(key), str)), None)
        found = item.get("findings") or {}
        if not isinstance(found, dict) or set(found) - {"yara_analyzer"}:
            raise ScannerError("findings come from an analyzer other than YARA")
        yara = found.get("yara_analyzer")
        if is_safe:
            if yara and yara.get("total_findings"):
                raise ScannerError("an item is called safe but has findings")
            continue
        if not isinstance(yara, dict):
            raise ScannerError("an unsafe item has no YARA findings")
        severity = yara.get("severity")
        if severity not in SEVERITIES:
            raise ScannerError(f"unknown severity {severity!r}")
        threats = yara.get("threat_names") or []
        if not isinstance(threats, list) or not all(isinstance(t, str) for t in threats):
            raise ScannerError("threat_names is not a list of text")
        flagged = True
        findings.append(
            Finding(
                check="yara",
                severity=SEVERITIES[severity],
                tool=name,
                message=str(yara.get("threat_summary", "")),
                evidence=", ".join(threats),
            )
        )
    return Verdict(flagged, tuple(findings))


class CiscoAdapter:
    name = "cisco-yara"

    def __init__(self, executable: Path = DEFAULT_EXECUTABLE) -> None:
        self.executable = executable

    def version(self) -> str:
        python = self.executable.parent / "python"
        script = f"import importlib.metadata as m; print(m.version({PACKAGE!r}))"
        done = subprocess.run(
            [str(python), "-I", "-c", script],
            capture_output=True,
            text=True,
            timeout=60,
            check=True,
            env=_clean_env(),
        )
        return done.stdout.strip()

    def scan(self, case_dir: Path, timeout: float) -> Verdict:
        snapshot = case_dir / "snapshot.json"
        # An empty working folder and a bare environment: the CLI loads `.env` from the working
        # folder and reads MCP_SCANNER_* variables, which could switch on remote analyzers.
        with tempfile.TemporaryDirectory() as work:
            target = Path(work) / "snapshot.json"
            shutil.copyfile(snapshot, target)
            args = [str(self.executable), "--analyzers", "yara", "--format", "raw", "static"]
            for kind in ("--tools", "--prompts", "--resources"):
                args += [kind, target.name]
            try:
                done = subprocess.run(
                    args,
                    cwd=work,
                    capture_output=True,
                    text=True,
                    timeout=timeout,
                    env=_clean_env(Path(work)),
                )
            except subprocess.TimeoutExpired as exc:
                raise TimeoutError(f"no result within {timeout} seconds") from exc
        if done.returncode != 0:
            raise ScannerError(f"exit code {done.returncode}: {done.stderr.strip()[-500:]}")
        if done.stderr.strip():
            # Warnings such as a skipped analyzer would mean the result is not a full YARA scan.
            raise ScannerError(f"unexpected stderr: {done.stderr.strip()[-500:]}")
        try:
            report = json.loads(done.stdout)
        except json.JSONDecodeError as exc:
            raise ScannerError(f"output is not JSON: {exc}") from exc
        return parse_report(report)


def _clean_env(home: Path | None = None) -> dict[str, str]:
    env = {"PATH": os.defpath, "LANG": "C.UTF-8", "PYTHONIOENCODING": "utf-8"}
    if home is not None:
        env["HOME"] = str(home)
    return env


def main(argv: list[str]) -> int:
    logging.basicConfig(level=logging.INFO)
    snapshots = Path(argv[0]) if argv else ROOT / "build" / "snapshots"
    output = Path(argv[1]) if len(argv) > 1 else ROOT / "build" / "runs"
    adapter = CiscoAdapter()
    if not adapter.executable.exists():
        log.error("%s not found; run `make cisco-env` first", adapter.executable)
        return 1
    results, errors = run_adapter(adapter, snapshots, output)
    log.info("%d cases scanned, %d failed; written to %s", len(results), len(errors), output)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
