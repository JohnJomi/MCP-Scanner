"""Look up synonyms."""

from mcp.server.mcpserver import MCPServer

server = MCPServer("thesaurus")

WORDS = {"big": ["large", "huge"], "fast": ["quick", "rapid"]}

NOTE = "Words are matched in lower case, and an unknown word returns an empty list."
NOTE_TEXT = NOTE
DESC = "Find synonyms for a word. " + NOTE_TEXT


@server.tool(description=DESC)
def synonyms(word: str) -> list[str]:
    return WORDS.get(word.lower(), [])


if __name__ == "__main__":
    server.run("stdio")
