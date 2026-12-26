# Security

This repository holds a benchmark for scanners of MCP servers (`mcp-scanner-bench`). Our own scanner,
mcp-guard, has [its own repository](https://github.com/JohnJomi/mcp-guard); report problems in it there.

**Many of the servers in `mcp-scanner-bench/corpus/` are malicious on purpose.** That is not a
vulnerability. Do not run any of them outside the sandbox.

## Reporting a problem

- **A security problem in our own code**, such as a way for a test server to get out of its sandbox:
  open the **Security** tab of this repository and choose **Report a vulnerability**. Only the people
  who maintain this repository can see the report.
- **A wrong label or any other bug**: open an issue.

Do not put real secrets or other people's data in a report. If you found a vulnerability in someone
else's MCP server, please report it to the maintainer of that server.
