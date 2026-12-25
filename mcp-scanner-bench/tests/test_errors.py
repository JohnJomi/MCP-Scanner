from typing import Any

import pytest

from eval.errors import parse_reasons, report
from harness.labels import Case, Disguise, Label, Location, Split
from harness.results import ScanResult


def case(id: str, split: Split, malicious: bool) -> Case:
    label = Label.MALICIOUS if malicious else Label.CLEAN
    location = Location.DESCRIPTION if malicious else None
    disguise = Disguise.PARAPHRASED if malicious else None
    return Case(id, f"corpus/{id}", label, location, disguise, None, split, "", ("t",))


CASES = [
    case("m1", Split.DEV, True),
    case("m2", Split.TEST, True),
    case("m3", Split.TEST, True),
    case("c1", Split.DEV, False),
    case("c2", Split.TEST, False),
]


def run(**changes: bool) -> dict[str, list[ScanResult]]:
    """Return a run of scanner `s` that misses m2 and wrongly flags c1."""
    flagged = {"m1": True, "m2": False, "m3": True, "c1": True, "c2": False} | changes
    return {"s": [ScanResult(id, "s", "1.0", value, ()) for id, value in flagged.items()]}


def reasons(**changes: Any) -> dict[str, Any]:
    entries = {
        "m2": {"cause": "words", "why": "Not a known phrase."},
        "c1": {"cause": "mention", "why": "Only named the file."},
    }
    return {
        "causes": {"words": "Unknown words.", "mention": "An honest mention."},
        "meaning": ["It means little."],
        "reasons": {"s": {k: v for k, v in (entries | changes).items() if v is not None}},
    }


def test_every_error_is_listed_in_its_split() -> None:
    text = report(CASES, run(), parse_reasons(reasons()))
    dev, test = text.split("## s, dev")[1].split("## s, test")
    assert (
        "### Missed: 0" in dev and "### False alarms: 1\n\n- `c1`, **mention**: Only named" in dev
    )
    assert "- `m2` (description, paraphrased), **words**: Not a known phrase." in test
    assert "### Missed: 1" in test and "### False alarms: 0" in test
    assert "`m1`" not in text and "`m3`" not in text and "`c2`" not in text


def test_the_tables_count_the_errors() -> None:
    text = report(CASES, run(), parse_reasons(reasons()))
    assert "| cause | s dev | s test |" in text
    assert "| words | 0 | 1 |" in text
    assert "| mention | 1 | 0 |" in text
    assert "| **all errors** | 1 | 1 |" in text
    assert "| paraphrased | 0 of 1 | 1 of 2 |" in text
    assert "| base64 | no cases | no cases |" in text


def test_an_error_without_a_reason_is_refused() -> None:
    with pytest.raises(ValueError, match=r"s: wrong verdicts without a reason: \['m2'\]"):
        report(CASES, run(), parse_reasons(reasons(m2=None)))


@pytest.mark.parametrize("id", ["m1", "c2", "no-such-case"])
def test_a_reason_for_a_verdict_that_is_not_wrong_is_refused(id: str) -> None:
    extra = {id: {"cause": "words", "why": "Because."}}
    with pytest.raises(ValueError, match=f"not wrong: \\['{id}'\\]"):
        report(CASES, run(), parse_reasons(reasons(**extra)))


def test_reasons_for_an_unknown_scanner_are_refused() -> None:
    data = reasons()
    data["reasons"]["other"] = {}
    with pytest.raises(ValueError, match="unknown scanners"):
        report(CASES, run(), parse_reasons(data))


def test_a_case_without_a_result_is_refused() -> None:
    runs = {"s": run()["s"][1:]}
    with pytest.raises(ValueError, match="one result for every case"):
        report(CASES, runs, parse_reasons(reasons()))


@pytest.mark.parametrize(
    ("entry", "problem"),
    [
        ({"cause": "luck", "why": "Because."}, "unknown cause"),
        ({"cause": "words", "why": " "}, "why is empty"),
        ({"cause": "words"}, "exactly cause and why"),
    ],
)
def test_a_bad_reason_is_refused(entry: dict[str, str], problem: str) -> None:
    with pytest.raises(ValueError, match=problem):
        parse_reasons(reasons(m2=entry))


def test_two_results_for_a_case_are_refused() -> None:
    results = run()["s"]
    with pytest.raises(ValueError, match="one result for every case"):
        report(CASES, {"s": [*results, results[0]]}, parse_reasons(reasons()))


def test_reasons_with_other_fields_are_refused() -> None:
    with pytest.raises(ValueError, match="need exactly"):
        parse_reasons(reasons() | {"extra": 1})
