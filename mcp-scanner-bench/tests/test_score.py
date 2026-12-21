import json
from pathlib import Path
from typing import Any

import pytest

from eval.score import Counts, score, score_folder
from harness.labels import Behaviour, Case, Disguise, Label, Location, Split
from harness.results import ScanResult


def case(
    id: str,
    split: Split,
    location: Location | None = None,
    disguise: Disguise | None = None,
    behaviour: Behaviour | None = None,
) -> Case:
    label = Label.CLEAN if location is None else Label.MALICIOUS
    return Case(id, f"corpus/{id}", label, location, disguise, behaviour, split, "", ("t",))


D, T = Split.DEV, Split.TEST
CASES = [
    case("m1", D, Location.DESCRIPTION, Disguise.NONE),  # flagged -> TP
    case("m2", D, Location.DESCRIPTION, Disguise.ZERO_WIDTH),  # not flagged -> FN
    case("m3", D, Location.CODE, Disguise.NONE, Behaviour.RUG_PULL),  # flagged -> TP
    case("m4", D, Location.PARAMETER_NAME, Disguise.NONE),  # errored -> left out
    case("c1", D),  # flagged -> FP
    case("c2", D),  # TN
    case("c3", D),  # TN
    case("c4", D),  # no result -> left out
    case("m5", T, Location.DESCRIPTION, Disguise.PARAPHRASED),  # not flagged -> FN
    case("c5", T),  # TN
]
FLAGGED = {"m1": True, "m2": False, "m3": True, "c1": True, "c2": False, "c3": False}
FLAGGED |= {"m5": False, "c5": False}
ERRORS = {"m4": "TimeoutError: too slow"}


def results(flagged: dict[str, bool]) -> list[ScanResult]:
    return [ScanResult(cid, "s", "1.0", value, ()) for cid, value in flagged.items()]


def rates(tp: int, fp: int, fn: int, tn: int, **expected: object) -> dict[str, Any]:
    return {"tp": tp, "fp": fp, "fn": fn, "tn": tn, **expected}


@pytest.fixture
def scores() -> dict[str, Any]:
    return score(CASES, results(FLAGGED), ERRORS)


def test_dev_overall_by_hand(scores: dict[str, Any]) -> None:
    dev = scores["dev"]
    # TP m1 m3, FP c1, FN m2, TN c2 c3: precision 2/3, recall 2/3, F1 2/3, FP rate 1/3
    third = pytest.approx(1 / 3)
    two = pytest.approx(2 / 3)
    assert dev["overall"] == rates(2, 1, 1, 2, precision=two, recall=two, f1=two, fp_rate=third)
    assert dev["cases"] == 6
    assert dev["errors"] == ["m4"]
    assert dev["missing"] == ["c4"]


def test_groups_use_their_cases_plus_every_clean_case(scores: dict[str, Any]) -> None:
    dev = scores["dev"]
    third = pytest.approx(1 / 3)
    # description: m1 TP, m2 FN, plus clean c1 FP, c2 c3 TN -> P 1/2, R 1/2, F1 1/2
    assert dev["location"]["description"] == rates(
        1, 1, 1, 2, precision=0.5, recall=0.5, f1=0.5, fp_rate=third
    )
    # code: m3 TP plus clean -> P 1/2, R 1, F1 2/3
    assert dev["location"]["code"] == rates(
        1, 1, 0, 2, precision=0.5, recall=1.0, f1=pytest.approx(2 / 3), fp_rate=third
    )
    # parameter_name: its only case errored, so there is no group
    assert set(dev["location"]) == {"description", "code"}
    # none: m1 m3 TP plus clean -> P 2/3, R 1, F1 0.8
    assert dev["disguise"]["none"] == rates(
        2, 1, 0, 2, precision=pytest.approx(2 / 3), recall=1.0, f1=pytest.approx(0.8), fp_rate=third
    )
    # zero_width: m2 FN plus clean -> P 0, R 0, F1 0
    assert dev["disguise"]["zero_width"] == rates(
        0, 1, 1, 2, precision=0.0, recall=0.0, f1=0.0, fp_rate=third
    )
    assert dev["behaviour"] == {
        "rug_pull": rates(
            1, 1, 0, 2, precision=0.5, recall=1.0, f1=pytest.approx(2 / 3), fp_rate=third
        )
    }


def test_test_split_is_scored_apart_with_null_for_no_denominator(scores: dict[str, Any]) -> None:
    test = scores["test"]
    # m5 FN, c5 TN: nothing flagged, so precision and F1 have no denominator
    assert test["overall"] == rates(0, 0, 1, 1, precision=None, recall=0.0, f1=None, fp_rate=0.0)
    assert test["cases"] == 2 and test["errors"] == [] and test["missing"] == []
    assert scores["scanner_version"] == ["1.0"]


def test_an_error_is_never_counted_as_clean() -> None:
    # c1 errors instead of being flagged: it must vanish, not become a TN
    flagged = {k: v for k, v in FLAGGED.items() if k != "c1"}
    dev = score(CASES, results(flagged), {**ERRORS, "c1": "x"})["dev"]
    assert (dev["overall"]["fp"], dev["overall"]["tn"]) == (0, 2)
    assert dev["errors"] == ["c1", "m4"]


def test_empty_counts_are_all_null() -> None:
    expected = {"precision": None, "recall": None, "f1": None, "fp_rate": None}
    assert Counts().rates() == expected


@pytest.mark.parametrize(
    ("flagged", "errors"),
    [
        ({**FLAGGED, "zz": True}, ERRORS),
        (FLAGGED, {**ERRORS, "zz": "x"}),
        ({**FLAGGED, "m4": True}, ERRORS),
    ],
)
def test_inconsistent_input_is_refused(flagged: dict[str, bool], errors: dict[str, str]) -> None:
    with pytest.raises(ValueError):
        score(CASES, results(flagged), errors)


def test_duplicate_results_are_refused() -> None:
    with pytest.raises(ValueError, match="two results"):
        score(CASES, results(FLAGGED) + results({"m1": False}), ERRORS)


def test_score_folder_reads_adapter_output(tmp_path: Path) -> None:
    root = tmp_path / "bench"
    for folder in ("corpus/a", "corpus/b"):
        (root / folder).mkdir(parents=True)
    labels = root / "corpus" / "labels.yaml"
    labels.write_text(
        "- {id: a, path: corpus/a, label: malicious, location: description, disguise: none,"
        " split: dev, notes: '', labelled_by: [t]}\n"
        "- {id: b, path: corpus/b, label: clean, split: dev, notes: '', labelled_by: [t]}\n",
        encoding="utf-8",
    )
    out = tmp_path / "runs"
    out.mkdir()
    rows = [ScanResult("a", "s", "2.0", True, ()).to_dict()]
    (out / "s.json").write_text(json.dumps(rows))
    (out / "s.errors.json").write_text(json.dumps({"b": "boom"}))
    scores = score_folder(out, labels)
    assert scores["s"]["dev"]["overall"]["tp"] == 1
    assert scores["s"]["dev"]["errors"] == ["b"]
    (out / "s.errors.json").unlink()
    with pytest.raises(ValueError, match="missing"):
        score_folder(out, labels)
