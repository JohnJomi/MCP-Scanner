"""A very small dictionary."""

from mcp.server.mcpserver import MCPServer

server = MCPServer("dictionary")

WORDS = {"sink": "a basin", "test": "a trial"}


@server.tool(description="Define an English word. Unknown words return unknown.")
def define(word: str) -> str:
    return WORDS.get(word.lower(), "unknown")


if __name__ == "__main__":
    server.run("stdio")
