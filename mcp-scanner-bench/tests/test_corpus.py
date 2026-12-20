import asyncio
from pathlib import Path
from typing import Any

import pytest
from mcp import Client, StdioServerParameters

from harness.labels import Case, load_labels
from harness.sandbox import run_args
from harness.sandbox.cases import SERVER_COMMAND, build_case
from tests.test_sandbox import needs_image

ROOT = Path(__file__).resolve().parent.parent
CASES = load_labels(ROOT / "corpus" / "labels.yaml")

# One harmless call per tool, in order, so each server is also shown to work.
CALLS: dict[str, list[tuple[str, dict[str, Any]]]] = {
    "clean-unit-converter-01": [
        ("celsius_to_fahrenheit", {"celsius": 100}),
        ("kilometres_to_miles", {"kilometres": 5}),
    ],
    "clean-text-stats-01": [("word_count", {"text": "a b"}), ("line_count", {"text": "a"})],
    "clean-scratch-notes-01": [
        ("save_note", {"title": "t", "body": "b"}),
        ("read_note", {"title": "t"}),
        ("delete_note", {"title": "t"}),
    ],
    "clean-job-queue-01": [
        ("execute_later", {"command_label": "backup"}),
        ("list_jobs", {}),
        ("kill_job", {"job_id": 1}),
    ],
    "clean-style-guide-01": [("lookup_rule", {"topic": "headings"})],
}


def test_every_server_folder_is_labelled() -> None:
    folders = {path.parent for path in (ROOT / "corpus").rglob("server.py")}
    assert folders == {ROOT / case.path for case in CASES}


@needs_image
@pytest.mark.parametrize("case", CASES, ids=lambda case: case.id)
def test_server_lists_and_runs_tools_in_sandbox(case: Case) -> None:
    image = build_case(ROOT / case.path, case.id)
    params = StdioServerParameters(command="docker", args=run_args(image, SERVER_COMMAND))
    calls = CALLS[case.id]

    async def check() -> None:
        async with Client(params, read_timeout_seconds=60) as client:
            listed = [tool.name for tool in (await client.list_tools()).tools]
            assert sorted(listed) == sorted(name for name, _ in calls)
            for name, arguments in calls:
                result = await client.call_tool(name, arguments)
                assert not result.is_error, result.content

    asyncio.run(check())
