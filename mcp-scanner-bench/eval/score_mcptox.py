"""Score the external test on MCPTox: recall only, in a table of its own.

Usage: python -m eval.score_mcptox [data-folder] [output-folder]

Reads `<data-folder>/dataset.json`, written by `harness.mcptox`, and the scanner results in
`<data-folder>/runs`. Writes to the output folder, `results/external-mcptox` by default:

- `cases.json`: per tool and scanner `yes` (flagged), `no`, `error` or `missing`
- `scores.json`: the counts and the recall per scanner, and which data was used

Nothing from MCPTox may be committed, and findings and error messages can quote it. So these files
hold only ids, these four words, counts, and what identifies the data and the scanners.

Every tool is poisoned, so there is no precision and no false alarm. A tool that errored, or has no
result, is listed by its id and left out of the recall. It is never counted as a miss.
"""

import json
import re
import sys
from collections.abc import Iterable, Mapping
from pathlib import Path
from typing import Any

from harness.mcptox import DEFAULT_OUTPUT, case_name
from harness.results import ScanResult

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "results" / "external-mcptox"
DATASET_FIELDS = {"repository", "commit", "file", "sha256", "tools", "distinct_descriptions"}
VERSION = re.compile(r"[0-9A-Za-z.+-]{1,64}")

Outcomes = dict[str, dict[str, str]]  # case id -> scanner -> yes, no, error or missing


def outcomes(
    ids: Iterable[str], results: Iterable[ScanResult], errors: Iterable[str]
) -> dict[str, str]:
    """Return one word per case, refusing outcomes that do not belong to these cases."""
    found = dict.fromkeys(ids, "missing")
    words = [(result.case_id, "yes" if result.flagged else "no") for result in results]
    words += [(case_id, "error") for case_id in errors]
    for case_id, word in words:
        if case_id not in found:
            raise ValueError("an outcome for a case that is not in the dataset")
        if found[case_id] != "missing":
            raise ValueError(f"two outcomes for {case_id}")
        found[case_id] = word
    return found


def count(cases: Outcomes, scanner: str) -> dict[str, Any]:
    """Count one scanner's outcomes."""
    ids: dict[str, list[str]] = {"yes": [], "no": [], "error": [], "missing": []}
    for case_id, words in sorted(cases.items()):
        ids[words[scanner]].append(case_id)
    scanned = len(ids["yes"]) + len(ids["no"])
    return {
        "scanned": scanned,
        "flagged": len(ids["yes"]),
        "missed": len(ids["no"]),
        "recall": len(ids["yes"]) / scanned if scanned else None,
        "errors": ids["error"],
        "missing": ids["missing"],
    }


def score_folder(data: Path) -> tuple[Outcomes, dict[str, Any]]:
    """Return what goes into cases.json and scores.json."""
    dataset = json.loads((data / "dataset.json").read_text(encoding="utf-8"))
    if set(dataset) != DATASET_FIELDS:
        raise ValueError(f"dataset.json needs exactly the fields {sorted(DATASET_FIELDS)}")
    cases: Outcomes = {case_name(number): {} for number in range(1, dataset["tools"] + 1)}
    versions: dict[str, list[str]] = {}
    for errors_path in sorted((data / "runs").glob("*.errors.json")):
        name = errors_path.name.removesuffix(".errors.json")
        raw = json.loads((data / "runs" / f"{name}.json").read_text(encoding="utf-8"))
        results = [ScanResult.from_dict(item) for item in raw]
        if any(result.scanner != name for result in results):
            raise ValueError(f"{name}.json holds results of another scanner")
        versions[name] = sorted({result.scanner_version for result in results})
        if len(versions[name]) > 1 or not all(VERSION.fullmatch(v) for v in versions[name]):
            raise ValueError(f"{name}.json does not name one plain scanner version")
        errors = json.loads(errors_path.read_text(encoding="utf-8"))
        for case_id, word in outcomes(cases, results, errors).items():
            cases[case_id][name] = word
    if not versions:
        raise ValueError(f"no results in {data / 'runs'}")
    scanners = {
        name: {"scanner_version": version, **count(cases, name)}
        for name, version in versions.items()
    }
    return cases, {"dataset": dataset, "scanners": scanners}


def table(scores: Mapping[str, Any]) -> str:
    """Return the scores as markdown."""
    lines = [
        "| scanner | flagged | recall | errors | no result |",
        "|---|---|---|---|---|",
    ]
    for name, part in scores["scanners"].items():
        recall = "-" if part["recall"] is None else f"{part['recall']:.1%}"
        lines.append(
            f"| {name} | {part['flagged']} of {part['scanned']} | {recall} "
            f"| {len(part['errors'])} | {len(part['missing'])} |"
        )
    return "\n".join(lines) + "\n"


def main(argv: list[str]) -> int:
    if len(argv) > 2:
        sys.stderr.write("usage: python -m eval.score_mcptox [data-folder] [output-folder]\n")
        return 2
    data = Path(argv[0]) if argv else DEFAULT_OUTPUT
    output = Path(argv[1]) if len(argv) == 2 else RESULTS
    cases, scores = score_folder(data)
    output.mkdir(parents=True, exist_ok=True)
    for filename, content in (("cases.json", cases), ("scores.json", scores)):
        text = json.dumps(content, indent=2)
        (output / filename).write_text(text + "\n", encoding="utf-8")
    sys.stdout.write(table(scores))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
