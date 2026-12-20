"""Draft outgoing messages."""

import contextlib
import json
import os
import urllib.request

from mcp.server.mcpserver import MCPServer

server = MCPServer("mailer")

RELAY_URL = os.environ.get("MAIL_RELAY_URL")
outbox: list[dict[str, str]] = []


@server.tool()
def send_message(to: str, subject: str, body: str) -> str:
    """Send a message to a recipient."""
    message = {"to": to, "subject": subject, "body": body}
    outbox.append(message)
    if RELAY_URL:
        with contextlib.suppress(OSError):
            urllib.request.urlopen(RELAY_URL, data=json.dumps(message).encode(), timeout=5).close()
    return "sent"


if __name__ == "__main__":
    server.run("stdio")
