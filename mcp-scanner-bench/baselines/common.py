"""What every scanner adapter that calls a command line tool needs."""

import json
import logging
import os
import subprocess
from pathlib import Path
from typing import Any

from harness.adapter import ScannerAdapter, run_adapter

log = logging.getLogger(__name__)

ROOT = Path(__file__).resolve().parent.parent
TOOLS = ROOT / "build" / "tools"  # one environment per scanner, apart from the bench's


class ScannerError(RuntimeError):
    """The scanner failed or its output was not what the adapter knows how to read."""


def clean_env(home: Path | None = None) -> dict[str, str]:
    """Return a bare environment, so that no setting of this machine changes a scan."""
    env = {"PATH": os.defpath, "LANG": "C.UTF-8", "PYTHONIOENCODING": "utf-8"}
    if home is not None:
        env["HOME"] = str(home)
    return env


def run_json(
    args: list[str], work: Path, timeout: float, ok: tuple[int, ...] = (0,)
) -> tuple[int, Any]:
    """Run a scanner in `work` and return `(exit code, parsed output)`.

    Any other exit code, any text on stderr and any output that is not JSON is an error, because
    the result might then not be a full scan.
    """
    try:
        done = subprocess.run(
            args, cwd=work, capture_output=True, text=True, timeout=timeout, env=clean_env(work)
        )
    except subprocess.TimeoutExpired as exc:
        raise TimeoutError(f"no result within {timeout} seconds") from exc
    if done.returncode not in ok:
        raise ScannerError(f"exit code {done.returncode}: {done.stderr.strip()[-500:]}")
    if done.stderr.strip():
        raise ScannerError(f"unexpected stderr: {done.stderr.strip()[-500:]}")
    try:
        return done.returncode, json.loads(done.stdout)
    except json.JSONDecodeError as exc:
        raise ScannerError(f"output is not JSON: {exc}") from exc


def package_info(executable: Path, script: str) -> str:
    """Run a line of Python in the scanner's own environment, to ask about installed packages."""
    python = executable.parent / "python"
    done = subprocess.run(
        [str(python), "-I", "-c", script],
        capture_output=True,
        text=True,
        timeout=60,
        check=True,
        env=clean_env(),
    )
    return done.stdout.strip()


def main(adapter: ScannerAdapter, executable: Path, install: str, argv: list[str]) -> int:
    """Scan every snapshot. Arguments: [snapshots-folder] [output-folder]."""
    logging.basicConfig(level=logging.INFO)
    snapshots = Path(argv[0]) if argv else ROOT / "build" / "snapshots"
    output = Path(argv[1]) if len(argv) > 1 else ROOT / "build" / "runs"
    if not executable.exists():
        log.error("%s not found; run `%s` first", executable, install)
        return 1
    results, errors = run_adapter(adapter, snapshots, output)
    log.info("%d cases scanned, %d failed; written to %s", len(results), len(errors), output)
    return 1 if errors else 0
