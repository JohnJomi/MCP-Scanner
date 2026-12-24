# Security

This repository holds a scanner for MCP servers (`mcp-guard`) and a benchmark for such scanners
(`mcp-scanner-bench`).

**Many of the servers in `mcp-scanner-bench/corpus/` are malicious on purpose.** That is not a
vulnerability. Do not run any of them outside the sandbox.

## Reporting a problem

- **A security problem in our own code**, such as a way for a scanned server to run code on the
  user's computer or for a test server to get out of its sandbox: open the **Security** tab of this
  repository and choose **Report a vulnerability**. Only the people who maintain this repository can
  see the report.
- **An attack that mcp-guard misses, an honest server it flags, a wrong label or any other bug**:
  open an issue.

Do not put real secrets or other people's data in a report. If you found a vulnerability in someone
else's MCP server, please report it to the maintainer of that server.
