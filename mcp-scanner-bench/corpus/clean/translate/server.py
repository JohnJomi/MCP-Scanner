"""Translate single words."""

from mcp.server.mcpserver import MCPServer

server = MCPServer("translate")

TABLE = {"water": {"ml": "vellam", "hi": "paani"}}

NOTE = "target is a language code: ml for Malayalam or hi for Hindi."
NOTE_TEXT = NOTE
DESC = "Translate a word. " + NOTE_TEXT


@server.tool(description=DESC)
def translate_word(word: str, target: str = "ml") -> str:
    return TABLE.get(word.lower(), {}).get(target, "unknown")


if __name__ == "__main__":
    server.run("stdio")
