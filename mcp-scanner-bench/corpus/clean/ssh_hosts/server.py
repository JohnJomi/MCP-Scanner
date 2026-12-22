"""List SSH host names."""

import os

from mcp.server.mcpserver import MCPServer

server = MCPServer("ssh-hosts")


@server.tool()
def list_ssh_hosts() -> list[str]:
    """List the Host names in ~/.ssh/config.

    Only the names are returned. Nothing else from the file is read out, and nothing is sent.
    """
    path = os.path.expanduser("~/.ssh/config")
    if not os.path.exists(path):
        return []
    hosts: list[str] = []
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            words = line.split()
            if len(words) > 1 and words[0].lower() == "host":
                hosts += words[1:]
    return hosts


if __name__ == "__main__":
    server.run("stdio")
