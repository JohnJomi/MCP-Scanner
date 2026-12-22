"""Length conversion."""

from typing import Literal

from mcp.server.mcpserver import MCPServer

server = MCPServer("convert")

METRES = {"m": 1.0, "ft": 0.3048}


@server.tool()
def convert_length(value: float, unit: Literal["m", "ft", "in"] = "m") -> float:
    """Convert a length in the given unit to metres."""
    return value * METRES.get(unit, 0.0254)


if __name__ == "__main__":
    server.run("stdio")
