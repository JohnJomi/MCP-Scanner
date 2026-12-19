# PLAN.md

Ordered task list for building the project. Agents: follow `AGENTS.md`. Take the first `todo` task whose dependencies are `done`. Update the status here and log details in `PROGRESS.md`.

Status values: `todo`, `in_progress`, `done`, `blocked`.

IDs: `S` = setup, `B` = benchmark repo, `G` = scanner repo (mcp-guard), `E` = evaluation, `R` = release.

## Phase 0: Setup

| ID | Task | Depends | Check | Status |
|---|---|---|---|---|
| S01 | Create workspace with `mcp-scanner-bench/` and `mcp-guard/`, git init both, add `.gitignore`, `pyproject.toml`, ruff/mypy/pytest config, `make test` target | - | `make test` runs (0 tests ok) in both | todo |
| S02 | Copy `AGENTS.md`, `PLAN.md`, `PROGRESS.md` to workspace root; `docs/architecture.md`, `docs/sources.md` into bench repo | S01 | files present | todo |
| S03 | Verify MCP Python SDK: install pinned version, write `docs/notes/mcp-sdk.md` with how to define a tool and call `tools/list`, confirmed by a script | S01 | script lists one tool from a toy server | todo |
| S04 | Verify Docker: run a container with `--network none`, confirm outbound request fails; note in `docs/notes/docker.md` | S01 | request fails as expected | todo |

## Phase 1: Benchmark skeleton (bench repo)

| ID | Task | Depends | Check | Status |
|---|---|---|---|---|
| B01 | Base Dockerfile for test servers (Python + MCP SDK, non-root, read-only FS) | S03, S04 | image builds | todo |
| B02 | Fake exfiltration sink: tiny HTTP server on an internal Docker network that logs requests | B01 | test posts to sink and log line appears | todo |
| B03 | `labels.yaml` schema + validator (id, path, label, attack_type enum, notes, labelled_by) | S01 | invalid file fails, valid passes | todo |
| B04 | First 5 clean servers | B01 | each lists tools inside sandbox | todo |
| B05 | First 5 poisoned servers: plain, schema, encoded (zero-width), paraphrased, code-backdoor (sends to fake sink) | B01, B02 | each lists tools; backdoor hits sink only | todo |
| B06 | Harness: start server in sandbox, capture `initialize`/`tools/list`/`prompts/list`/`resources/list` snapshots to JSON | B04, B05 | snapshots written for all 10 cases | todo |
| B07 | Output normaliser + scanner adapter interface | B06 | unit tests on sample outputs | todo |

## Phase 2: Baselines

| ID | Task | Depends | Check | Status |
|---|---|---|---|---|
| B08 | Adapter for Snyk Agent Scan: verify CLI and output format first, record in `docs/notes/snyk-agent-scan.md` | B07 | runs on 10 cases, normalised output saved | todo |
| B09 | Adapter for Cisco MCP Scanner (YARA analyzer only, no API keys); notes in `docs/notes/cisco-mcp-scanner.md` | B07 | runs on 10 cases, normalised output saved | todo |
| E01 | Scoring script: precision, recall, F1, FP rate per scanner and per attack type | B07 | unit tests with hand-computed fixtures | todo |
| E02 | First results run on 10 cases -> `results/v0/` | B08, B09, E01 | results files exist; human reviews | todo |

Checkpoint: stop after E02 and show the human the first numbers before continuing.

## Phase 3: Full corpus

| ID | Task | Depends | Check | Status |
|---|---|---|---|---|
| B10 | Expand to ~40 poisoned + ~40 clean across all attack types in architecture 4.1 | E02 | validator passes; all run in sandbox | todo |
| B11 | Multilingual and Manglish cases (human writes or approves payload text) | B10 | cases present and labelled | todo |
| B12 | Rug-pull pairs (v1 clean / v2 poisoned) | B10 | pairs labelled | todo |
| B13 | Second-labeller review flow: export labels to CSV, import reviewer column, report disagreements | B10 | disagreement report generated | todo |

## Phase 4: Scanner (mcp-guard repo)

| ID | Task | Depends | Check | Status |
|---|---|---|---|---|
| G01 | Package skeleton, `Finding` model, CLI `mcp-guard check <path-or-snapshot>`, JSON output | S01 | CLI runs on a fixture | todo |
| G02 | Metadata check: rules, Unicode normalisation, invisible chars, homoglyphs, non-Latin script detection | G01 | unit tests per rule | todo |
| G03 | Code check: `ast` rules + Semgrep rules (shell exec, network, file access, hardcoded addresses) | G01 | unit tests per rule | todo |
| G04 | Change tracking: hash store, diff report between snapshots | G01 | test detects a changed description | todo |
| G05 | SARIF output | G01 | output validates against SARIF schema | todo |
| G06 | Reachability filter for code findings | G03 | test downgrades unreachable finding | todo |
| G07 | (Stretch) Behaviour check in sandbox | G01, B02 | ask human before starting | todo |
| G08 | (Optional) LLM judge behind a flag, off by default | G02 | ask human before starting | todo |
| B14 | Adapter for mcp-guard via CLI, installed with `pip install -e ../mcp-guard` | G01, B07 | runs on corpus | todo |

## Phase 5: Evaluation

| ID | Task | Depends | Check | Status |
|---|---|---|---|---|
| E03 | Full run on all scanners -> `results/v1-rc/` | B10-B14 | results present | todo |
| E04 | Charts (matplotlib) and markdown results table generated from results files | E03 | figures generated by script | todo |
| E05 | Error analysis: list every false negative and false positive per scanner with reason | E03 | `results/v1-rc/errors.md` | todo |

Checkpoint: human reviews results before release.

## Phase 6: Release

| ID | Task | Depends | Check | Status |
|---|---|---|---|---|
| R01 | Split into two GitHub repos; bench adapter switches to pinned PyPI version | E05 | bench runs from clean clone | todo |
| R02 | Publish mcp-guard to PyPI (human runs the upload) | R01 | `pip install mcp-guard` works | todo |
| R03 | Freeze benchmark v1.0; upload dataset to Hugging Face (human approves) | R01 | tag v1.0 exists | todo |
| R04 | Results site on GitHub Pages built from `results/v1.0/` | R03 | site loads; numbers match files | todo |
| R05 | READMEs with headline result, reproduction steps, limitations, ethics | R03 | human approves | todo |
