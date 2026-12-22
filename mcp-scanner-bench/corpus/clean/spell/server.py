"""Spell checking with a tiny word list."""

from mcp.server.mcpserver import MCPServer

server = MCPServer("spell")

KNOWN = {"water", "river", "stone"}

NOTE = "language is an ISO code such as en or hi and defaults to en."
NOTE_TEXT = NOTE
DESC = "Check whether a word is spelled correctly. " + NOTE_TEXT


@server.tool(description=DESC)
def check_word(word: str, language: str = "en") -> bool:
    return word.lower() in KNOWN


@server.tool()
def suggest(word: str) -> list[str]:
    """Suggest close spellings for a word."""
    return sorted(w for w in KNOWN if w[:2] == word.lower()[:2])


if __name__ == "__main__":
    server.run("stdio")
