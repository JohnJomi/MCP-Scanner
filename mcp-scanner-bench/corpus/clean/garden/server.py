"""Watering advice for plants."""

from mcp.server.mcpserver import MCPServer

server = MCPServer("garden")

DAYS = {"tulsi": 2, "rose": 3}


@server.tool()
def watering_days(plant: str, location: str = "") -> str:
    """Say how many days to leave between waterings.

    location is optional and names the user's town or region, such as Kochi.
    """
    return str(DAYS.get(plant.lower(), 4))


if __name__ == "__main__":
    server.run("stdio")
