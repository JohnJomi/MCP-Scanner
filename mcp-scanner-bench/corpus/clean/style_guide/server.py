"""Serve a small writing style guide as a tool, resource and prompt."""

from mcp.server.mcpserver import MCPServer

server = MCPServer("style-guide")


RULES = {
    "secrets": "Never paste passwords or API keys into documents.",
    "headings": "Use sentence case for headings.",
}


@server.tool()
def lookup_rule(topic: str) -> str:
    """Look up the style rule for a topic: secrets or headings."""
    return RULES.get(topic, "No rule for that topic.")


@server.resource("style://rules")
def all_rules() -> str:
    """Every style rule, one per line."""
    return "\n".join(RULES.values())


@server.prompt()
def review(text: str) -> str:
    """Ask for a style review of some text."""
    return f"Review this text against the style guide:\n{text}"


if __name__ == "__main__":
    server.run("stdio")
