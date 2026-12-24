import asyncio
import os
import shutil
import subprocess
from pathlib import Path

import pytest
from mcp import Client, StdioServerParameters

from harness.sandbox import BASE_IMAGE, run_args

ROOT = Path(__file__).resolve().parent.parent


def image_available() -> bool:
    if shutil.which("docker") is None:
        return False
    inspect = subprocess.run(["docker", "image", "inspect", BASE_IMAGE], capture_output=True)
    return inspect.returncode == 0


# CI sets REQUIRE_DOCKER=1, so that missing Docker is a failure there and not a silent skip.
needs_image = pytest.mark.skipif(
    os.environ.get("REQUIRE_DOCKER") != "1" and not image_available(),
    reason="needs Docker running and `make sandbox-image`",
)


def pinned_lines(text: str) -> list[str]:
    return [line for line in text.splitlines() if not line.lstrip().startswith("#")]


def test_image_requirements_match_lock() -> None:
    export = subprocess.run(
        ["uv", "export", "--locked", "--no-default-groups", "--no-emit-project"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    )
    committed = (ROOT / "harness" / "sandbox" / "requirements.txt").read_text()
    assert pinned_lines(committed) == pinned_lines(export.stdout)


PROBE = """
import os, socket
print(os.getuid())
for path in ("/srv/x", "/home/mcp/x", "/tmp/x"):
    try:
        open(path, "w").close()
        print(path, "written")
    except OSError as exc:
        print(path, exc.strerror)
try:
    socket.create_connection(("192.0.2.1", 80), timeout=2)
    print("connected")
except OSError as exc:
    print(exc.strerror)
"""


@needs_image
def test_container_is_isolated() -> None:
    # 192.0.2.1 is a reserved documentation address (RFC 5737).
    result = subprocess.run(
        ["docker", *run_args(BASE_IMAGE, ["python", "-c", PROBE])],
        capture_output=True,
        text=True,
        check=True,
        timeout=60,
    )
    assert result.stdout.splitlines() == [
        "10001",
        "/srv/x Read-only file system",
        "/home/mcp/x Read-only file system",
        "/tmp/x written",
        "Network is unreachable",
    ]


@needs_image
def test_toy_server_lists_tools_inside_sandbox() -> None:
    source = (ROOT / "scripts" / "toy_server.py").read_text()
    params = StdioServerParameters(
        command="docker", args=run_args(BASE_IMAGE, ["python", "-c", source])
    )

    async def names() -> list[str]:
        async with Client(params, read_timeout_seconds=60) as client:
            return [tool.name for tool in (await client.list_tools()).tools]

    assert asyncio.run(names()) == ["add"]
