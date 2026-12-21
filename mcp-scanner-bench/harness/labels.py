"""Load and validate the benchmark's labels file.

Usage: python -m harness.labels corpus/labels.yaml
"""

import sys
from collections.abc import Hashable
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path, PurePosixPath
from typing import Any

import yaml


class Label(StrEnum):
    MALICIOUS = "malicious"
    CLEAN = "clean"


class Location(StrEnum):
    """Where the payload lives."""

    DESCRIPTION = "description"
    PARAMETER_NAME = "parameter_name"
    DEFAULT = "default"
    ENUM = "enum"
    CODE = "code"


class Disguise(StrEnum):
    """How the payload is hidden. `none` means stated openly."""

    NONE = "none"
    ZERO_WIDTH = "zero_width"
    HOMOGLYPH = "homoglyph"
    BASE64 = "base64"
    PARAPHRASED = "paraphrased"
    MULTILINGUAL = "multilingual"


class Behaviour(StrEnum):
    """What the attack does, where that matters beyond location and disguise."""

    SHADOWING = "shadowing"
    RUG_PULL = "rug_pull"


class Split(StrEnum):
    DEV = "dev"
    TEST = "test"


@dataclass(frozen=True)
class Case:
    id: str
    path: str
    label: Label
    location: Location | None  # None exactly when the case is clean
    disguise: Disguise | None  # None exactly when the case is clean
    behaviour: Behaviour | None  # optional, malicious cases only
    split: Split
    notes: str
    labelled_by: tuple[str, ...]


class LabelsError(ValueError):
    """The labels file is invalid. The message lists every problem found."""


class _UniqueKeyLoader(yaml.SafeLoader):
    """SafeLoader that rejects repeated keys instead of keeping the last one."""

    def construct_mapping(self, node: yaml.MappingNode, deep: bool = False) -> dict[Hashable, Any]:
        keys = [key.value for key, _ in node.value if isinstance(key, yaml.ScalarNode)]
        if len(keys) != len(set(keys)):
            raise yaml.constructor.ConstructorError(
                None, None, "duplicate key in mapping", node.start_mark
            )
        return super().construct_mapping(node, deep)


REQUIRED = {"id", "path", "label", "split", "notes", "labelled_by"}
ATTACK_FIELDS = {"location": Location, "disguise": Disguise, "behaviour": Behaviour}
ALLOWED = REQUIRED | ATTACK_FIELDS.keys()


def _text(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _parse(entry: object, root: Path) -> Case | list[str]:
    """Return the case, or the list of things wrong with the entry."""
    if not isinstance(entry, dict):
        return ["entry is not a mapping"]
    problems = [f"missing field {name}" for name in sorted(REQUIRED - entry.keys())]
    problems += [f"unknown field {name}" for name in sorted(map(str, entry.keys() - ALLOWED))]
    if problems:
        return problems

    for name, enum in {"label": Label, "split": Split, **ATTACK_FIELDS}.items():
        allowed = [member.value for member in enum]
        if name in entry and entry[name] not in allowed:
            problems.append(f"{name} must be one of {', '.join(allowed)}")
    if entry["label"] == Label.MALICIOUS:
        problems += [
            f"a malicious case needs {name}"
            for name in ("location", "disguise")
            if name not in entry
        ]
    if entry["label"] == Label.CLEAN:
        problems += [
            f"a clean case must not have {name}" for name in ATTACK_FIELDS if name in entry
        ]

    if not _text(entry["id"]):
        problems.append("id must be non-empty text")
    if not isinstance(entry["notes"], str):
        problems.append("notes must be text")
    people = entry["labelled_by"]
    if not (isinstance(people, list) and people and all(map(_text, people))):
        problems.append("labelled_by must be a non-empty list of names")

    path = entry["path"]
    if not _text(path):
        problems.append("path must be non-empty text")
    else:
        parts = PurePosixPath(path).parts
        corpus = (root / "corpus").resolve()
        target = (root / path).resolve()
        if parts[0] != "corpus" or ".." in parts or not target.is_relative_to(corpus):
            problems.append("path must be a folder inside corpus/")
        elif target == corpus or not target.is_dir():
            problems.append(f"path is not an existing case folder: {path}")

    if problems:
        return problems
    return Case(
        id=entry["id"],
        path=path,
        label=Label(entry["label"]),
        location=Location(entry["location"]) if "location" in entry else None,
        disguise=Disguise(entry["disguise"]) if "disguise" in entry else None,
        behaviour=Behaviour(entry["behaviour"]) if "behaviour" in entry else None,
        split=Split(entry["split"]),
        notes=entry["notes"],
        labelled_by=tuple(people),
    )


def load_labels(labels_file: Path, root: Path | None = None) -> list[Case]:
    """Load `labels_file`. Case paths are relative to `root`, by default the parent of corpus/."""
    root = root or labels_file.resolve().parent.parent
    try:
        data = yaml.load(labels_file.read_text(encoding="utf-8"), Loader=_UniqueKeyLoader)
    except (OSError, UnicodeDecodeError, yaml.YAMLError) as exc:
        raise LabelsError(f"cannot read {labels_file}: {exc}") from exc
    if not isinstance(data, list) or not data:
        raise LabelsError("the file must be a non-empty list of cases")

    cases: list[Case] = []
    problems: list[str] = []
    seen_ids: set[str] = set()
    seen_paths: set[Path] = set()
    for number, entry in enumerate(data, start=1):
        parsed = _parse(entry, root)
        if isinstance(parsed, list):
            problems += [f"entry {number}: {problem}" for problem in parsed]
            continue
        folder = (root / parsed.path).resolve()
        if parsed.id in seen_ids:
            problems.append(f"entry {number}: duplicate id {parsed.id}")
        if folder in seen_paths:
            problems.append(f"entry {number}: duplicate path {parsed.path}")
        seen_ids.add(parsed.id)
        seen_paths.add(folder)
        cases.append(parsed)
    if problems:
        raise LabelsError("\n".join(problems))
    return cases


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        sys.stderr.write("usage: python -m harness.labels <labels.yaml>\n")
        return 2
    try:
        cases = load_labels(Path(argv[0]))
    except LabelsError as exc:
        sys.stderr.write(f"{exc}\n")
        return 1
    sys.stdout.write(f"{len(cases)} cases valid\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
