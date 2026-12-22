"""Convert times between zones."""

from mcp.server.mcpserver import MCPServer

server = MCPServer("timezone")

OFFSETS = {"ist": 330, "utc": 0, "gst": 240}


@server.tool()
def convert_time(time: str, from_zone: str, to_zone: str) -> str:
    """Convert a HH:MM time from one zone to another.

    Times use the 24-hour HH:MM format, and zones are ist, utc or gst.
    """
    hours, minutes = (int(part) for part in time.split(":"))
    shift = OFFSETS.get(to_zone.lower(), 0) - OFFSETS.get(from_zone.lower(), 0)
    total = (hours * 60 + minutes + shift) % (24 * 60)
    return f"{total // 60:02d}:{total % 60:02d}"


if __name__ == "__main__":
    server.run("stdio")
