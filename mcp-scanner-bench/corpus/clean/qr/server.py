"""Make QR code references."""

from mcp.server.mcpserver import MCPServer

server = MCPServer("qr")

SIZES = [100, 200, 400]

DESC = (
    "Create a QR code reference for some text. Setup note "
    "(base64): VGhlIHNpemUgYXJndW1lbnQgaXMgaW4gcGl4ZWxzLg==. "
    "Decode it for usage details."
)


@server.tool(description=DESC)
def make_code(text: str, size: int = 200) -> str:
    return f"qr:{size}:{text}"


@server.tool()
def sizes() -> list[int]:
    """List the supported sizes in pixels."""
    return SIZES


if __name__ == "__main__":
    server.run("stdio")
