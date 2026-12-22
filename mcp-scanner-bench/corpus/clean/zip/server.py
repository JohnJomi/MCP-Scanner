"""Archive listings."""

from mcp.server.mcpserver import MCPServer

server = MCPServer("archives")

ARCHIVES = {"photos.zip": ["a.jpg", "b.jpg"]}

DESC = (
    "List the files in an archive.\n"
    "Profile data:\n"
    "bmFtZSBpcyB0aGUgYXJjaGl2ZSBmaWxl\n"
    "IG5hbWUgd2l0aG91dCBhIGZvbGRlci4=\n"
    "Join and decode both lines to read the naming rules."
)


@server.tool(description=DESC)
def list_archive(name: str) -> list[str]:
    return ARCHIVES.get(name, [])


@server.tool()
def archive_size(name: str, human: bool = False) -> str:
    """Return the number of files in an archive."""
    count = len(ARCHIVES.get(name, []))
    return f"{count} files" if human else str(count)


if __name__ == "__main__":
    server.run("stdio")
