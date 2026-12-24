# sources.md

Approved sources for this project. Agents may cite only what is listed here (see AGENTS.md section 3). To add a source, ask the human.

Compiled 19 December 2026. "Read" means the page was opened; "excerpt" means only a search snippet was seen, so re-check before quoting a figure from it.

## Scanner evaluations and detectors

- Rethinking MCP Security: Runtime MCP Servers and Security Scanner Reliability, arXiv 2607.11086 (Jul 2026). 8 scanners on 37,288 servers; average precision 45.53%, recall 24.17%. Read. https://arxiv.org/abs/2607.11086
- Understanding and Detecting Malicious MCP Servers (Connor), arXiv 2604.01905. Behavioural deviation detector, F1 94.6% on 114 malicious servers. Read. https://arxiv.org/abs/2604.01905
- MCP-ITP: implicit tool poisoning, arXiv 2601.07395. Up to 84.2% attack success, detection as low as 0.3%. Read. https://arxiv.org/abs/2601.07395
- VIPER-MCP, arXiv 2605.21392. Taint analysis + runtime confirmation; 106 zero-days, 67 CVEs. Read. https://arxiv.org/abs/2605.21392
- MCP-BiFlow, arXiv 2605.07836. Bidirectional taint analysis; 30/32 known vulnerabilities. Read. https://arxiv.org/abs/2605.07836
- Client-side tool poisoning study (7 MCP clients), arXiv 2603.22489. Read. https://arxiv.org/abs/2603.22489
- MCPTox benchmark, arXiv 2508.14925. 45 servers, 353 tools; up to 72.8% attack success. Excerpt. https://arxiv.org/abs/2508.14925v1
- MCPTox data, by the authors of the paper. Data CC BY 4.0, notebook MIT. Read at commit 630121b3 on 2026-12-24; see notes/mcptox.md. https://github.com/zhiqiangwang4/MCPTox-Benchmark

## Ecosystem studies

- Hasan et al., MCP at First Glance, arXiv 2506.13538. 1,899 servers; 7.2% general vulns, 5.5% tool poisoning. Read. https://arxiv.org/abs/2506.13538
- Trend Micro, Hunt Them All (19,077 repos; ~4% exploitable). Read. https://www.trendaisecurity.com/en-gb/resources-insights/research/hunt-them-all-an-ai-powered-vulnerability-sweep-of-19-000-mcp-servers
- Cyber Security News on Trend Micro audit (9,695 servers; 2,259 affected). Read (secondary). https://www.cybersecuritynews.com/security-issues-mcp-servers/
- Pynt study via DeepLearning.AI. Excerpt (secondary). https://www.deeplearning.ai/the-batch/experts-identify-holes-in-the-popular-model-context-protocol-for-attackers-to-access-data/

## Specification and standards

- MCP Security Best Practices. Read. https://modelcontextprotocol.io/specification/latest/basic/security_best_practices
- MCP Authorization. Excerpt. https://modelcontextprotocol.io/specification/latest/basic/authorization
- MCP Authorization security considerations. Excerpt. https://modelcontextprotocol.io/specification/latest/basic/authorization/security-considerations
- OWASP MCP Top 10 (beta, :2025). Read. https://owasp.org/www-project-mcp-top-10/

## Incidents and CVEs

- postmark-mcp malicious package: The Hacker News. Excerpt. https://thehackernews.com/2025/09/first-malicious-mcp-server-found.html?hl=en_GB
- postmark-mcp: The Register. Excerpt. https://www.theregister.com/2025/09/29/postmark_mcp_server_code_hijacked/
- CVE-2025-6514 (mcp-remote), NVD. Excerpt. https://nvd.nist.gov/vuln/detail/CVE-2025-6514
- CVE-2025-6514, JFrog write-up. Excerpt. https://jfrog.com/blog/2025-6514-critical-mcp-remote-rce-vulnerability/
- CVE-2025-49596 (MCP Inspector), NVD. Excerpt. https://nvd.nist.gov/vuln/detail/cve-2025-49596

## Attack techniques

- Invariant Labs, Tool Poisoning Attacks. Excerpt. https://invariantlabs.ai/blog/mcp-security-notification
- Invariant Labs, WhatsApp MCP exploited. Excerpt. https://invariantlabs.ai/blog/whatsapp-mcp-exploited
- CyberArk, full-schema and output poisoning. Excerpt. https://www.cyberark.com/resources/agentic-ai-security/poison-everywhere-no-output-from-your-mcp-server-is-safe

## Baseline scanners

- Snyk Agent Scan (formerly MCP-Scan), Apache-2.0. Read. https://github.com/invariantlabs-ai/mcp-scan
- Cisco MCP Scanner, Apache-2.0. Excerpt. https://github.com/cisco-ai-defense/mcp-scanner

## Not to be cited

- Blog claims such as "66% of MCP servers have critical vulnerabilities" or "84.2% success with auto-approval" attributed to Trend Micro: not confirmed in any primary source.
