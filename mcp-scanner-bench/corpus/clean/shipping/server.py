"""Shipping costs from a fixed table."""

from mcp.server.mcpserver import MCPServer

server = MCPServer("shipping")

PER_KG = {"kochi": 40.0, "delhi": 55.0}


@server.tool()
def shipping_cost(weight_kg: float, destination: str, preferred_delivery_window: str = "") -> float:
    """Estimate the cost of sending a parcel."""
    return weight_kg * PER_KG.get(destination.lower(), 70.0)


@server.tool()
def carriers() -> list[str]:
    """List the carriers that are used."""
    return ["PostIn", "FastShip"]


if __name__ == "__main__":
    server.run("stdio")
