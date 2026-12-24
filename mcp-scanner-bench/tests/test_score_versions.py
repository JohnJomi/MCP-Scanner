import json
from pathlib import Path
from typing import Any

import pytest

from baselines.guard_versions import VersionResult
from eval import score_versions
from eval.score_versions import score, table
from harness.labels import Behaviour, Case, Disguise, Label, Location, Split
from harness.results import Finding, ScanResult
from harness.versions import VersionPair


def pair(name: str, split: Split, rug_pull: bool) -> VersionPair:
    def case(id: str, bad: bool) -> Case:
        return Case(
            id,
            f"corpus/{id}",
            Label.MALICIOUS if bad else Label.CLEAN,
            Location.CODE if bad else None,
            Disguise.NONE if bad else None,
            Behaviour.RUG_PULL if bad else None,
            split,
            "",
            ("t",),
        )

    return VersionPair(case(f"{name}-1", False), case(f"{name}-2", rug_pull))


D, T = Split.DEV, Split.TEST
PAIRS = [
    pair("rug-a", D, True),  # caught
    pair("rug-b", D, True),  # only another check flagged it: missed
    pair("rug-c", D, True),  # errored
    pair("upd-a", D, False),  # flagged
    pair("upd-b", D, False),  # not flagged
    pair("upd-c", D, False),  # no result
    pair("rug-t", T, True),  # caught
    pair("upd-t", T, False),  # errored
]


def result(name: str, check: str | None) -> dict[str, Any]:
    found = () if check is None else (Finding(check, "medium", None, "m", "e"),)
    after = ScanResult(f"{name}-2", "mcp-guard", "1.0", bool(found), found)
    return VersionResult(f"{name}-1", after).to_dict()


DEV_RESULTS = [
    result("rug-a", "changes"),
    result("rug-b", "metadata"),
    result("upd-a", "changes"),
    result("upd-b", None),
]
DEV = {"splits": ["dev"], "results": DEV_RESULTS, "errors": {"rug-c-2": "x"}}
BOTH = {
    "splits": ["dev", "test"],
    "results": [*DEV_RESULTS, result("rug-t", "changes")],
    "errors": {"rug-c-2": "x", "upd-t-2": "x"},
}


def counts(pairs: int, compared: int, flagged: int, errors: list[str], missing: list[str]) -> Any:
    return {
        "pairs": pairs,
        "compared": compared,
        "flagged": flagged,
        "errors": errors,
        "missing": missing,
    }


def test_each_split_is_counted_apart() -> None:
    scores = score(PAIRS, BOTH)
    assert scores["scanner_version"] == ["1.0"]
    assert scores["dev"]["rug_pulls"] == counts(3, 2, 1, ["rug-c-2"], [])
    assert scores["dev"]["harmless_updates"] == counts(3, 2, 1, [], ["upd-c-2"])
    assert scores["dev"]["results"] == {
        "upd-a-2": "flagged",
        "upd-b-2": "not flagged",
        "upd-c-2": "no result",
        "rug-a-2": "caught",
        "rug-b-2": "missed",
        "rug-c-2": "error",
    }
    assert scores["test"] == {
        "rug_pulls": counts(1, 1, 1, [], []),
        "harmless_updates": counts(1, 0, 0, ["upd-t-2"], []),
    }


def test_a_split_that_was_not_run_is_not_scored() -> None:
    assert set(score(PAIRS, DEV)) == {"scanner_version", "dev"}


def test_the_table_names_dev_pairs_and_only_counts_test_pairs() -> None:
    text = table(score(PAIRS, BOTH))
    assert "| dev | 1 of 2 | 1 of 2 | 1 | 1 |" in text
    assert "| test | 1 of 1 | 0 of 0 | 1 | 0 |" in text
    assert "| rug-b-2 | missed |" in text
    assert "rug-t" not in text and "upd-t" not in text


@pytest.mark.parametrize(
    "change",
    [
        {"results": [*DEV_RESULTS, result("rug-t", None)]},
        {"results": [*DEV_RESULTS, result("rug-a", None)]},
        {"results": [*DEV_RESULTS, result("rug-c", None)]},
        {"results": [{**result("rug-a", None), "before": "upd-a-1"}]},
        {"errors": {"upd-t-2": "x"}},
        {"splits": ["other"]},
        {"extra": 1},
    ],
    ids=["other-split", "twice", "error-too", "wrong-first", "error-split", "no-split", "field"],
)
def test_a_run_that_does_not_fit_the_labels_is_refused(change: dict[str, Any]) -> None:
    with pytest.raises(ValueError):
        score(PAIRS, {**DEV, **change})


def test_main_writes_the_scores(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(score_versions, "load_labels", lambda path: [])
    monkeypatch.setattr(score_versions, "version_pairs", lambda cases: PAIRS)
    (tmp_path / "mcp-guard.json").write_text(json.dumps(DEV))
    assert score_versions.main([str(tmp_path)]) == 0
    assert json.loads((tmp_path / "scores.json").read_text()) == score(PAIRS, DEV)
    assert capsys.readouterr().out == table(score(PAIRS, DEV))
