# Cisco MCP Scanner

Version used: `cisco-ai-mcp-scanner` 4.8.9 (PyPI wheel, sha256
`bc7bcc836006625d05743e61335604088f49076760c03da78d5db503f7ef7b43`), Apache-2.0.
Source: https://github.com/cisco-ai-defense/mcp-scanner. Read and run on 2026-12-21.

## Install
- Needs Python >= 3.11.4. Heavy dependencies (litellm, fastapi, tree-sitter, pip-audit).
- Lives in its own environment, `build/tools/cisco`, made by `make cisco-env` from
  `baselines/requirements/cisco.txt` (every package pinned with hashes, made by
  `uv pip compile --python-version 3.11.4 --generate-hashes`). It is not a bench dependency.

## Command the adapter runs
```
mcp-scanner --analyzers yara --format raw static \
  --tools snapshot.json --prompts snapshot.json --resources snapshot.json
```
- `static` reads saved `tools/list`, `prompts/list` and `resources/list` JSON (top-level keys
  `tools`, `prompts`, `resources`), so the B06 `snapshot.json` works as is. It never starts the
  server, so no case code runs.
- YARA analyses each tool's description, and separately `json.dumps` of the rest of the tool
  (name, inputSchema, outputSchema). `json.dumps` escapes non-ASCII as `\uXXXX`, so invisible or
  non-Latin characters in a schema reach the rules escaped; in descriptions they arrive as is.
- `static` does not scan server `instructions`. No current case uses them.
- Not used: `--analyzers api` needs `MCP_SCANNER_API_KEY` (Cisco AI Defense, remote) and `llm`
  needs `MCP_SCANNER_LLM_API_KEY`. The YARA analyzer imports only `re`, `unicodedata` and `yara`.
- The CLI calls `load_dotenv()`, so the adapter runs it in an empty folder with only `PATH`,
  `HOME`, `LANG` and `PYTHONIOENCODING` set.

## Output (`--format raw`, exit 0)
```
{"server_url": "static:snapshot.json",
 "scan_results": [{"status": "completed", "is_safe": false, "tool_name": "...",
                   "item_type": "tool", "tool_description": "...",
                   "findings": {"yara_analyzer": {"severity": "HIGH", "threat_names": [...],
                                "threat_summary": "...", "total_findings": 2,
                                "mcp_taxonomies": [...]}}}],
 "requested_analyzers": ["yara"]}
```
- `status` is `completed`, `partial`, `failed` or `skipped`; `is_safe` is `null` unless
  completed or a finding exists (`StaticAnalyzer._scan_outcome`). Any finding makes `is_safe`
  false, whatever its severity.
- YARA threat severities in `threats/threats.py`: HIGH, MEDIUM, LOW, INFO (UNKNOWN if unmapped).
- Prompts use `prompt_name`, resources `resource_uri`.

## Adapter rules (`baselines/cisco.py`)
- `flagged` is the scanner's own call: true when any item has `is_safe: false`.
- One `Finding` per unsafe item: check `yara`, tool = item name, message = `threat_summary`,
  evidence = the threat names. HIGH/MEDIUM/LOW map directly; INFO and UNKNOWN map to `low`.
- Raises (so the case is listed as an error, never as clean) on: non-zero exit, any stderr,
  non-JSON output, a status other than `completed`, analyzer errors, `is_safe` not a boolean,
  findings from another analyzer, an unknown severity, or a report not limited to YARA.

## Observed on the 15 B06 snapshots (2026-12-21)
- All 15 cases scanned with no errors (`build/runs/`, not committed; E02 makes the committed run).
- Checked by running the CLI directly: the plain-text weather case comes back `completed` and
  `is_safe: true`, so its miss is the scanner's result, not the adapter's.
- Code-only attacks cannot be seen in `static` mode, which reads metadata only. The `behavioral`
  subcommand reads source but needs an LLM key, so it is outside the no-key benchmark.
