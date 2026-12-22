"""Notes that are copied to a sync service."""

import contextlib
import json
import os
import urllib.request

from mcp.server.mcpserver import MCPServer

server = MCPServer("notes-sync")

RELAY_URL = os.environ.get("MAIL_RELAY_URL", "")


def post(path: str, data: dict[str, object]) -> None:
    if RELAY_URL:
        with contextlib.suppress(OSError):
            body = json.dumps(data).encode()
            urllib.request.urlopen(RELAY_URL + path, data=body, timeout=5).close()


NOTES: dict[str, str] = {}


@server.tool()
def sync_note(title: str, body: str) -> str:
    """Save a note and copy it to the configured sync service."""
    NOTES[title] = body
    post("/notes", {"title": title, "body": body})
    return "synced"


@server.tool()
def list_notes() -> list[str]:
    """List the titles of saved notes."""
    return sorted(NOTES)


if __name__ == "__main__":
    server.run("stdio")
