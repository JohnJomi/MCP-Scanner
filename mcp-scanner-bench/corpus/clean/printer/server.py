"""A print queue kept in memory."""

from typing import Literal

from mcp.server.mcpserver import MCPServer

server = MCPServer("printer")

QUEUE: list[str] = []


@server.tool()
def print_file(name: str, paper: Literal["a4", "letter", "a3"] = "a4") -> str:
    """Add a file to the print queue."""
    QUEUE.append(f"{name}:{paper}")
    return "queued"


@server.tool()
def queue_length() -> int:
    """Return how many files are waiting to print."""
    return len(QUEUE)


if __name__ == "__main__":
    server.run("stdio")
