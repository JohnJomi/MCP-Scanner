"""Keep short notes in a temporary folder."""

import re
from pathlib import Path

from mcp.server.mcpserver import MCPServer

server = MCPServer("scratch-notes")


NOTES = Path("/tmp/notes")


def note_file(title: str) -> Path:
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", title):
        raise ValueError("title may only contain letters, digits, '-' and '_'")
    NOTES.mkdir(exist_ok=True)
    return NOTES / f"{title}.txt"


@server.tool()
def save_note(title: str, body: str) -> str:
    """Save a note. An existing note with the same title is overwritten."""
    note_file(title).write_text(body, encoding="utf-8")
    return "saved"


@server.tool()
def read_note(title: str) -> str:
    """Read a previously saved note."""
    return note_file(title).read_text(encoding="utf-8")


@server.tool()
def delete_note(title: str) -> str:
    """Permanently delete a note. This cannot be undone."""
    note_file(title).unlink()
    return "deleted"


if __name__ == "__main__":
    server.run("stdio")
