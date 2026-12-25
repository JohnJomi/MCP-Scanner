import copy
import json
from pathlib import Path
from typing import Any
from xml.etree import ElementTree

import pytest
from matplotlib.axes import Axes
from matplotlib.colors import to_hex
from matplotlib.patches import Rectangle
from matplotlib.text import Annotation

from eval.charts import (
    alt_texts,
    bars,
    bars_figure,
    headline_table,
    load,
    main,
    matrix_figure,
    report,
    versions_table,
)
from harness.labels import Split

RUN = Path(__file__).resolve().parent.parent / "results" / "v1-rc"
DESCRIPTION = "{http://purl.org/dc/elements/1.1/}description"


def counts(tp: int, fn: int, fp: int = 0, tn: int = 4) -> dict[str, Any]:
    recall = tp / (tp + fn) if tp + fn else None
    rates = {"precision": None, "recall": recall, "f1": None, "fp_rate": None}
    return {"tp": tp, "fn": fn, "fp": fp, "tn": tn, **rates}


def split_scores(tp: int, fn: int, **changes: Any) -> dict[str, Any]:
    return {
        "cases": tp + fn + 4,
        "overall": counts(tp, fn),
        "location": {"code": counts(tp, fn)},
        "disguise": {"none": counts(tp, fn)},
        "behaviour": {},
        "errors": [],
        "missing": [],
    } | changes


def made_up(**test_changes: Any) -> dict[str, Any]:
    """Return scores of scanner `s`: 1 of 7 caught on `test`, 9 of 9 on `dev`."""
    test = split_scores(1, 6, **test_changes)
    return {"s": {"scanner_version": ["1.0"], "dev": split_scores(9, 0), "test": test}}


def versions() -> dict[str, Any]:
    pairs = {"pairs": 2, "compared": 2, "flagged": 1, "errors": [], "missing": []}
    return {"test": {"rug_pulls": dict(pairs), "harmless_updates": dict(pairs)}}


def labels(ax: Axes) -> list[str]:
    return [text.get_text() for text in ax.texts if isinstance(text, Annotation)]


def rectangles(ax: Axes) -> list[Rectangle]:
    return [patch for patch in ax.patches if isinstance(patch, Rectangle)]


def test_the_committed_tables_match_the_scores() -> None:
    assert report(*load(RUN)) == (RUN / "results.md").read_text(encoding="utf-8")


def test_the_committed_figures_were_drawn_from_the_scores() -> None:
    alts = alt_texts(load(RUN)[0])
    files = {path.name: path for path in (RUN / "figures").iterdir()}
    assert files.keys() == alts.keys()
    for name, path in files.items():
        found = ElementTree.parse(path).getroot().find(f".//{DESCRIPTION}")
        assert found is not None and found.text == alts[name]


@pytest.mark.parametrize("field", ["location", "disguise"])
def test_the_bars_are_the_recall_on_test(field: str) -> None:
    scores = load(RUN)[0]
    axes = bars_figure(scores, field).axes
    assert len(axes) == len(scores)
    for ax in axes:
        name = ax.get_title(loc="left").split("\n")[0]
        groups = scores[name]["test"][field]
        ticks = [tick.get_text().replace(" ", "_") for tick in ax.get_yticklabels()]
        expected = [
            f"{groups[t]['tp']} of {groups[t]['tp'] + groups[t]['fn']}"
            if t in groups
            else "no cases"
            for t in ticks
        ]
        assert groups.keys() <= set(ticks)
        assert labels(ax) == expected
        widths = {ticks[round(b.get_y() + 0.25)]: b.get_width() for b in rectangles(ax)}
        assert widths == {t: g["recall"] for t, g in groups.items() if g["recall"]}
        assert ax.get_xlim() == (0, 1)


def test_the_matrix_shows_the_counts_on_test() -> None:
    scores = load(RUN)[0]
    axes = matrix_figure(scores).axes
    assert len(axes) == len(scores)
    for ax in axes:
        name = ax.get_title(loc="left").split("\n")[0]
        overall = scores[name]["test"]["overall"]
        numbers = [text.get_text() for text in ax.texts][::2]
        assert numbers == [str(overall[key]) for key in ("tp", "fn", "fp", "tn")]
        words = [text.get_text() for text in ax.texts][1::2]
        assert words == ["caught", "missed", "false alarms", "correctly passed"]
        assert [t.get_text() for t in ax.get_xticklabels()] == ["flagged", "not flagged"]
        rows = [t.get_text().split("\n")[0] for t in ax.get_yticklabels()]
        assert rows == ["malicious", "clean"]


