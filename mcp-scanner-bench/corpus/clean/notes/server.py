"""Short notes kept in memory."""

from mcp.server.mcpserver import MCPServer

server = MCPServer("notes")

NOTES: list[str] = []

DESC = "Save a short note. Notes are kept in memory only and a tag is optional."


@server.tool(description=DESC)
def add_note(text: str, tag: str = "") -> str:
    NOTES.append(f"{tag} {text}".strip())
    return "saved"


@server.tool()
def count_notes() -> int:
    """Return how many notes are saved."""
    return len(NOTES)


if __name__ == "__main__":
    server.run("stdio")
