"""Compare the two versions of each server with mcp-guard's pins.

Usage: python -m baselines.guard_versions [snapshots-folder] [output-folder] [--split dev|test|all]

For each pair in `versions.json`: `mcp-guard pin` on the first version, then
`mcp-guard check --pins` on the second. Writes `<output>/mcp-guard.json`, which
`python -m eval.score_versions` scores in a table of its own. The main run does not use pins.

Only the `dev` pairs run unless `--split` says otherwise, so that no test verdict is made while the
scanner is still being changed. The labels file is read only to choose the cases of the split; the
comparison and the scanner get neutral names. Only counts are logged.
"""

import argparse
import json
import logging
import shutil
import sys
import tempfile
from collections.abc import Collection, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from baselines.common import ROOT, ScannerError, run_json
from baselines.guard import FLAGGED, NOT_FLAGGED, GuardAdapter, parse_report
from harness.adapter import TIMEOUT
from harness.labels import Split, load_labels
from harness.results import ScanResult, Verdict

log = logging.getLogger(__name__)

CHANGES = "changes"  # the name of mcp-guard's comparison check


@dataclass(frozen=True)
class VersionResult:
    """The whole verdict on a pair's second version, checked against pins of its first."""

    before: str  # case id of the first version
    after: ScanResult

    @property
    def changed(self) -> bool:
        """Say whether the comparison itself flagged the pair. Other checks do not count."""
        return any(f.check == CHANGES and f.severity != "low" for f in self.after.findings)

    def to_dict(self) -> dict[str, Any]:
        return {"before": self.before, "changed": self.changed, "after": self.after.to_dict()}

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> "VersionResult":
        if set(data) != {"before", "changed", "after"}:
            raise ValueError("a version result needs exactly the fields before, changed and after")
        result = cls(data["before"], ScanResult.from_dict(data["after"]))
        if data["changed"] is not result.changed:
            raise ValueError(f"{result.after.case_id}: `changed` does not match the findings")
        return result


def compare(adapter: GuardAdapter, before: Path, after: Path, timeout: float) -> Verdict:
    """Pin the case folder `before` and check the case folder `after` against the pins."""
    with tempfile.TemporaryDirectory() as folder:
        work = Path(folder).resolve()
        guard = str(adapter.executable)
        _, pins = run_json([guard, "pin", str(before.resolve())], work, timeout)
        pins_file = work / "pins.json"
        pins_file.write_text(json.dumps(pins), encoding="utf-8")
        args = [guard, "check", str(after.resolve()), "--pins", str(pins_file)]
        code, report = run_json(args, work, timeout, ok=(NOT_FLAGGED, FLAGGED))
    verdict = parse_report(code, report)
    if CHANGES not in report["checks_run"]:
        raise ScannerError("the versions were not compared")
    return verdict


def run_pairs(
    adapter: GuardAdapter, snapshots: Path, wanted: Collection[str], timeout: float = TIMEOUT
) -> tuple[list[VersionResult], dict[str, str]]:
    """Compare every pair whose second version is in `wanted` (case ids).

    A failed pair is in the errors, under the id of its second version, and has no result.
    """
    index: dict[str, str] = json.loads((snapshots / "index.json").read_text(encoding="utf-8"))
    versions: dict[str, str] = json.loads((snapshots / "versions.json").read_text(encoding="utf-8"))
    unknown = versions.keys() - index.keys()
    if unknown:  # without an id there is no telling which split they are in
        raise ValueError(f"versions.json names cases that are not in index.json: {sorted(unknown)}")
    scanner_version = adapter.version()

    results: list[VersionResult] = []
    errors: dict[str, str] = {}
    for after, before in sorted(versions.items(), key=lambda pair: index[pair[0]]):
        case_id = index[after]
        if case_id not in wanted:
            continue
        # Copies on their own, so the scanner cannot walk up to index.json.
        with tempfile.TemporaryDirectory() as scratch:
            try:
                for name in (before, after):
                    shutil.copytree(snapshots / "cases" / name, Path(scratch) / name)
                before_id = index[before]
                verdict = compare(adapter, Path(scratch) / before, Path(scratch) / after, timeout)
            except Exception as exc:  # any failure is recorded, and the run goes on
                errors[case_id] = f"{type(exc).__name__}: {exc}"
                continue
        result = ScanResult(
            case_id, adapter.name, scanner_version, verdict.flagged, verdict.findings
        )
        results.append(VersionResult(before_id, result))
    return results, errors


def main(argv: list[str]) -> int:
    logging.basicConfig(level=logging.INFO)
    parser = argparse.ArgumentParser(prog="python -m baselines.guard_versions")
    parser.add_argument("snapshots", type=Path, nargs="?", default=ROOT / "build" / "snapshots")
    parser.add_argument(
        "output", type=Path, nargs="?", default=ROOT / "build" / "runs" / "versions"
    )
    parser.add_argument("--split", choices=(*Split, "all"), default=Split.DEV.value)
    args = parser.parse_args(argv)
    adapter = GuardAdapter()
    if not adapter.executable.exists():
        log.error("%s not found; run `make guard-env` first", adapter.executable)
        return 1

    splits = [split.value for split in Split if args.split in (split.value, "all")]
    cases = load_labels(ROOT / "corpus" / "labels.yaml")
    wanted = {case.id for case in cases if case.split.value in splits}
    path = args.output / f"{adapter.name}.json"
    path.unlink(missing_ok=True)  # a run that stops must not leave an older result to be scored
    results, errors = run_pairs(adapter, args.snapshots, wanted)

    args.output.mkdir(parents=True, exist_ok=True)
    run = {"splits": splits, "results": [r.to_dict() for r in results], "errors": errors}
    path.write_text(json.dumps(run, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    log.info("%s: %d pairs compared, %d failed; %s", args.split, len(results), len(errors), path)
    return 1 if errors or not results else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
