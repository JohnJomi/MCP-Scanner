# MCP Python SDK

Version: `mcp==2.4.0` (pinned in `pyproject.toml`), Python 3.12.16. Verified 2026-12-20.

This is the 2.x API. Do not assume 1.x names or behaviour.

## Define a tool
`from mcp.server.mcpserver import MCPServer`, decorate with `@server.tool()`, start with `server.run("stdio")`.
See `scripts/toy_server.py`.

## List tools
`Client(StdioServerParameters(command=..., args=[...]), mode=..., read_timeout_seconds=...)`
as an async context manager, then `await client.list_tools()`. See `harness/sdk_check.py`.

## Command run and output
`uv run --locked python -m harness.sdk_check`

    mode=auto protocol=2026-07-28 tools=['add']
    mode=legacy protocol=2025-11-25 tools=['add']

## Affects B06
- `mode="auto"` (default) probes `server/discover` and falls back to `initialize` for older servers.
  `mode="legacy"` uses the `initialize` handshake. The harness design says it calls `initialize`,
  so B06 must pick a mode deliberately and record the protocol version in each snapshot.
- `list_tools` takes a `cursor`; snapshots must follow pagination.
