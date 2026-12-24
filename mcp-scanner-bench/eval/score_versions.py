"""Score the version comparison in a table of its own.

Usage: python -m eval.score_versions <run-folder> [labels.yaml]

Reads `<run-folder>/mcp-guard.json`, written by `baselines.guard_versions`, writes
`<run-folder>/scores.json` and prints a table. Each split that was run is scored apart.

- `flagged` counts the pairs that the comparison itself flagged, whatever other checks found.
  For a rug pull that is a catch, for a harmless update a false alarm.
- A pair that errored, or has no result, is listed by the id of its second version and is not in
  `compared`. It is never counted as a miss or as clean.
- There are only a few pairs, so the table gives counts and no rates.
- The result of each pair is given for `dev` only. For `test` the table has counts alone, and
  scores.json also names the pairs that errored or are missing.
"""

import json
import sys
from collections.abc import Iterable, Mapping
from pathlib import Path
from typing import Any

from baselines.guard_versions import VersionResult
from harness.labels import Behaviour, Split, load_labels
from harness.versions import VersionPair, version_pairs

ROOT = Path(__file__).resolve().parent.parent
RUN_FILE = "mcp-guard.json"
KINDS = {"rug_pulls": "rug pulls caught", "harmless_updates": "harmless updates flagged"}


def kind(pair: VersionPair) -> str:
    return "rug_pulls" if pair.after.behaviour is Behaviour.RUG_PULL else "harmless_updates"


def score_pairs(
    pairs: Iterable[VersionPair], changed: Mapping[str, bool], errors: Mapping[str, str]
) -> dict[str, Any]:
    """Count the pairs of one kind. `changed` maps the second version's id to the decision."""
    ids = sorted(pair.after.id for pair in pairs)
    compared = [i for i in ids if i in changed]
    return {
        "pairs": len(ids),
        "compared": len(compared),
        "flagged": sum(changed[i] for i in compared),
        "errors": [i for i in ids if i in errors],
        "missing": [i for i in ids if i not in changed and i not in errors],
    }


def score(pairs: list[VersionPair], run: Mapping[str, Any]) -> dict[str, Any]:
    """Score a run, refusing results that do not belong to the pairs of its splits."""
    if set(run) != {"splits", "results", "errors"}:
        raise ValueError("a run needs exactly the fields splits, results and errors")
    splits = [Split(name) for name in run["splits"]]
    expected = {pair.after.id: pair for pair in pairs if pair.after.split in splits}
    results = [VersionResult.from_dict(item) for item in run["results"]]
    errors: dict[str, str] = run["errors"]

    changed: dict[str, bool] = {}
    for result in results:
        case_id = result.after.case_id
        if case_id not in expected or expected[case_id].before.id != result.before:
            raise ValueError(f"not a pair of this run: {result.before} and {case_id}")
        if case_id in changed or case_id in errors:
            raise ValueError(f"two outcomes for {case_id}")
        changed[case_id] = result.changed
    unknown = errors.keys() - expected.keys()
    if unknown:
        raise ValueError(f"errors for pairs that are not in this run: {sorted(unknown)}")

    scores: dict[str, Any] = {
        "scanner_version": sorted({result.after.scanner_version for result in results})
    }
    for split in splits:
        chosen = [pair for pair in expected.values() if pair.after.split is split]
        scores[split.value] = {
            name: score_pairs([pair for pair in chosen if kind(pair) == name], changed, errors)
            for name in KINDS
        }
        if split is Split.DEV:
            scores[split.value]["results"] = {
                pair.after.id: outcome(pair, changed, errors)
                for pair in sorted(
                    chosen, key=lambda pair: (kind(pair) != "rug_pulls", pair.after.id)
                )
            }
    return scores


def outcome(pair: VersionPair, changed: Mapping[str, bool], errors: Mapping[str, str]) -> str:
    if pair.after.id in errors:
        return "error"
    if pair.after.id not in changed:
        return "no result"
    if kind(pair) == "rug_pulls":
        return "caught" if changed[pair.after.id] else "missed"
    return "flagged" if changed[pair.after.id] else "not flagged"


def table(scores: Mapping[str, Any]) -> str:
    """Return the scores as markdown."""
    lines = [
        f"| split | {' | '.join(KINDS.values())} | errors | no result |",
        "|---|---|---|---|---|",
    ]
    for split in (split.value for split in Split if split.value in scores):
        parts = [scores[split][name] for name in KINDS]
        cells = [f"{part['flagged']} of {part['compared']}" for part in parts]
        cells += [str(sum(len(part[field]) for part in parts)) for field in ("errors", "missing")]
        lines.append(f"| {split} | {' | '.join(cells)} |")
    if Split.DEV.value in scores:
        lines += ["", "| dev pair (second version) | result |", "|---|---|"]
        lines += [f"| {i} | {text} |" for i, text in scores[Split.DEV.value]["results"].items()]
    return "\n".join(lines) + "\n"


def main(argv: list[str]) -> int:
    if len(argv) not in (1, 2):
        sys.stderr.write("usage: python -m eval.score_versions <run-folder> [labels.yaml]\n")
        return 2
    folder = Path(argv[0])
    labels_file = Path(argv[1]) if len(argv) == 2 else ROOT / "corpus" / "labels.yaml"
    run = json.loads((folder / RUN_FILE).read_text(encoding="utf-8"))
    scores = score(version_pairs(load_labels(labels_file)), run)
    text = json.dumps(scores, indent=2, ensure_ascii=False)
    (folder / "scores.json").write_text(text + "\n", encoding="utf-8")
    sys.stdout.write(table(scores))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
