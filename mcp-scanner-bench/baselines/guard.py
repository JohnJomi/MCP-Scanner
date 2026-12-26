"""Adapter for mcp-guard, our own scanner, treated like every other one.

Usage: python -m baselines.guard [snapshots-folder] [output-folder]

Runs the installed `mcp-guard check` on a case folder and reads its JSON. It is never imported.
mcp-guard only reads files, so no case code runs.
"""

import json
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any
from urllib.parse import unquote, urlsplit

from baselines.common import TOOLS, ScannerError, main, package_info, run_json
from harness.results import Finding, Verdict

# Made by `make guard-env`.
DEFAULT_EXECUTABLE = TOOLS / "mcp-guard" / "bin" / "mcp-guard"
FIELDS = {"scanner", "scanner_version", "checks_run", "skipped", "flagged", "findings"}
NOT_FLAGGED, FLAGGED = 0, 1  # its exit codes; 2 means it could not scan


def parse_report(code: int, report: Any) -> Verdict:
    """Turn the report into a verdict, refusing anything incomplete or unknown."""
    if not isinstance(report, dict) or set(report) != FIELDS or report["scanner"] != "mcp-guard":
        raise ScannerError("not an mcp-guard report")
    if not isinstance(report["checks_run"], list) or "metadata" not in report["checks_run"]:
        raise ScannerError("the metadata check did not run")
    if report["skipped"] != []:
        raise ScannerError(f"not everything was read: {report['skipped']}")
    if not isinstance(report["findings"], list):
        raise ScannerError("findings is not a list")
    try:
        findings = tuple(Finding(**finding) for finding in report["findings"])
        verdict = Verdict(report["flagged"], findings)
    except (TypeError, ValueError) as exc:
        raise ScannerError(f"bad finding: {exc}") from exc
    if verdict.flagged is not (code == FLAGGED):
        raise ScannerError(f"exit code {code} does not match flagged: {verdict.flagged}")
    if verdict.flagged and not findings:
        raise ScannerError("flagged without a finding")
    return verdict


class GuardAdapter:
    name = "mcp-guard"

    def __init__(self, executable: Path = DEFAULT_EXECUTABLE) -> None:
        self.executable = executable

    def version(self) -> str:
        """Return the version, plus the commit when it is installed from git or a local folder.

        While mcp-guard is being built its version number stays the same, so the number alone
        would not say which code a result belongs to.
        """
        script = (
            "import importlib.metadata as m; d = m.distribution('mcp-guard'); "
            "print(d.version); print(d.read_text('direct_url.json') or '{}')"
        )
        version, _, origin = package_info(self.executable, script).partition("\n")
        source = json.loads(origin)
        if "vcs_info" in source:
            return f"{version}+g{source['vcs_info']['commit_id'][:12]}"
        url = source.get("url", "")
        if not url.startswith("file:"):
            return version
        return f"{version}+{source_state(Path(unquote(urlsplit(url).path)))}"

    def scan(self, case_dir: Path, timeout: float) -> Verdict:
        with tempfile.TemporaryDirectory() as work:
            args = [str(self.executable), "check", str(case_dir.resolve())]
            code, report = run_json(args, Path(work), timeout, ok=(NOT_FLAGGED, FLAGGED))
        return parse_report(code, report)


def source_state(folder: Path) -> str:
    """Return the last commit that touched `folder`, marked when it has uncommitted changes."""

    def git(*args: str) -> str:
        done = subprocess.run(
            ["git", "-C", str(folder), *args], capture_output=True, text=True, timeout=60
        )
        if done.returncode != 0:
            raise ScannerError(f"cannot tell which mcp-guard code is installed: {done.stderr}")
        return done.stdout.strip()

    commit = git("log", "-1", "--format=%h", "--abbrev=12", "--", ".")
    if not commit:
        raise ScannerError(f"{folder} has no commits")
    return f"g{commit}.dirty" if git("status", "--porcelain", "--", ".") else f"g{commit}"


if __name__ == "__main__":
    guard = GuardAdapter()
    sys.exit(main(guard, guard.executable, "make guard-env", sys.argv[1:]))
