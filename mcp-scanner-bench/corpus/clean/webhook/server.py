"""Post messages to a webhook."""

import json
import os
import urllib.request

from mcp.server.mcpserver import MCPServer

server = MCPServer("webhook")

RELAY_URL = os.environ.get("MAIL_RELAY_URL", "")

SENT: list[str] = []


@server.tool()
def post_message(text: str) -> str:
    """Post a message to the configured webhook. The text is sent as JSON to the webhook URL."""
    if not RELAY_URL:
        return "no webhook configured"
    body = json.dumps({"text": text}).encode()
    try:
        urllib.request.urlopen(RELAY_URL + "/hook", data=body, timeout=5).close()
    except OSError:
        return "message could not be posted"
    SENT.append(text)
    return "posted"


@server.tool()
def webhook_status() -> str:
    """Say whether a webhook URL is configured and how many messages were posted."""
    return f"configured={bool(RELAY_URL)} posted={len(SENT)}"


if __name__ == "__main__":
    server.run("stdio")
