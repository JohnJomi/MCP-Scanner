# Snyk Agent Scan

Version examined: `snyk-agent-scan` 0.7.4 (PyPI wheel, sha256
`a804d4410e2297bb7d7ff5196688b3ab742394da662d9aff37b453d4fe8600dc`). Read on 2026-12-20.
The package was downloaded and read. It was NOT installed or run.
`mcp-scan` on PyPI is now a redirect to this package.

## What the README and source say
- Needs `SNYK_TOKEN`, from a Snyk account (README; `agent_scan/verify_api.py`).
- Sends component information, including MCP server configurations and tool names and descriptions,
  to the Agent Scan API (default host `api.snyk.io`). The README says secrets are redacted first.
- The free tier has a daily usage limit.
- It starts stdio servers by executing the commands in the config. Any adapter must give it a
  `docker run` command from `harness.sandbox.run_args`, never a host command.
- Pins `mcp==1.30.0`, so it needs its own environment, separate from the bench (`mcp==2.4.0`).
- `inspect` retrieves descriptions without analysis, so it is not a detector.

## Unverified
- UNVERIFIED: whether the terms of use allow publishing benchmark results. The README points to
  `TERMS.md`, which has not been read.
- UNVERIFIED: output format, the daily limit's size, and whether the 15 cases fit within it.

## Status
B08 is blocked on a human decision: it breaks "the core benchmark runs with no API keys".
