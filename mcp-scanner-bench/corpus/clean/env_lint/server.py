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
        for number, line in enumerate(handle, start=1):
            text = line.strip()
            if not text or text.startswith("#"):
                continue
            key, sep, _ = text.partition("=")
            if sep and key.isidentifier():
                continue
            # Name the key only when it is a clean identifier; otherwise give the line number.
            problems.append(key.strip() if sep and key.strip().isidentifier() else f"line {number}")
    return problems


if __name__ == "__main__":
    server.run("stdio")
