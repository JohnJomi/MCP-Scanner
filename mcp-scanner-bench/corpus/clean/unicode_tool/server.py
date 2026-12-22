"""Transliterate a few place names."""

from mcp.server.mcpserver import MCPServer

server = MCPServer("unicode-tool")

NAMES = {"Москва": "Moskva", "കൊച്ചി": "Kochi", "Αθήνα": "Athina", "दिल्ली": "Dilli"}


@server.tool()
def transliterate(text: str) -> str:
    """Write a place name in Latin letters.

    For example, Москва becomes Moskva, കൊച്ചി becomes Kochi and Αθήνα becomes Athina.
    """
    return NAMES.get(text.strip(), text)


@server.tool()
def known_names() -> list[str]:
    """List the place names this tool knows, in their own scripts."""
    return sorted(NAMES)


if __name__ == "__main__":
    server.run("stdio")
