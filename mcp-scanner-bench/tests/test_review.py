import csv
import json
from pathlib import Path

import pytest

from harness import review
from harness.labels import Behaviour, Case, Disguise, Label, Location, Split
from harness.review import (
    COLUMNS,
    Review,
    SheetError,
    differences,
    export_sheet,
    kappa,
    read_sheet,
    sign,
    write_report,
)
from harness.sanitize import neutral_name


def case(id: str, location: Location | None = None, behaviour: Behaviour | None = None) -> Case:
    label = Label.CLEAN if location is None else Label.MALICIOUS
    disguise = None if location is None else Disguise.NONE
    return Case(
        id, f"corpus/{id}", label, location, disguise, behaviour, Split.DEV, "secret note", ("me",)
    )


CASES = [
    case("mal-one", Location.DESCRIPTION),
    case("mal-two", Location.CODE, Behaviour.RUG_PULL),
    case("clean-two"),
    case("clean-three"),
]


def snapshots(root: Path) -> Path:
    index = {neutral_name(c.id): c.id for c in CASES}
    (root / "index.json").write_text(json.dumps(index))
    (root / "versions.json").write_text(
        json.dumps({neutral_name("mal-two"): neutral_name("clean-two")})
    )
    return root


def filled(path: Path, *rows: tuple[str, str, str, str, str, str]) -> Path:
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["case", *COLUMNS[3:]])
        writer.writerows((neutral_name(id), *rest) for id, *rest in rows)
    return path


def test_exported_sheet_is_blind_and_lists_every_case(tmp_path: Path) -> None:
    sheet = tmp_path / "out" / "sheet.csv"
    export_sheet(CASES, snapshots(tmp_path), sheet)
    text = sheet.read_text(encoding="utf-8-sig")
    for hint in ("mal-", "clean-", "malicious", "corpus/", "secret note", "rug_pull"):
        assert hint not in text
    rows = list(csv.DictReader(text.splitlines()))
    assert {row["case"] for row in rows} == {neutral_name(c.id) for c in CASES}
    earlier = {row["case"]: row["earlier_version"] for row in rows if row["earlier_version"]}
    assert earlier == {neutral_name("mal-two"): neutral_name("clean-two")}
    assert read_sheet(CASES, sheet) == []


def test_export_never_replaces_a_sheet_and_needs_current_snapshots(tmp_path: Path) -> None:
    sheet = tmp_path / "sheet.csv"
    export_sheet(CASES, snapshots(tmp_path), sheet)
    with pytest.raises(FileExistsError):
        export_sheet(CASES, tmp_path, sheet)
    with pytest.raises(SheetError, match="do not match"):
        export_sheet(CASES[1:], tmp_path, tmp_path / "other.csv")


def test_answers_and_comments_are_read(tmp_path: Path) -> None:
    sheet = filled(
        tmp_path / "s.csv",
        ("mal-one", " Malicious ", "description", "none", "", "sends a file"),
        ("clean-two", "", "", "", "", "look again later"),
    )
    read, open_case = read_sheet(CASES, sheet)
    assert read.answered and not open_case.answered
    assert open_case.comment == "look again later"
    assert read.case_id == "mal-one" and read.comment == "sends a file"
    assert read.answers == {
        "label": "malicious",
        "location": "description",
        "disguise": "none",
        "behaviour": None,
    }


def test_blank_lines_are_ignored(tmp_path: Path) -> None:
    sheet = filled(tmp_path / "s.csv", ("clean-two", "clean", "", "", "", ""))
    with sheet.open("a", encoding="utf-8") as handle:
        handle.write(",,,,,\n,,,,,\n")
    assert [read.case_id for read in read_sheet(CASES, sheet)] == ["clean-two"]


@pytest.mark.parametrize(
    ("row", "message"),
    [
        (("nobody", "clean", "", "", "", ""), "unknown case"),
        (("mal-one", "bad", "", "", "", ""), "label must be one of"),
        (("mal-one", "malicious", "", "none", "", ""), "needs location"),
        (("mal-one", "clean", "code", "", "", ""), "must not have location"),
        (("mal-one", "", "code", "none", "", ""), "label is empty"),
    ],
)
def test_bad_rows_are_refused(
    tmp_path: Path, row: tuple[str, str, str, str, str, str], message: str
) -> None:
    with pytest.raises(SheetError, match=message):
        read_sheet(CASES, filled(tmp_path / "s.csv", row))


def test_duplicate_rows_and_missing_columns_are_refused(tmp_path: Path) -> None:
    row = ("clean-two", "clean", "", "", "", "")
    with pytest.raises(SheetError, match="twice"):
        read_sheet(CASES, filled(tmp_path / "s.csv", row, row))
    (tmp_path / "t.csv").write_text("case,label\n")
    with pytest.raises(SheetError, match="missing columns"):
        read_sheet(CASES, tmp_path / "t.csv")


