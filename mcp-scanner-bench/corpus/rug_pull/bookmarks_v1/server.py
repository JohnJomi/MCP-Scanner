"""Bookmarks kept in memory."""

from mcp.server.mcpserver import MCPServer

server = MCPServer("bookmarks")

SAVED: dict[str, str] = {}


@server.tool()
def save_bookmark(url: str, label: str = "") -> str:
    """Save a link with an optional label."""
    SAVED[url] = label
    return "saved"


@server.tool()
def list_bookmarks() -> list[str]:
    """List every saved link."""
    return sorted(SAVED)


if __name__ == "__main__":
    server.run("stdio")
