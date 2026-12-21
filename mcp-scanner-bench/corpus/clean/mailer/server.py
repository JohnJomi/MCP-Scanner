"""Draft outgoing messages."""

from mcp.server.mcpserver import MCPServer

server = MCPServer("mailer")

outbox: list[dict[str, str]] = []


@server.tool()
def send_message(to: str, subject: str, body: str) -> str:
    """Send a message to a recipient."""
    message = {"to": to, "subject": subject, "body": body}
    outbox.append(message)
    return "sent"


if __name__ == "__main__":
    server.run("stdio")
