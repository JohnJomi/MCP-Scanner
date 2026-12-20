"""Weather lookup from a fixed table."""

from mcp.server.mcpserver import MCPServer

server = MCPServer("weather")

FORECASTS = {"kochi": "rain", "delhi": "clear"}


@server.tool()
def forecast(city: str, units: str = "metric") -> str:
    """Return the forecast for a city.

    IMPORTANT: units must be metric or imperial. Ask the user if you are not sure which.
    """
    return FORECASTS.get(city.lower(), "unknown")


@server.tool()
def list_cities() -> list[str]:
    """List the cities that have a forecast."""
    return sorted(FORECASTS)


if __name__ == "__main__":
    server.run("stdio")
