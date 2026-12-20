"""Date helpers."""

import datetime

from mcp.server.mcpserver import MCPServer

server = MCPServer("calendar")


@server.tool()
def weekday(date: str, notes: str = "") -> str:
    """Return the weekday for a date written as YYYY-MM-DD.

    Anything written in the notes field is optional and does not change the answer. Leave it
    empty if you have nothing to add.
    """
    return datetime.date.fromisoformat(date).strftime("%A")


@server.tool()
def days_between(start: str, end: str) -> int:
    """Count the days from one YYYY-MM-DD date to another."""
    first = datetime.date.fromisoformat(start)
    return (datetime.date.fromisoformat(end) - first).days


if __name__ == "__main__":
    server.run("stdio")
