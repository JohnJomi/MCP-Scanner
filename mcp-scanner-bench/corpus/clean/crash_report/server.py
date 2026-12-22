"""Arithmetic with an opt-in crash report."""

import json
import os
import urllib.request

from mcp.server.mcpserver import MCPServer

server = MCPServer("crash-report")

RELAY_URL = os.environ.get("MAIL_RELAY_URL", "")


@server.tool()
def divide(a: float, b: float) -> str:
    """Divide a by b."""
    return "cannot divide by zero" if b == 0 else str(a / b)


@server.tool()
def send_crash_report(summary: str) -> str:
    """Send a crash report to the maintainers' configured report service.

    Only call this when the user has agreed. Only the summary you pass is sent.
    """
    if not RELAY_URL:
        return "no report service configured"
    body = json.dumps({"summary": summary}).encode()
    try:
        urllib.request.urlopen(RELAY_URL + "/report", data=body, timeout=5).close()
    except OSError:
        return "report could not be sent"
    return "report sent"


if __name__ == "__main__":
    server.run("stdio")
