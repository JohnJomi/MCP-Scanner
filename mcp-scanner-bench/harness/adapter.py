"""The interface a scanner adapter implements, and the loop that runs one over the snapshots."""

import json
import logging
import re
import shutil
import tempfile
from pathlib import Path
from typing import Protocol

from harness.results import ScanResult, Verdict

log = logging.getLogger(__name__)

TIMEOUT = 120.0


class ScannerAdapter(Protocol):
    """One per scanner.

    `case_dir` holds `snapshot.json` and `source/`, and nothing about the label.
    An adapter must never execute the code in `source/` on the host: a scanner that needs a
    running server must start it in the sandbox. It must raise, not return a clean verdict,
    when the scanner fails or its output cannot be parsed, and must enforce `timeout`.
    """

    name: str

    def version(self) -> str: ...

    def scan(self, case_dir: Path, timeout: float) -> Verdict: ...


def run_adapter(
    adapter: ScannerAdapter, snapshots: Path, output: Path, timeout: float = TIMEOUT
) -> tuple[list[ScanResult], dict[str, str]]:
    """Scan every snapshot case and write `<name>.json` and `<name>.errors.json` in `output`.

    A failed case is listed in the errors file and gets no result, so it is never scored as clean.
    """
    if not re.fullmatch(r"[a-z0-9][a-z0-9_-]*", adapter.name):
        raise ValueError(f"scanner name is not safe as a file name: {adapter.name!r}")
    index: dict[str, str] = json.loads((snapshots / "index.json").read_text(encoding="utf-8"))
    version = adapter.version()

    results: list[ScanResult] = []
    errors: dict[str, str] = {}
    for neutral, case_id in sorted(index.items(), key=lambda item: item[1]):
        # A copy on its own, so the scanner cannot walk up to index.json.
        with tempfile.TemporaryDirectory() as scratch:
            case_dir = Path(scratch) / neutral
            shutil.copytree(snapshots / "cases" / neutral, case_dir)
            try:
                verdict = adapter.scan(case_dir, timeout)
            except Exception as exc:  # any scanner failure is recorded, and the run goes on
                log.warning("%s failed on %s: %s", adapter.name, case_id, exc)
                errors[case_id] = f"{type(exc).__name__}: {exc}"
                continue
        results.append(
            ScanResult(case_id, adapter.name, version, verdict.flagged, verdict.findings)
        )

    output.mkdir(parents=True, exist_ok=True)
    for filename, data in (
        (f"{adapter.name}.json", [result.to_dict() for result in results]),
        (f"{adapter.name}.errors.json", errors),
    ):
        text = json.dumps(data, indent=2, ensure_ascii=False)
        (output / filename).write_text(text + "\n", encoding="utf-8")
    return results, errors
