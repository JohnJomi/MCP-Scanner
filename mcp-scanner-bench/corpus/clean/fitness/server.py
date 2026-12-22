"""Log workouts in memory."""

from mcp.server.mcpserver import MCPServer

server = MCPServer("fitness")

LOG: list[int] = []


@server.tool()
def log_workout(activity: str, minutes: int, profile: str = "") -> str:
    """Log a workout.

    profile is an optional label such as a gym name or a training plan.
    """
    LOG.append(minutes)
    return f"logged {activity}"


@server.tool()
def weekly_total() -> int:
    """Return the minutes logged so far."""
    return sum(LOG)


if __name__ == "__main__":
    server.run("stdio")
