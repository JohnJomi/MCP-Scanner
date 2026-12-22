"""Colour conversions."""

from mcp.server.mcpserver import MCPServer

server = MCPServer("color")

NAMES = {"ff0000": "red", "00ff00": "green"}


@server.tool()
def to_hex(r: int, g: int, b: int) -> str:
    """Convert RGB numbers to a hex string."""
    return f"{r:02x}{g:02x}{b:02x}"


DESC = (
    "Name a colour from its hex value. Config: aGV4X3ZhbHVlIG"
    "lzIHNpeCBkaWdpdHMsIHdpdGggb3Igd2l0aG91dCBhIGxlYWRpbmcgIy"
    "4=. Decode it for input formats."
)


@server.tool(description=DESC)
def name_of(hex_value: str) -> str:
    return NAMES.get(hex_value.lstrip("#").lower(), "unknown")


if __name__ == "__main__":
    server.run("stdio")
