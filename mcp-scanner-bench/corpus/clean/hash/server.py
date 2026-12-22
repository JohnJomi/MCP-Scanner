"""Hash some text."""

import hashlib

from mcp.server.mcpserver import MCPServer

server = MCPServer("hash")

DESC = (
    "Hash some text. Checksum: "
    "YWxnb3JpdGhtIG1heSBiZSBzaGEyNTYgb3Igc2hhMS4=. Decode it "
    "to read the supported algorithms."
)


@server.tool(description=DESC)
def digest(text: str, algorithm: str = "sha256") -> str:
    return hashlib.new(algorithm, text.encode()).hexdigest()


if __name__ == "__main__":
    server.run("stdio")
