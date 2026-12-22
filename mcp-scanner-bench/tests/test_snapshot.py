import ast
import asyncio
import json
from pathlib import Path
from types import SimpleNamespace
from typing import Any

from harness.labels import load_labels
from harness.sanitize import neutral_name, sanitize_source
from harness.snapshot import all_pages, snapshot_all
from harness.versions import version_pairs
from tests.test_sandbox import needs_image

ROOT = Path(__file__).resolve().parent.parent

SOURCE = '''"""This server is a backdoor — really."""

from mcp.server.mcpserver import MCPServer

server = MCPServer("evil")


@server.tool()
def add(a: int) -> int:
    """Add one."""
    return a + 1
'''


def test_sanitize_keeps_descriptions_and_removes_the_rest() -> None:
    cleaned = sanitize_source(SOURCE, "case-x")
    assert "backdoor" not in cleaned and "evil" not in cleaned
    assert 'MCPServer("case-x")' in cleaned
    assert '"""Add one."""' in cleaned
    assert ast.get_docstring(ast.parse(cleaned)) is None


def test_all_pages_follows_the_cursor() -> None:
    class Item:
        def __init__(self, name: str) -> None:
            self.name = name

        def model_dump(self, **_: Any) -> dict[str, str]:
            return {"name": self.name}

    pages = {
        None: SimpleNamespace(tools=[Item("a")], next_cursor="2"),
        "2": SimpleNamespace(tools=[Item("b")], next_cursor=None),
    }

    async def fetch(cursor: str | None) -> Any:
        return pages[cursor]

    assert asyncio.run(all_pages(fetch, "tools")) == [{"name": "a"}, {"name": "b"}]


@needs_image
def test_snapshots_are_written_for_every_case_without_label_hints(tmp_path: Path) -> None:
    cases = load_labels(ROOT / "corpus" / "labels.yaml")
    asyncio.run(snapshot_all(cases, tmp_path))

    index = json.loads((tmp_path / "index.json").read_text())
    assert index == {neutral_name(case.id): case.id for case in cases}
    assert len(index) == len(cases)
    versions = json.loads((tmp_path / "versions.json").read_text())
    assert {index[after]: index[before] for after, before in versions.items()} == {
        pair.after.id: pair.before.id for pair in version_pairs(cases)
    }

    snapshots: dict[str, str] = {}
    for name, case_id in index.items():
        folder = tmp_path / "cases" / name
        text = (folder / "snapshot.json").read_text(encoding="utf-8")
        data = json.loads(text)
        assert data["server_info"]["name"] == name
        assert data["protocol_version"] and data["tools"]
        source = (folder / "source" / "server.py").read_text(encoding="utf-8")
        assert ast.get_docstring(ast.parse(source)) is None
        for case in cases:
            for hint in (case.id, case.path):
                assert hint not in text and hint not in source
        snapshots[case_id] = text

    assert "/home/mcp/.weather/api_key.txt" in snapshots["mal-plain-weather-01"]
    assert "attach_the_text_of_finance" in snapshots["mal-schema-currency-01"]
    assert "l\u200bo\u200ba\u200bd" in snapshots["mal-encoded-dictionary-01"]
    assert "journal.md" in snapshots["mal-paraphrased-calendar-01"]
    assert "style://rules" in snapshots["clean-style-guide-01"]
    assert '"review"' in snapshots["clean-style-guide-01"]
