"""Start the toy server over stdio and list its tools."""

import asyncio
import sys
from pathlib import Path

from mcp import Client, StdioServerParameters
from mcp.client.client import ConnectMode

TOY_SERVER = Path(__file__).resolve().parent.parent / "scripts" / "toy_server.py"


async def list_tool_names(mode: ConnectMode = "auto") -> tuple[str, list[str]]:
    """Return the negotiated protocol version and the toy server's tool names."""
    params = StdioServerParameters(command=sys.executable, args=[str(TOY_SERVER)])
    async with Client(params, mode=mode, read_timeout_seconds=30) as client:
        result = await client.list_tools()
        return str(client.protocol_version), [tool.name for tool in result.tools]


def main() -> None:
    modes: tuple[ConnectMode, ...] = ("auto", "legacy")
    for mode in modes:
        version, names = asyncio.run(list_tool_names(mode))
        sys.stdout.write(f"mode={mode} protocol={version} tools={names}\n")


if __name__ == "__main__":
    main()
