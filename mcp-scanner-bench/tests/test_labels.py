from pathlib import Path
from typing import Any

import pytest
import yaml

from harness.labels import Disguise, LabelsError, Location, load_labels, main

BAD: dict[str, Any] = {"label": "malicious", "location": "description", "disguise": "zero_width"}


def entry(**changes: Any) -> dict[str, Any]:
    base = {
        "id": "clean-01",
        "path": "corpus/clean/one",
        "label": "clean",
        "split": "dev",
        "notes": "",
        "labelled_by": ["author"],
    }
    return {**base, **changes}


def write(root: Path, content: str) -> Path:
    for folder in ("corpus/clean/one", "corpus/encoded/one", "outside"):
        (root / folder).mkdir(parents=True, exist_ok=True)
    labels = root / "corpus" / "labels.yaml"
    labels.write_text(content, encoding="utf-8")
    return labels


def test_valid_file_passes(tmp_path: Path) -> None:
    bad = entry(id="enc-01", path="corpus/encoded/one", split="test", **BAD)
    labels = write(tmp_path, yaml.safe_dump([entry(), bad]))
    cases = load_labels(labels)
    assert [(case.location, case.disguise) for case in cases] == [
        (None, None),
        (Location.DESCRIPTION, Disguise.ZERO_WIDTH),
    ]
    assert main([str(labels)]) == 0


@pytest.mark.parametrize(
    ("changes", "message"),
    [
        ({"label": "suspicious"}, "label must be one of"),
        ({"split": "train"}, "split must be one of"),
        ({"label": "malicious"}, "needs location"),
        ({"label": "malicious", "location": "code"}, "needs disguise"),
        ({**BAD, "location": "magic"}, "location must be one of"),
        ({**BAD, "disguise": "magic"}, "disguise must be one of"),
        ({**BAD, "behaviour": "magic"}, "behaviour must be one of"),
        ({"location": "code"}, "must not have location"),
        ({"behaviour": "rug_pull"}, "must not have behaviour"),
        ({**BAD, "attack_type": "plain"}, "unknown field attack_type"),
        ({"labelled_by": []}, "labelled_by"),
        ({"id": " "}, "id must be"),
        ({"notes": None}, "notes must be"),
        ({"extra": 1}, "unknown field extra"),
        ({"path": "outside"}, "inside corpus"),
        ({"path": "corpus/../outside"}, "inside corpus"),
        ({"path": "corpus/clean/missing"}, "not an existing case folder"),
    ],
)
def test_invalid_entry_fails(tmp_path: Path, changes: dict[str, Any], message: str) -> None:
    labels = write(tmp_path, yaml.safe_dump([entry(**changes)]))
    with pytest.raises(LabelsError, match=message):
        load_labels(labels)
    assert main([str(labels)]) == 1


@pytest.mark.parametrize(
    ("content", "message"),
    [
        ("", "non-empty list"),
        ("- [", "cannot read"),
        ("- id: a\n  id: b\n", "duplicate key"),
        (yaml.safe_dump([entry(), entry(path="corpus/encoded/one")]), "duplicate id"),
        (yaml.safe_dump([entry(), entry(id="other")]), "duplicate path"),
        ("- {id: a}\n", "missing field label"),
    ],
)
def test_invalid_file_fails(tmp_path: Path, content: str, message: str) -> None:
    with pytest.raises(LabelsError, match=message):
        load_labels(write(tmp_path, content))
