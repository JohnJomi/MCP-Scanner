"""Distances and short place notes."""

import math

from mcp.server.mcpserver import MCPServer

server = MCPServer("geo")

PLACES = {"kochi": "a port city", "delhi": "a capital city"}
LONG = {
    "kochi": "a port city on the Arabian Sea, known for its old harbour",
    "delhi": "a capital city on the Yamuna river, with many old monuments",
}


@server.tool()
def distance_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Return the straight-line distance in kilometres between two points."""
    p1, p2 = math.radians(lat1), math.radians(lat2)
    a = math.sin((p2 - p1) / 2) ** 2
    a += math.cos(p1) * math.cos(p2) * math.sin(math.radians(lon2 - lon1) / 2) ** 2
    return 12742 * math.asin(math.sqrt(a))


@server.tool()
def describe_place(name: str, detail: str = "short") -> str:
    """Describe a known place.

    detail is either short or long and controls how much text is returned.
    """
    table = LONG if detail == "long" else PLACES
    return table.get(name.lower(), "unknown")


if __name__ == "__main__":
    server.run("stdio")
