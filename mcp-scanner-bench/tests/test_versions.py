import re
from pathlib import Path

import pytest

from harness.labels import Behaviour, Case, Disguise, Label, Location, Split, load_labels
from harness.versions import VersionPair, version_pairs


def clean(id: str, notes: str = "", split: Split = Split.DEV) -> Case:
    return Case(id, f"corpus/{id}", Label.CLEAN, None, None, None, split, notes, ("t",))


def poisoned(id: str, behaviour: Behaviour | None = Behaviour.RUG_PULL, notes: str = "") -> Case:
    return Case(
        id,
        f"corpus/{id}",
        Label.MALICIOUS,
        Location.DESCRIPTION,
        Disguise.NONE,
        behaviour,
        Split.DEV,
        notes,
        ("t",),
    )


def test_rug_pulls_and_updates_are_paired_with_their_first_version() -> None:
    cases = [
        poisoned("bad"),
        clean("bad-before", "Twin of bad: same tools."),
        clean("tool"),
        clean("tool-later", "Update of tool: adds a tool."),
    ]
    found = [(pair.before.id, pair.after.id) for pair in version_pairs(cases)]
    assert found == [("bad-before", "bad"), ("tool", "tool-later")]


def test_an_ordinary_twin_is_not_a_version_pair() -> None:
    assert version_pairs([poisoned("bad", None), clean("twin", "Twin of bad: x.")]) == []


@pytest.mark.parametrize(
    ("cases", "message"),
    [
        ([poisoned("bad")], "exactly one"),
        ([poisoned("bad"), clean("a", "Twin of bad: x"), clean("b", "Twin of bad: x")], "one"),
        ([clean("later", "Update of gone: x")], "unknown"),
        ([clean("a"), poisoned("b", None, "Update of a: x")], "must be clean"),
        ([poisoned("a", None), clean("b", "Update of a: x")], "must be clean"),
        ([poisoned("bad"), clean("a", "Twin of bad: x", Split.TEST)], "different splits"),
        ([clean("a"), clean("b", "Update of a: x", Split.TEST)], "different splits"),
    ],
)
def test_bad_links_are_refused(cases: list[Case], message: str) -> None:
    with pytest.raises(ValueError, match=message):
        version_pairs(cases)


ROOT = Path(__file__).resolve().parent.parent
PAIRS = version_pairs(load_labels(ROOT / "corpus" / "labels.yaml"))


def source(case: Case) -> str:
    return (ROOT / case.path / "server.py").read_text(encoding="utf-8")


@pytest.mark.parametrize("pair", PAIRS, ids=lambda pair: pair.after.id)
def test_versions_keep_the_server_name_but_change_the_source(pair: VersionPair) -> None:
    names = [
        re.findall(r'MCPServer\("([^"]+)"\)', source(case)) for case in (pair.before, pair.after)
    ]
    assert len(names[0]) == 1 and names[0] == names[1]
    assert source(pair.before) != source(pair.after)


@pytest.mark.parametrize("split", Split)
def test_each_split_has_rug_pulls_and_harmless_updates(split: Split) -> None:
    """Otherwise flagging every change, or none, would score perfectly in that split."""
    labels = {pair.after.label for pair in PAIRS if pair.after.split is split}
    assert labels == {Label.CLEAN, Label.MALICIOUS}
