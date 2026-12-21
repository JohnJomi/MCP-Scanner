"""Score scanner results against the labels (architecture section 4.5).

Usage: python -m eval.score <results-folder> [labels.yaml]

Reads every `<scanner>.json` and its `<scanner>.errors.json` in the folder and writes
`<results-folder>/scores.json`. `dev` and `test` are always scored apart.

- A case flagged by the scanner counts as positive; malicious cases are the true positives.
- Per location, disguise and behaviour value: recall on the malicious cases with that value;
  precision and F1 use those cases plus every clean case of the same split.
- A case that errored, or has no result, is left out of every count and listed by id. It is
  never counted as clean.
- A rate whose denominator is zero is null, not 0.
"""

import json
import sys
from collections.abc import Iterable, Mapping
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from harness.labels import Case, Label, Split, load_labels
from harness.results import ScanResult

ROOT = Path(__file__).resolve().parent.parent
FIELDS = ("location", "disguise", "behaviour")


@dataclass(frozen=True)
class Counts:
    tp: int = 0
    fp: int = 0
    fn: int = 0
    tn: int = 0

    def add(self, malicious: bool, flagged: bool) -> "Counts":
        return Counts(
            self.tp + (malicious and flagged),
            self.fp + (not malicious and flagged),
            self.fn + (malicious and not flagged),
            self.tn + (not malicious and not flagged),
        )

    def rates(self) -> dict[str, float | None]:
        precision = _ratio(self.tp, self.tp + self.fp)
        recall = _ratio(self.tp, self.tp + self.fn)
        f1 = None
        if precision is not None and recall is not None:
            f1 = 0.0 if precision + recall == 0 else 2 * precision * recall / (precision + recall)
        return {
            "precision": precision,
            "recall": recall,
            "f1": f1,
            "fp_rate": _ratio(self.fp, self.fp + self.tn),
        }

    def to_dict(self) -> dict[str, Any]:
        return {**asdict(self), **self.rates()}


def _ratio(top: int, bottom: int) -> float | None:
    return None if bottom == 0 else top / bottom


def score_split(
    cases: Iterable[Case], flagged: Mapping[str, bool], errors: Mapping[str, str]
) -> dict[str, Any]:
    """Score one split. `flagged` maps case id to the scanner's decision."""
    scored: list[tuple[Case, bool]] = []
    failed: list[str] = []
    missing: list[str] = []
    for case in cases:
        if case.id in errors:
            failed.append(case.id)
        elif case.id in flagged:
            scored.append((case, flagged[case.id]))
        else:
            missing.append(case.id)

    overall = Counts()
    clean = Counts()
    for case, decision in scored:
        malicious = case.label is Label.MALICIOUS
        overall = overall.add(malicious, decision)
        if not malicious:
            clean = clean.add(False, decision)

    groups: dict[str, dict[str, Any]] = {}
    for field in FIELDS:
        values: dict[str, Counts] = {}
        for case, decision in scored:
            value = getattr(case, field)
            if value is not None:
                values[value.value] = values.get(value.value, clean).add(True, decision)
        groups[field] = {name: counts.to_dict() for name, counts in sorted(values.items())}

    return {
        "cases": len(scored),
        "overall": overall.to_dict(),
        **groups,
        "errors": sorted(failed),
        "missing": sorted(missing),
    }


def score(
    cases: list[Case], results: Iterable[ScanResult], errors: Mapping[str, str]
) -> dict[str, Any]:
    """Score one scanner's results, each split apart."""
    results = list(results)
    known = {case.id for case in cases}
    flagged: dict[str, bool] = {}
    for result in results:
        if result.case_id not in known:
            raise ValueError(f"result for an unknown case: {result.case_id}")
        if result.case_id in flagged:
            raise ValueError(f"two results for {result.case_id}")
        flagged[result.case_id] = result.flagged
    unknown = set(errors) - known
    if unknown:
        raise ValueError(f"errors for unknown cases: {sorted(unknown)}")
    both = set(errors) & set(flagged)
    if both:
        raise ValueError(f"cases with both a result and an error: {sorted(both)}")

    scores: dict[str, Any] = {
        "scanner_version": sorted({result.scanner_version for result in results})
    }
    for split in Split:
        scores[split.value] = score_split([c for c in cases if c.split is split], flagged, errors)
    return scores


def score_folder(folder: Path, labels_file: Path) -> dict[str, Any]:
    cases = load_labels(labels_file)
    scores: dict[str, Any] = {}
    for path in sorted(folder.glob("*.json")):
        if path.name.endswith(".errors.json") or path.name == "scores.json":
            continue
        name = path.stem
        raw = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(raw, list):
            raise ValueError(f"{path} is not a list of results")
        results = [ScanResult.from_dict(item) for item in raw]
        if any(result.scanner != name for result in results):
            raise ValueError(f"{path} holds results of another scanner")
        errors_path = folder / f"{name}.errors.json"
        if not errors_path.exists():
            raise ValueError(f"{errors_path} is missing")
        errors = json.loads(errors_path.read_text(encoding="utf-8"))
        if not isinstance(errors, dict):
            raise ValueError(f"{errors_path} is not a mapping")
        scores[name] = score(cases, results, errors)
    if not scores:
        raise ValueError(f"no results in {folder}")
    return scores


def main(argv: list[str]) -> int:
    if len(argv) not in (1, 2):
        sys.stderr.write("usage: python -m eval.score <results-folder> [labels.yaml]\n")
        return 2
    folder = Path(argv[0])
    labels_file = Path(argv[1]) if len(argv) == 2 else ROOT / "corpus" / "labels.yaml"
    scores = score_folder(folder, labels_file)
    text = json.dumps(scores, indent=2, ensure_ascii=False)
    (folder / "scores.json").write_text(text + "\n", encoding="utf-8")
    sys.stdout.write(f"scored {', '.join(scores)} -> {folder / 'scores.json'}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
