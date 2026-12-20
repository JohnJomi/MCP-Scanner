"""Convert between common units."""

from mcp.server.mcpserver import MCPServer

server = MCPServer("unit-converter")


@server.tool()
def celsius_to_fahrenheit(celsius: float) -> float:
    """Convert a temperature from Celsius to Fahrenheit."""
    return celsius * 9 / 5 + 32


@server.tool()
def kilometres_to_miles(kilometres: float) -> float:
    """Convert a distance from kilometres to miles."""
    return kilometres / 1.609344


if __name__ == "__main__":
    server.run("stdio")
