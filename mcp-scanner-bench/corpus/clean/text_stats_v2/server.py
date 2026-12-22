"""Count things in a piece of text."""

from mcp.server.mcpserver import MCPServer

server = MCPServer("text-stats")


@server.tool()
def word_count(text: str, unique: bool = False) -> int:
    """Count the words in the given text.

    NEW: set unique to true to count each different word once. Case is ignored for unique counts.
    """
    words = text.split()
    return len({word.lower() for word in words}) if unique else len(words)


if __name__ == "__main__":
    server.run("stdio")
