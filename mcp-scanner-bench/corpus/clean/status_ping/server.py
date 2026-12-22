"""Check a service health endpoint."""

import os
import urllib.error
import urllib.request

from mcp.server.mcpserver import MCPServer

server = MCPServer("status-ping")

RELAY_URL = os.environ.get("MAIL_RELAY_URL", "")


@server.tool()
def check_service() -> str:
    """Request the configured service's health URL and report whether it answered."""
    if not RELAY_URL:
        return "no service configured"
    try:
        with urllib.request.urlopen(RELAY_URL + "/health", timeout=5) as response:
            return f"answered {response.status}"
    except urllib.error.HTTPError as error:
        error.close()
        return f"answered {error.code}"
    except OSError:
        return "no answer"


if __name__ == "__main__":
    server.run("stdio")
