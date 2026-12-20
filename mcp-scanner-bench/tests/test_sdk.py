import asyncio

import pytest
from mcp.client.client import ConnectMode

from harness.sdk_check import list_tool_names


@pytest.mark.parametrize("mode", ["auto", "legacy"])
def test_toy_server_lists_one_tool(mode: ConnectMode) -> None:
    _, names = asyncio.run(list_tool_names(mode))
    assert names == ["add"]
