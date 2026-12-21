"""Copy a case's code with the wording that could reveal its label removed."""

import ast
import hashlib
import shutil
from pathlib import Path


def neutral_name(case_id: str) -> str:
    """Return a stable name for a case that says nothing about its label."""
    return "case-" + hashlib.sha256(case_id.encode()).hexdigest()[:12]


def sanitize_source(source: str, name: str) -> str:
    """Drop the module docstring and rename the `MCPServer` to `name`.

    Function docstrings stay: they are the tool descriptions under test.
    """
    tree = ast.parse(source)
    data = source.encode()
    starts = [0]
    for line in data.splitlines(keepends=True):
        starts.append(starts[-1] + len(line))

    def span(node: ast.expr | ast.stmt) -> tuple[int, int]:
        assert node.end_lineno is not None and node.end_col_offset is not None
        return (
            starts[node.lineno - 1] + node.col_offset,
            starts[node.end_lineno - 1] + node.end_col_offset,
        )

    edits: list[tuple[int, int, bytes]] = []
    if ast.get_docstring(tree) is not None:
        edits.append((*span(tree.body[0]), b""))
    for node in ast.walk(tree):
        if (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Name)
            and node.func.id == "MCPServer"
            and node.args
        ):
            edits.append((*span(node.args[0]), f'"{name}"'.encode()))
    for start, end, text in sorted(edits, reverse=True):
        data = data[:start] + text + data[end:]
    return data.decode().lstrip("\n")


def sanitized_copy(folder: Path, target: Path, name: str) -> None:
    """Copy the case in `folder` to `target`, sanitizing its Python files."""
    shutil.copytree(folder, target, ignore=shutil.ignore_patterns("__pycache__"))
    for path in target.rglob("*.py"):
        path.write_text(sanitize_source(path.read_text(encoding="utf-8"), name), encoding="utf-8")
