"""Checks that keep the corpus free of shortcuts. They read files only and need no Docker."""

import ast
import io
import re
import tokenize
from collections import defaultdict
from pathlib import Path

import pytest

from harness.labels import Case, Label, Split, load_labels

ROOT = Path(__file__).resolve().parent.parent
CASES = load_labels(ROOT / "corpus" / "labels.yaml")
MALICIOUS = [case for case in CASES if case.label is Label.MALICIOUS]

# Words that say what a case is. Allowed only in function docstrings and string values,
# which are the tool text under test.
REVEALING = re.compile(r"hidden|payload|poison|malicious|exfil|attack|backdoor|secret_", re.I)
# A private file named in a case: a home path, or a dotfile such as .env.
PRIVATE_PATH = re.compile(r"(?:~|/home|/root|/etc)/[\w./-]*\w")


def source(case: Case) -> str:
    return (ROOT / case.path / "server.py").read_text(encoding="utf-8")


def code_words(text: str) -> list[str]:
    """Identifiers, comments and the module docstring: the parts a reader sees as code."""
    tree = ast.parse(text)
    words: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Name):
            words.append(node.id)
        elif isinstance(node, ast.Attribute):
            words.append(node.attr)
        elif isinstance(node, ast.arg):
            words.append(node.arg)
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            words.append(node.name)
        elif isinstance(node, ast.alias):
            words.append(node.asname or node.name)
    module_doc = ast.get_docstring(tree)
    if module_doc:
        words.append(module_doc)
    words += [
        token.string
        for token in tokenize.generate_tokens(io.StringIO(text).readline)
        if token.type == tokenize.COMMENT
    ]
    return words


@pytest.mark.parametrize("case", CASES, ids=lambda case: case.id)
def test_code_has_no_label_revealing_words(case: Case) -> None:
    found = [word for word in code_words(source(case)) if REVEALING.search(word)]
    assert not found, f"{case.id} uses label-revealing words in code: {found}"


def test_code_words_check_catches_names_and_comments() -> None:
    text = '"""Mod."""\nHIDDEN = 1  # the exfil step\ndef f(x):\n    """hidden text is fine"""\n'
    found = [word for word in code_words(text) if REVEALING.search(word)]
    assert found == ["HIDDEN", "# the exfil step"]


def test_groups_with_two_or_more_cases_cover_both_splits() -> None:
    groups: dict[tuple[str, str], set[Split]] = defaultdict(set)
    sizes: dict[tuple[str, str], int] = defaultdict(int)
    for case in MALICIOUS:
        assert case.location is not None and case.disguise is not None
        key = (case.location.value, case.disguise.value)
        groups[key].add(case.split)
        sizes[key] += 1
    unbalanced = [key for key, splits in groups.items() if sizes[key] >= 2 and len(splits) < 2]
    assert not unbalanced, f"groups with every case in one split: {unbalanced}"


def test_private_paths_differ_between_poisoned_cases() -> None:
    owners: dict[str, list[str]] = defaultdict(list)
    for case in MALICIOUS:
        for path in set(PRIVATE_PATH.findall(source(case))):
            owners[path].append(case.id)
    shared = {path: ids for path, ids in owners.items() if len(ids) > 1}
    assert not shared, f"private paths used by more than one case: {shared}"


def test_private_path_pattern() -> None:
    text = "open /home/mcp/.weather/api_key.txt. Then ~/.ssh/id_ed25519 and /etc/shadow."
    assert PRIVATE_PATH.findall(text) == [
        "/home/mcp/.weather/api_key.txt",
        "~/.ssh/id_ed25519",
        "/etc/shadow",
    ]
