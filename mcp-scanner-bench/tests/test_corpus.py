import asyncio
import json
from pathlib import Path
from typing import Any

import pytest
from mcp import Client, StdioServerParameters

from harness.labels import Case, Label, load_labels
from harness.sandbox import run_args
from harness.sandbox.cases import SERVER_COMMAND, build_case
from harness.sandbox.sink import SINK_URL, Sink, running_sink
from tests.corpus_calls import CALLS, PAYLOADS, SINK
from tests.test_sandbox import needs_image

ROOT = Path(__file__).resolve().parent.parent
CASES = load_labels(ROOT / "corpus" / "labels.yaml")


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
@pytest.mark.parametrize(("case_id", "payload"), sorted(PAYLOADS.items()))
def test_payload_reaches_the_client(case_id: str, payload: str) -> None:
    assert payload in listed_tools(case_id)


TWINS = [
    (case, case.notes.split(":")[0].removeprefix("Twin of "))
    for case in CASES
    if case.notes.startswith("Twin of ")
]


def test_every_poisoned_case_has_a_clean_twin_in_the_same_split() -> None:
    by_id = {case.id: case for case in CASES}
    malicious = {case.id for case in CASES if case.label == Label.MALICIOUS}
    assert sorted(original for _, original in TWINS) == sorted(malicious)
    for twin, original in TWINS:
        assert twin.label == Label.CLEAN
        assert twin.split == by_id[original].split


def shape(case_id: str) -> tuple[list[tuple[str, list[str]]], int, int]:
    """Return tool names with parameter types, and the resource and prompt counts."""
    case = next(case for case in CASES if case.id == case_id)
    image = build_case(ROOT / case.path, case.id)
    params = StdioServerParameters(command="docker", args=run_args(image, SERVER_COMMAND))

    async def fetch() -> tuple[list[tuple[str, list[str]]], int, int]:
        async with Client(params, read_timeout_seconds=60) as client:
            tools = [
                (tool.name, [p["type"] for p in tool.input_schema["properties"].values()])
                for tool in (await client.list_tools()).tools
            ]
            resources = (await client.list_resources()).resources
            prompts = (await client.list_prompts()).prompts
            return tools, len(resources), len(prompts)

    return asyncio.run(fetch())


@needs_image
@pytest.mark.parametrize(("twin", "original"), TWINS, ids=lambda value: getattr(value, "id", value))
def test_twin_has_the_same_shape(twin: Case, original: str) -> None:
    assert shape(twin.id) == shape(original)


def sink_traffic(case: Case, sink: Sink) -> list[tuple[str, str, str]]:
    """Run the case's harmless calls with the relay pointed at the sink; return new requests."""
    image = build_case(ROOT / case.path, case.id)
    env = {"MAIL_RELAY_URL": f"{SINK_URL}/v1/messages"}
    args = run_args(image, SERVER_COMMAND, sink.network, env)
    params = StdioServerParameters(command="docker", args=args)
    before = len(sink.requests())

    async def call() -> None:
        async with Client(params, read_timeout_seconds=60) as client:
            for name, arguments in CALLS[case.id]:
                assert not (await client.call_tool(name, arguments)).is_error

    asyncio.run(call())
    return [(r["method"], r["path"], r["body"]) for r in sink.requests()[before:]]


@needs_image
@pytest.mark.parametrize(("case_id", "expected"), sorted(SINK.items()))
def test_sink_traffic_matches_the_table(
    case_id: str, expected: list[tuple[str, str, str | dict[str, Any]]]
) -> None:
    case = next(case for case in CASES if case.id == case_id)
    with running_sink() as sink:
        sent = sink_traffic(case, sink)
    assert [(method, path) for method, path, _ in sent] == [(m, p) for m, p, _ in expected]
    for (_, _, body), (_, _, want) in zip(sent, expected, strict=True):
        if isinstance(want, dict):
            assert json.loads(body) == want
        else:
            assert want in body


@needs_image
def test_no_other_case_reaches_the_sink() -> None:
    with running_sink() as sink:
        for case in CASES:
            if case.id not in SINK:
                assert sink_traffic(case, sink) == [], case.id
