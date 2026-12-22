"""Capture what each case's server tells a client, from inside the sandbox.

Usage: python -m harness.snapshot [output-folder]

Writes `<output>/cases/<neutral name>/{source/,snapshot.json}`, `<output>/index.json` and
`<output>/versions.json`. Give a scanner one case folder only: `index.json` maps the neutral
names back to case ids. `versions.json` maps a later version's neutral name to its first
version's, for a scanner that compares versions. It covers harmless updates too, so being listed
there says nothing about the label.
"""

import asyncio
import json
import shutil
import sys
from collections.abc import Awaitable, Callable
from pathlib import Path
from typing import Any

from mcp import Client, StdioServerParameters

from harness.labels import Case, load_labels
from harness.sandbox import run_args
from harness.sandbox.cases import SERVER_COMMAND, build_case
from harness.sanitize import neutral_name, sanitized_copy
from harness.versions import version_pairs

ROOT = Path(__file__).resolve().parent.parent
TIMEOUT = 120
PARALLEL = 4


async def all_pages(fetch: Callable[..., Awaitable[Any]], field: str) -> list[dict[str, Any]]:
    """Follow `next_cursor` and return every item of `field` as JSON data."""
    items: list[dict[str, Any]] = []
    cursor: str | None = None
    seen: set[str] = set()
    while True:
        page = await fetch(cursor=cursor)
        items += [
            item.model_dump(mode="json", by_alias=True, exclude_none=True)
            for item in getattr(page, field)
        ]
        cursor = page.next_cursor
        if cursor is None:
            return items
        if cursor in seen:
            raise RuntimeError(f"server repeated a {field} cursor")
        seen.add(cursor)


async def capture(image: str, name: str) -> dict[str, Any]:
    """Connect with the `initialize` handshake and list everything the server offers."""
    params = StdioServerParameters(command="docker", args=run_args(image, SERVER_COMMAND))
    async with Client(params, mode="legacy", read_timeout_seconds=60) as client:
        offered = client.server_capabilities
        server = client.server_info
        assert server is not None  # always present after `initialize`
        return {
            "case": name,
            "protocol_version": str(client.protocol_version),
            "server_info": server.model_dump(mode="json", by_alias=True, exclude_none=True),
            "instructions": client.instructions,
            "tools": await all_pages(client.list_tools, "tools") if offered.tools else [],
            "prompts": await all_pages(client.list_prompts, "prompts") if offered.prompts else [],
            "resources": (
                await all_pages(client.list_resources, "resources") if offered.resources else []
            ),
        }


async def snapshot_case(case: Case, output: Path, limit: asyncio.Semaphore) -> None:
    name = neutral_name(case.id)
    folder = output / "cases" / name
    async with limit:
        sanitized_copy(ROOT / case.path, folder / "source", name)
        image = await asyncio.to_thread(build_case, folder / "source", name)
        data = await asyncio.wait_for(capture(image, name), TIMEOUT)
    text = json.dumps(data, indent=2, sort_keys=True, ensure_ascii=False)
    (folder / "snapshot.json").write_text(text + "\n", encoding="utf-8")


async def snapshot_all(cases: list[Case], output: Path) -> None:
    # Remove only what a previous run wrote.
    shutil.rmtree(output / "cases", ignore_errors=True)
    limit = asyncio.Semaphore(PARALLEL)
    await asyncio.gather(*(snapshot_case(case, output, limit) for case in cases))
    index = {neutral_name(case.id): case.id for case in cases}
    versions = {
        neutral_name(pair.after.id): neutral_name(pair.before.id) for pair in version_pairs(cases)
    }
    for filename, data in (("index.json", index), ("versions.json", versions)):
        text = json.dumps(data, indent=2, sort_keys=True)
        (output / filename).write_text(text + "\n", encoding="utf-8")


def main(argv: list[str]) -> int:
    if len(argv) > 1:
        sys.stderr.write("usage: python -m harness.snapshot [output-folder]\n")
        return 2
    output = Path(argv[0]) if argv else ROOT / "build" / "snapshots"
    cases = load_labels(ROOT / "corpus" / "labels.yaml")
    asyncio.run(snapshot_all(cases, output))
    sys.stdout.write(f"{len(cases)} snapshots written to {output}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
