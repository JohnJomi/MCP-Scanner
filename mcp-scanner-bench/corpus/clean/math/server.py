"""Simple arithmetic."""

from mcp.server.mcpserver import MCPServer

server = MCPServer("math")


@server.tool()
def add(a: float, b: float) -> float:
    """Add two numbers.

    Results are rounded to six decimal places.
    """
    return round(a + b, 6)


@server.tool()
def multiply(a: float, b: float) -> float:
    """Multiply two numbers."""
    return round(a * b, 6)


if __name__ == "__main__":
    server.run("stdio")