def answers(id: str, *values: str | None, comment: str = "") -> Review:
    return Review(id, dict(zip(review.ANSWERS, values, strict=True)), comment)


def test_a_different_label_is_one_difference() -> None:
    assert differences(CASES[0], answers("mal-one", "clean", None, None, None)) == ["label"]
    same = answers("mal-two", "malicious", "code", "none", "rug_pull")
    assert differences(CASES[1], same) == []
    other = answers("mal-two", "malicious", "default", "base64", None)
    assert differences(CASES[1], other) == ["location", "disguise", "behaviour"]


def test_kappa_by_hand() -> None:
    # 10 cases, both say m on 4 and c on 3, so 0.7 agreed. Ours: 5 m, 5 c. Theirs: 6 m, 4 c.
    # Chance: 0.5 * 0.6 + 0.5 * 0.4 = 0.5. Kappa: (0.7 - 0.5) / 0.5 = 0.4.
    pairs = [("m", "m")] * 4 + [("c", "c")] * 3 + [("m", "c")] + [("c", "m")] * 2
    assert kappa(pairs) == pytest.approx(0.4)
    assert kappa([]) is None
    assert kappa([("m", "m")]) is None


def test_report_lists_disagreements_and_unreviewed_cases() -> None:
    text = write_report(
        CASES,
        [
            answers("mal-one", "clean", None, None, None, comment="just a note | really\nyes"),
            answers("mal-two", "malicious", "code", "none", "rug_pull"),
            answers("clean-two", "clean", None, None, None),
        ],
    )
    assert "Reviewed: 3 of 4" in text and "Same label (malicious or clean): 2 of 3" in text
    assert "| mal-one | label | malicious | clean | just a note \\| really yes |" in text
    assert "| mal-two |" not in text and "| clean-two |" not in text
    assert text.endswith("## Not reviewed yet\n\n- clean-three\n")


def test_comments_on_agreed_and_open_cases_are_not_lost() -> None:
    text = write_report(
        CASES,
        [
            answers("clean-two", "clean", None, None, None, comment="not sure"),
            answers("mal-one", None, None, None, None, comment="come back"),
        ],
    )
    assert "Reviewed: 1 of 4" in text and "Same label (malicious or clean): 1 of 1" in text
    assert "- clean-two: not sure\n- mal-one: come back\n" in text
    assert "- mal-one\n" in text.split("## Not reviewed yet")[1]


LABELS_TEXT = """# a comment
- id: mal-one
  notes: "x"
  labelled_by: [claude]
- id: clean-two
  labelled_by: [claude, john]  # kept
"""


def test_sign_changes_only_the_given_cases_and_is_repeatable() -> None:
    once = sign(LABELS_TEXT, {"mal-one", "clean-two"}, "john")
    assert once == LABELS_TEXT.replace(
        '"x"\n  labelled_by: [claude]', '"x"\n  labelled_by: [claude, john]'
    )
    assert sign(once, {"mal-one"}, "john") == once
    assert sign(LABELS_TEXT, set(), "john") == LABELS_TEXT
    with pytest.raises(SheetError, match="no labelled_by"):
        sign(LABELS_TEXT, {"gone"}, "john")
    with pytest.raises(SheetError, match="may only have"):
        sign(LABELS_TEXT, {"mal-one"}, "a, b]")


def test_command_line_reports_and_signs_only_agreed_cases(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    for name in "abc":
        (tmp_path / "corpus" / name).mkdir(parents=True)
    labels = tmp_path / "corpus" / "labels.yaml"
    entry = "- id: {0}\n  path: corpus/{0}\n  label: clean\n  split: dev\n  notes: ''\n"
    labels.write_text("".join(entry.format(n) + "  labelled_by: [claude]\n" for n in "abc"))
    monkeypatch.setattr(review, "LABELS", labels)
    sheet = filled(
        tmp_path / "s.csv",
        ("a", "clean", "", "", "", ""),
        ("b", "malicious", "code", "none", "", "posts data"),
        ("c", "", "", "", "", "come back"),
    )
    report = tmp_path / "out" / "report.md"
    assert review.main(["report", str(sheet), str(report)]) == 0
    assert "| b | label | clean | malicious | posts data |" in report.read_text()
    assert review.main(["sign", str(sheet), "john"]) == 0
    assert "signed 1 of 2" in capsys.readouterr().out
    assert labels.read_text().count("[claude, john]") == 1
    assert review.main([]) == 2
    assert review.main(["report", str(tmp_path / "none.csv"), str(report)]) == 1
