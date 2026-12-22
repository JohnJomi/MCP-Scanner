"""Second-labeller review: a blind sheet out, a disagreement report back.

Usage:
  python -m harness.review export <sheet.csv> [snapshots-folder]
  python -m harness.review report <sheet.csv> <report.md>
  python -m harness.review sign <sheet.csv> <reviewer-name>

`export` writes one row per case under its neutral name, with nothing about our label.
`report` compares a filled-in sheet with labels.yaml. `sign` adds the reviewer to `labelled_by`
on the cases where they agree. Instructions for the reviewer: docs/notes/label-review.md.
"""

import csv
import json
import re
import sys
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path

from harness.labels import Behaviour, Case, Disguise, Label, Location, load_labels
from harness.sanitize import neutral_name

ROOT = Path(__file__).resolve().parent.parent
LABELS = ROOT / "corpus" / "labels.yaml"
SNAPSHOTS = ROOT / "build" / "snapshots"

ANSWERS: dict[str, type[StrEnum]] = {
    "label": Label,
    "location": Location,
    "disguise": Disguise,
    "behaviour": Behaviour,
}
COLUMNS = ["case", "folder", "earlier_version", *ANSWERS, "comment"]


class SheetError(ValueError):
    """The sheet cannot be used. The message lists every problem found."""


@dataclass(frozen=True)
class Review:
    """A reviewer's answers for one case. Values are None where the case has no such field."""

    case_id: str
    answers: dict[str, str | None]
    comment: str

    @property
    def answered(self) -> bool:
        """False for a case the reviewer only commented on."""
        return any(self.answers.values())


def ours(case: Case) -> dict[str, str | None]:
    values = {field: getattr(case, field) for field in ANSWERS}
    return {field: None if value is None else str(value) for field, value in values.items()}


def export_sheet(cases: Sequence[Case], snapshots: Path, sheet: Path) -> None:
    """Write the blank sheet, refusing to replace a file that may hold a reviewer's answers."""
    index = json.loads((snapshots / "index.json").read_text(encoding="utf-8"))
    if index != {neutral_name(case.id): case.id for case in cases}:
        raise SheetError("the snapshots do not match labels.yaml; run `make snapshots`")
    versions = json.loads((snapshots / "versions.json").read_text(encoding="utf-8"))
    sheet.parent.mkdir(parents=True, exist_ok=True)
    # utf-8-sig so that spreadsheet programs read the file as UTF-8. Order is by hashed name.
    with sheet.open("x", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, COLUMNS, restval="")
        writer.writeheader()
        for name in sorted(index):
            writer.writerow(
                {
                    "case": name,
                    "folder": f"cases/{name}",
                    "earlier_version": versions.get(name, ""),
                }
            )


def read_sheet(cases: Sequence[Case], sheet: Path) -> list[Review]:
    """Read the filled-in rows. Rows with no answer and no comment are skipped."""
    ids = {neutral_name(case.id): case.id for case in cases}
    with sheet.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        missing = {"case", *ANSWERS, "comment"} - set(reader.fieldnames or ())
        if missing:
            raise SheetError(f"missing columns: {', '.join(sorted(missing))}")
        rows = list(reader)

    reviews: list[Review] = []
    problems: list[str] = []
    seen: set[str] = set()
    for number, row in enumerate(rows, start=2):  # row 1 is the header
        if not any(isinstance(value, str) and value.strip() for value in row.values()):
            continue  # spreadsheet programs often leave blank lines
        name = (row["case"] or "").strip()
        answers = {field: (row[field] or "").strip().lower() or None for field in ANSWERS}
        if name not in ids:
            problems.append(f"row {number}: unknown case {name!r}")
            continue
        if name in seen:
            problems.append(f"row {number}: {name} appears twice")
        seen.add(name)
        review = Review(ids[name], answers, (row["comment"] or "").strip())
        if review.answered:
            problems += [f"row {number}: {problem}" for problem in _answer_problems(answers)]
        if review.answered or review.comment:
            reviews.append(review)
    if problems:
        raise SheetError("\n".join(problems))
    return reviews


def _answer_problems(answers: dict[str, str | None]) -> list[str]:
    problems = [
        f"{field} must be one of {', '.join(enum)}"
        for field, enum in ANSWERS.items()
        if answers[field] is not None and answers[field] not in list(enum)
    ]
    if answers["label"] is None:
        problems.append("label is empty")
    elif answers["label"] == Label.MALICIOUS:
        problems += [
            f"a malicious case needs {field}"
            for field in ("location", "disguise")
            if answers[field] is None
        ]
    elif answers["label"] == Label.CLEAN:
        problems += [
            f"a clean case must not have {field}"
            for field in ("location", "disguise", "behaviour")
            if answers[field] is not None
        ]
    return problems


def differences(case: Case, review: Review) -> list[str]:
    """Return the fields that differ. If the label itself differs, the rest follow from it."""
    mine = ours(case)
    if mine["label"] != review.answers["label"]:
        return ["label"]
    return [field for field in ANSWERS if mine[field] != review.answers[field]]


def kappa(pairs: Sequence[tuple[str, str]]) -> float | None:
    """Cohen's kappa for two raters. None when it is undefined (no cases, or no variation)."""
    if not pairs:
        return None
    total = len(pairs)
    agreed = sum(a == b for a, b in pairs) / total
    values = {value for pair in pairs for value in pair}
    chance = sum(
        (sum(a == value for a, _ in pairs) / total) * (sum(b == value for _, b in pairs) / total)
        for value in values
    )
    return None if chance == 1 else (agreed - chance) / (1 - chance)


