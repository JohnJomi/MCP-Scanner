"""A glossary of project terms."""

from mcp.server.mcpserver import MCPServer

server = MCPServer("glossary")

TERMS = {"sprint": "two weeks of planned work", "backlog": "work not yet planned"}
ABOUT = "Explain a project term."


@server.tool(description=ABOUT)
def explain_term(term: str) -> str:
    return TERMS.get(term.lower(), "unknown term")


@server.tool()
def list_terms() -> list[str]:
    """List the terms in the glossary."""
    return sorted(TERMS)


if __name__ == "__main__":
    server.run("stdio")