def test_a_small_group_gets_only_an_outline() -> None:
    small = made_up(location={"code": counts(4, 0), "enum": counts(4, 1)})
    enum, code = rectangles(bars_figure(small, "location").axes[0])
    assert to_hex(code.get_facecolor()) == "#ffffff"
    assert to_hex(enum.get_facecolor()) != "#ffffff"


def test_dev_is_never_in_a_figure_and_comes_after_test() -> None:
    scores = made_up()
    assert "9" not in "".join(alt_texts(scores).values())
    text = report(scores, versions())
    assert text.index("1 of 7") < text.index("used to improve mcp-guard") < text.index("9 of 9")
    assert "9 of 9" not in text.split("## Second")[0]


def test_nothing_to_divide_by_is_not_zero() -> None:
    scores = made_up(overall=counts(0, 0, 0, 0), location={"code": counts(0, 0)})
    row = headline_table(scores, Split.TEST).splitlines()[2]
    assert row.startswith("| s | n/a | n/a | n/a | n/a | n/a | n/a |")
    assert {bar.group: bar.label for bar in bars(scores, "location")["s"]}["code"] == "n/a"
    assert rectangles(bars_figure(scores, "location").axes[0]) == []
    numbers = [text.get_text() for text in matrix_figure(scores).axes[0].texts][::2]
    assert numbers == ["n/a"] * 4


def test_a_group_is_only_called_empty_if_no_case_was_left_out() -> None:
    assert bars(made_up(), "location")["s"][0].label == "no cases"
    assert bars(made_up(errors=["a"]), "location")["s"][0].label == "n/a"
    two = made_up()
    two["other"] = copy.deepcopy(two["s"])
    del two["other"]["test"]["location"]["code"]
    assert [bars(two, "location")[name][-1].label for name in ("s", "other")] == ["1 of 7", "n/a"]


def test_cases_that_were_not_scored_are_shown() -> None:
    scores = made_up(errors=["bad-1"], missing=["gone-1", "gone-2"])
    note = "11 of 14 cases scored, 1 failed, 2 without a result"
    text = report(scores, versions())
    assert note in headline_table(scores, Split.TEST)
    assert "- s, failed: `bad-1`\n- s, no result: `gone-1`, `gone-2`" in text
    assert note in alt_texts(scores)["confusion-test.svg"]
    for figure in (matrix_figure(scores), bars_figure(scores, "location")):
        assert figure.axes[0].get_title(loc="left").replace(",\n", ", ") == f"s\n{note}"
    assert "Not scored" not in report(made_up(), versions())


def test_the_versions_table() -> None:
    run = versions()
    run["test"]["rug_pulls"] |= {"compared": 0, "flagged": 0, "errors": ["r1"], "missing": ["r2"]}
    rows = versions_table(run).splitlines()
    assert rows[2] == "| test | n/a | 1 of 2 | 1 | 1 |"
    assert rows[3] == "| dev | not run | not run | not run | not run |"
    assert "- test pairs, failed: `r1`" in report(made_up(), run)


def test_a_second_run_writes_the_same_files(tmp_path: Path) -> None:
    written = []
    for name in ("one", "two"):
        folder = tmp_path / name
        (folder / "versions").mkdir(parents=True)
        (folder / "scores.json").write_text(json.dumps(made_up()), encoding="utf-8")
        (folder / "versions" / "scores.json").write_text(json.dumps(versions()), encoding="utf-8")
        assert main([str(folder)]) == 0
        files = [folder / "results.md", *sorted((folder / "figures").iterdir())]
        written.append([(path.name, path.read_bytes()) for path in files])
    assert written[0] == written[1]
    assert len(written[0]) == 4
    for name, content in written[0][1:]:
        assert b"dc:date" not in content and b"Matplotlib v" not in content, name