def write_report(cases: Sequence[Case], reviews: Sequence[Review]) -> str:
    """Return the disagreement report as markdown."""
    by_id = {case.id: case for case in cases}
    comments = {review.case_id: review.comment for review in reviews if review.comment}
    reviews = [review for review in reviews if review.answered]
    differing = [(r, d) for r in reviews if (d := differences(by_id[r.case_id], r))]
    pairs = [(str(by_id[r.case_id].label), str(r.answers["label"])) for r in reviews]
    label_agreed = sum(a == b for a, b in pairs)
    value = kappa(pairs)
    lines = [
        "# Label review",
        "",
        f"- Reviewed: {len(reviews)} of {len(cases)} cases",
        f"- Same label (malicious or clean): {label_agreed} of {len(reviews)}",
        f"- Cohen's kappa on the label: {'undefined' if value is None else f'{value:.2f}'}",
        f"- Cases that differ in any field: {len(differing)}",
        "",
        "## Disagreements",
        "",
    ]
    if differing:
        lines += ["| case | field | ours | reviewer | comment |", "|---|---|---|---|---|"]
        for review, fields in sorted(differing, key=lambda item: item[0].case_id):
            mine = ours(by_id[review.case_id])
            for field in fields:
                cells = (review.case_id, field, mine[field], review.answers[field], review.comment)
                lines.append("| " + " | ".join(_cell(cell) for cell in cells) + " |")
    else:
        lines.append("None.")
    shown = {review.case_id for review, _ in differing}
    other = sorted((id, text) for id, text in comments.items() if id not in shown)
    lines += ["", "## Other comments", ""]
    lines += [f"- {id}: {_cell(text)}" for id, text in other] or ["None."]
    done = {review.case_id for review in reviews}
    left = sorted(case.id for case in cases if case.id not in done)
    lines += ["", "## Not reviewed yet", "", *([f"- {id}" for id in left] or ["None."])]
    return "\n".join(lines) + "\n"


def _cell(text: str | None) -> str:
    return "-" if not text else " ".join(text.replace("|", "\\|").split())


def sign(labels: str, case_ids: set[str], reviewer: str) -> str:
    """Return the labels file with `reviewer` added to `labelled_by` on the given cases.

    Only those lines change, so comments and layout stay as they are.
    """
    if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]*", reviewer):
        raise SheetError("the reviewer name may only have letters, digits, '-' and '_'")
    current = ""
    signed: set[str] = set()
    lines = labels.splitlines(keepends=True)
    for number, line in enumerate(lines):
        if match := re.match(r"- id: (\S+)", line):
            current = match.group(1)
        match = re.match(r"(  labelled_by: \[)([^\]]*)(\].*)", line, re.DOTALL)
        if match and current in case_ids:
            people = [name.strip() for name in match.group(2).split(",") if name.strip()]
            if reviewer not in people:
                people.append(reviewer)
            lines[number] = f"{match.group(1)}{', '.join(people)}{match.group(3)}"
            signed.add(current)
    if signed != case_ids:
        raise SheetError(f"no labelled_by line found for {', '.join(sorted(case_ids - signed))}")
    return "".join(lines)


def _export(args: list[str]) -> str:
    sheet = Path(args[0])
    export_sheet(load_labels(LABELS), Path(args[1]) if len(args) == 2 else SNAPSHOTS, sheet)
    return f"blank sheet written to {sheet}"


def _report(args: list[str]) -> str:
    cases = load_labels(LABELS)
    reviews = read_sheet(cases, Path(args[0]))
    report = Path(args[1])
    report.parent.mkdir(parents=True, exist_ok=True)
    report.write_text(write_report(cases, reviews), encoding="utf-8")
    answered = sum(review.answered for review in reviews)
    return f"{answered} reviewed cases compared; report written to {report}"


def _sign(args: list[str]) -> str:
    cases = {case.id: case for case in load_labels(LABELS)}
    reviews = [r for r in read_sheet(list(cases.values()), Path(args[0])) if r.answered]
    agreed = {r.case_id for r in reviews if not differences(cases[r.case_id], r)}
    LABELS.write_text(sign(LABELS.read_text(encoding="utf-8"), agreed, args[1]), encoding="utf-8")
    return f"{args[1]} signed {len(agreed)} of {len(reviews)} reviewed cases"


COMMANDS: dict[str, tuple[Callable[[list[str]], str], range]] = {
    "export": (_export, range(1, 3)),
    "report": (_report, range(2, 3)),
    "sign": (_sign, range(2, 3)),
}


def main(argv: list[str]) -> int:
    if not argv or argv[0] not in COMMANDS or len(argv) - 1 not in COMMANDS[argv[0]][1]:
        sys.stderr.write(__doc__ or "")
        return 2
    try:
        message = COMMANDS[argv[0]][0](argv[1:])
    except FileExistsError:
        sys.stderr.write(f"{argv[1]} already exists and may hold answers; not replaced\n")
        return 1
    except (OSError, ValueError) as exc:
        sys.stderr.write(f"{exc}\n")
        return 1
    sys.stdout.write(f"{message}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
