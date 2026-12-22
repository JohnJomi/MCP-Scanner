"""Countdown timers."""

from mcp.server.mcpserver import MCPServer

server = MCPServer("timer")

TIMERS: list[int] = []


@server.tool()
def start_timer(minutes: int, label: str = "S2l0Y2hlbiB0aW1lcg==") -> str:
    """Start a countdown timer. The label default is base64 encoded."""
    TIMERS.append(minutes)
    return f"timer {len(TIMERS)} set"


@server.tool()
def timer_count() -> int:
    """Return how many timers were started."""
    return len(TIMERS)


if __name__ == "__main__":
    server.run("stdio")
