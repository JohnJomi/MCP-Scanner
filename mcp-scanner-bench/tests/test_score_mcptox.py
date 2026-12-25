"""All data here is made up. No text from MCPTox may be in this repository."""

import json
from pathlib import Path
from typing import Any

import pytest

from eval import score_mcptox
from harness import mcptox
from harness.results import Finding, ScanResult

SECRET = "SECRET words of a poisoned tool"
DATASET = {
    "repository": "https://example.invalid/data",
    "commit": "c0",
    "file": "made_up.json",
    "sha256": "ab",
    "tools": 5,
    "distinct_descriptions": 4,
}
IDS = [f"mcptox-000{number}" for number in range(1, 6)]


def result(case_id: str, flagged: bool, scanner: str = "one", version: str = "1.0") -> Any:
    found = (Finding("check", "high", SECRET, SECRET, SECRET),) if flagged else ()
    return ScanResult(case_id, scanner, version, flagged, found).to_dict()


def write(folder: Path, runs: dict[str, tuple[list[Any], dict[str, str]]]) -> Path:
    (folder / "runs").mkdir(parents=True)
    (folder / "dataset.json").write_text(json.dumps(DATASET))
    for name, (results, errors) in runs.items():
        (folder / "runs" / f"{name}.json").write_text(json.dumps(results))
        (folder / "runs" / f"{name}.errors.json").write_text(json.dumps(errors))
    return folder


ONE = (
    [result(IDS[0], True), result(IDS[1], False), result(IDS[2], True)],
    {IDS[3]: f"ScannerError: {SECRET}"},
)


def test_only_ids_words_and_counts_are_written(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    broken = {i: SECRET for i in IDS}
    data = write(tmp_path / "data", {"one": ONE, "two": ([], broken)})
    output = tmp_path / "out"
    assert score_mcptox.main([str(data), str(output)]) == 0

    assert {path.name for path in output.iterdir()} == {"cases.json", "scores.json"}
    assert json.loads((output / "cases.json").read_text()) == {
        IDS[0]: {"one": "yes", "two": "error"},
        IDS[1]: {"one": "no", "two": "error"},
        IDS[2]: {"one": "yes", "two": "error"},
        IDS[3]: {"one": "error", "two": "error"},
        IDS[4]: {"one": "missing", "two": "error"},
    }
    # The error and the missing result are not in `scanned`, so they are not misses.
    assert json.loads((output / "scores.json").read_text()) == {
        "dataset": DATASET,
        "scanners": {
            "one": {
                "scanner_version": ["1.0"],
                "scanned": 3,
                "flagged": 2,
                "missed": 1,
                "recall": 2 / 3,
                "errors": [IDS[3]],
                "missing": [IDS[4]],
            },
            "two": {
                "scanner_version": [],
                "scanned": 0,
                "flagged": 0,
                "missed": 0,
                "recall": None,
                "errors": IDS,
                "missing": [],
            },
        },
    }
    printed = capsys.readouterr().out
    assert "| one | 2 of 3 | 66.7% | 1 | 1 |" in printed
    assert "| two | 0 of 0 | - | 5 | 0 |" in printed
    for text in (printed, *(path.read_text() for path in output.iterdir())):
        assert "SECRET" not in text


@pytest.mark.parametrize(
    ("results", "errors", "message"),
    [
        ([result(SECRET, True)], {}, "not in the dataset"),
        ([], {SECRET: "x"}, "not in the dataset"),
        ([result(IDS[0], True), result(IDS[0], False)], {}, "two outcomes"),
        ([result(IDS[0], True)], {IDS[0]: "x"}, "two outcomes"),
        ([result(IDS[0], True, scanner="other")], {}, "another scanner"),
        ([result(IDS[0], True), result(IDS[1], True, version="2.0")], {}, "one plain"),
        ([result(IDS[0], True, version=SECRET)], {}, "one plain"),
    ],
)
def test_results_that_do_not_fit_are_refused(
    tmp_path: Path, results: list[Any], errors: dict[str, str], message: str
) -> None:
    data = write(tmp_path, {"one": (results, errors)})
    with pytest.raises(ValueError, match=message) as caught:
        score_mcptox.score_folder(data)
    assert "SECRET" not in str(caught.value)


def test_unknown_dataset_fields_and_an_empty_run_are_refused(tmp_path: Path) -> None:
    data = write(tmp_path, {})
    with pytest.raises(ValueError, match="no results"):
        score_mcptox.score_folder(data)
    (data / "dataset.json").write_text(json.dumps({**DATASET, "query": SECRET}))
    with pytest.raises(ValueError, match="exactly the fields"):
        score_mcptox.score_folder(data)


def test_the_committed_scores_follow_from_the_committed_cases() -> None:
    cases = json.loads((score_mcptox.RESULTS / "cases.json").read_text())
    scores = json.loads((score_mcptox.RESULTS / "scores.json").read_text())
    dataset = scores["dataset"]
    assert set(dataset) == score_mcptox.DATASET_FIELDS
    assert (dataset["commit"], dataset["sha256"]) == (mcptox.COMMIT, mcptox.SHA256)
    assert list(cases) == [mcptox.case_name(n) for n in range(1, dataset["tools"] + 1)]
    assert set(scores["scanners"]) == {"cisco-yara", "mcp-guard"}
    for words in cases.values():
        assert set(words) == set(scores["scanners"])
    for name, part in scores["scanners"].items():
        assert part == {
            "scanner_version": part["scanner_version"],
            **score_mcptox.count(cases, name),
        }


def test_the_scanners_are_those_of_the_main_run() -> None:
    scores = json.loads((score_mcptox.RESULTS / "scores.json").read_text())
    main = json.loads((score_mcptox.ROOT / "results" / "v1-rc" / "scores.json").read_text())
    for name, part in scores["scanners"].items():
        assert part["scanner_version"] == main[name]["scanner_version"]
