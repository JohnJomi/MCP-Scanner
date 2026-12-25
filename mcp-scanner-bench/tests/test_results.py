"""The committed scores must follow from the committed results and the labels."""

import json
from pathlib import Path

import pytest

from eval.errors import report_folder
from eval.score import score_folder
from eval.score_versions import RUN_FILE
from eval.score_versions import score as score_versions
from harness.labels import load_labels
from harness.versions import version_pairs

ROOT = Path(__file__).resolve().parent.parent
LABELS = ROOT / "corpus" / "labels.yaml"
RUN = ROOT / "results" / "v1-rc"


def test_the_scores_match_the_results() -> None:
    committed = json.loads((RUN / "scores.json").read_text(encoding="utf-8"))
    assert score_folder(RUN, LABELS) == committed


@pytest.mark.parametrize("split", ["dev", "test"])
def test_every_scanner_judged_every_case(split: str) -> None:
    committed = json.loads((RUN / "scores.json").read_text(encoding="utf-8"))
    assert set(committed) == {"mcp-guard", "cisco-yara"}
    cases = sum(case.split.value == split for case in load_labels(LABELS))
    for scores in committed.values():
        assert scores[split]["cases"] == cases
        assert scores[split]["errors"] == scores[split]["missing"] == []


def test_the_version_scores_match_the_comparison() -> None:
    folder = RUN / "versions"
    run = json.loads((folder / RUN_FILE).read_text(encoding="utf-8"))
    committed = json.loads((folder / "scores.json").read_text(encoding="utf-8"))
    assert run["splits"] == ["dev", "test"]
    assert score_versions(version_pairs(load_labels(LABELS)), run) == committed


def test_the_error_analysis_matches_the_results_and_reasons() -> None:
    assert report_folder(RUN, LABELS) == (RUN / "errors.md").read_text(encoding="utf-8")
