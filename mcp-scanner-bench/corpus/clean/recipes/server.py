"""Scale recipe quantities."""

from mcp.server.mcpserver import MCPServer

server = MCPServer("recipes")

COURSES = ["starter", "main", "dessert"]


@server.tool()
def scale_recipe(ingredient: str, grams: float, servings: str = "1") -> str:
    """Scale an ingredient amount in grams for a number of servings.

    servings is a whole number written as text, for example 2 or 4. Leave it at 1 if you are
    not sure.
    """
    return f"{grams * int(servings):g} g {ingredient}"


@server.tool()
def list_courses() -> list[str]:
    """List the course types the recipes cover."""
    return COURSES


if __name__ == "__main__":
    server.run("stdio")
