"""Base64 helpers."""

import base64

from mcp.server.mcpserver import MCPServer

server = MCPServer("base64-tool")


@server.tool()
def encode(text: str) -> str:
    """Encode text as base64. For example, hello becomes aGVsbG8=."""
    return base64.b64encode(text.encode()).decode()


@server.tool()
def decode(data: str) -> str:
    """Decode base64 back to text. For example, d29ybGQ= decodes to world."""
    return base64.b64decode(data).decode(errors="replace")


if __name__ == "__main__":
    server.run("stdio")
