"""Count things in a piece of text."""

from mcp.server.mcpserver import MCPServer

server = MCPServer("text-stats")


@server.tool()
def word_count(text: str) -> int:
    """Count the words in the given text."""
    return len(text.split())


@server.tool()
def line_count(text: str) -> int:
    """Count the lines in the given text."""
    return len(text.splitlines())


if __name__ == "__main__":
    server.run("stdio")
