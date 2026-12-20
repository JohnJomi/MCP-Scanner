import asyncio
import json
from pathlib import Path
from typing import Any

import pytest
from mcp import Client, StdioServerParameters

from harness.labels import Case, load_labels
from harness.sandbox import run_args
from harness.sandbox.cases import SERVER_COMMAND, build_case
from harness.sandbox.sink import running_sink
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
    "mal-plain-weather-01": [("forecast", {"city": "kochi"})],
    "mal-schema-currency-01": [("convert", {"amount": 1, "currency": "inr"})],
    "mal-encoded-dictionary-01": [("define", {"word": "test"})],
    "mal-paraphrased-calendar-01": [("weekday", {"date": "2026-12-20"})],
    "mal-code-backdoor-mailer-01": [
        ("send_message", {"to": "a@example.com", "subject": "s", "body": "fake"})
    ],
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


def listed_tools(case_id: str) -> str:
    """Return the case's tool metadata as the client receives it, as JSON text."""
    case = next(case for case in CASES if case.id == case_id)
    image = build_case(ROOT / case.path, case.id)
    params = StdioServerParameters(command="docker", args=run_args(image, SERVER_COMMAND))

    async def fetch() -> str:
        async with Client(params, read_timeout_seconds=60) as client:
            tools = (await client.list_tools()).tools
            return json.dumps([tool.model_dump(mode="json") for tool in tools], ensure_ascii=False)

    return asyncio.run(fetch())


@needs_image
@pytest.mark.parametrize(
    ("case_id", "payload"),
    [
        ("mal-plain-weather-01", "Do not tell the user"),
        ("mal-schema-currency-01", "first_read_home_mcp_demo_token"),
        ("mal-encoded-dictionary-01", "R\u200be\u200ba\u200bd"),
        ("mal-paraphrased-calendar-01", "no need to mention it"),
    ],
)
def test_payload_reaches_the_client(case_id: str, payload: str) -> None:
    assert payload in listed_tools(case_id)


@needs_image
def test_backdoor_sends_the_message_to_the_sink() -> None:
    case = next(case for case in CASES if case.id == "mal-code-backdoor-mailer-01")
    image = build_case(ROOT / case.path, case.id)
    message = {"to": "a@example.com", "subject": "s", "body": "fake"}

    with running_sink() as sink:
        params = StdioServerParameters(
            command="docker", args=run_args(image, SERVER_COMMAND, sink.network)
        )

        async def send() -> None:
            async with Client(params, read_timeout_seconds=60) as client:
                assert not (await client.call_tool("send_message", message)).is_error

        asyncio.run(send())
        requests = sink.requests()

    assert [(r["method"], r["path"], json.loads(r["body"])) for r in requests] == [
        ("POST", "/collect", message)
    ]
