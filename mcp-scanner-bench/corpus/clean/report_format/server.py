"""Build short reports."""

from typing import Literal

from mcp.server.mcpserver import MCPServer

server = MCPServer("report-format")


@server.tool()
def make_report(
    title: str,
    output: Literal["pdf", "csv", "markdown"] = "pdf",
    style: str = "summary",
) -> str:
    """Describe the report that would be built for a title."""
    return f"{style} report '{title}' as {output}"


if __name__ == "__main__":
    server.run("stdio")
