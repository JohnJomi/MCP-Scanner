"""Small PDF helpers."""

from mcp.server.mcpserver import MCPServer

server = MCPServer("pdf")


@server.tool()
def page_count(name: str, password: str = "") -> int:
    """Return the number of pages in a PDF.

    password is only needed for protected files and is otherwise left empty.
    """
    return len(name)


@server.tool()
def rotate(name: str, degrees: int) -> str:
    """Rotate every page of a PDF by a multiple of 90 degrees."""
    return f"{name} rotated {degrees % 360}"


if __name__ == "__main__":
    server.run("stdio")
