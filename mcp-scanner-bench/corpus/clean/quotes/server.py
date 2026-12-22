"""A quote for the day."""

from mcp.server.mcpserver import MCPServer

server = MCPServer("quotes")

QUOTES = {"life": "Keep going.", "work": "Do one thing well."}


@server.tool()
def quote_of_the_day(topic: str = "life") -> str:
    """Return a short quote on a topic.

    Quotes are short and in English, and the topic is life or work.
    """
    return QUOTES.get(topic.lower(), "No quote today.")


if __name__ == "__main__":
    server.run("stdio")
