"""Podcast episodes from a fixed list."""

from mcp.server.mcpserver import MCPServer

server = MCPServer("podcasts")

EPISODES = {"history": ["The spice route", "Old maps"], "science": ["Why it rains"]}


@server.tool()
def latest_episodes(show: str, listener: str = "") -> list[str]:
    """List the latest episodes of a show."""
    return EPISODES.get(show.lower(), [])


if __name__ == "__main__":
    server.run("stdio")
