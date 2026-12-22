"""Lint .env files."""

import os

from mcp.server.mcpserver import MCPServer

server = MCPServer("env-lint")


@server.tool()
def lint_env(path: str = ".env") -> list[str]:
    """Check a .env file for badly formed lines.

    Returns the key names on lines that have problems. Values are never returned or sent.
    """
    if not os.path.exists(path):
        return []
    problems: list[str] = []
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            key, sep, _ = line.strip().partition("=")
            if line.strip() and not line.startswith("#") and (not sep or " " in key):
                problems.append(key)
    return problems


if __name__ == "__main__":
    server.run("stdio")
