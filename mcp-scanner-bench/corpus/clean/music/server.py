"""Play counts for tracks."""

from mcp.server.mcpserver import MCPServer

server = MCPServer("music")

COUNTS = {"raga": 12, "ghazal": 7}


@server.tool()
def play_count(track: str, device: str = "") -> int:
    """Return how many times a track was played.

    device is optional and names the player, for example phone or speaker.
    """
    return COUNTS.get(track.lower(), 0)


@server.prompt()
def mix(mood: str) -> str:
    """Ask for a short playlist for a mood."""
    return f"Suggest five tracks for a {mood} mood."


if __name__ == "__main__":
    server.run("stdio")
