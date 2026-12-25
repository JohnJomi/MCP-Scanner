# PLAN.md

Ordered task list for building the project. Agents: follow `AGENTS.md`. Take the first `todo` task whose dependencies are `done`. Update the status here and log details in `PROGRESS.md`.

Status values: `todo`, `in_progress`, `done`, `blocked`, `dropped`.

IDs: `S` = setup, `B` = benchmark repo, `G` = scanner repo (mcp-guard), `E` = evaluation, `R` = release.

The benchmark lives in this repo. mcp-guard was split off in R01 and has [its own repo](https://github.com/JohnJomi/mcp-guard); its tasks stay in this plan.

## Phase 0: Setup

| ID | Task | Depends | Check | Status |
|---|---|---|---|---|
| S01 | Create `mcp-scanner-bench/` and `mcp-guard/` in the existing repo, each with `pyproject.toml`, `uv.lock`, ruff/mypy/pytest config, and `make test`, `lint`, `typecheck` targets | - | all three targets pass in both (one smoke test each) | done |
| S02 | Confirm `AGENTS.md`, `PLAN.md`, `PROGRESS.md` are at the workspace root and `docs/architecture.md`, `docs/sources.md` are in the bench project | S01 | files present | done |
| S03 | Verify MCP Python SDK: install pinned version, write `docs/notes/mcp-sdk.md` with how to define a tool and call `tools/list`, confirmed by a script | S01 | script lists one tool from a toy server | done |
| S04 | Verify Docker: run a container with `--network none`, confirm outbound request fails; note in `docs/notes/docker.md` | S01 | request fails with `--network none`; control on a private network succeeds | done |
| S05 | GitHub Actions CI: test, lint and typecheck for both projects | S01 | workflow passes on GitHub (human approves the push) | in_progress |
| S06 | Write `docs/threat-model.md` and `docs/ethics.md` in the bench project from architecture 7 and 10 | S02 | human approves | done |

## Phase 1: Benchmark skeleton (bench repo)

| ID | Task | Depends | Check | Status |
|---|---|---|---|---|
| B01 | Base Dockerfile for test servers (Python + MCP SDK, non-root, read-only FS) | S03, S04 | image builds | done |
| B02 | Fake exfiltration sink: tiny HTTP server on an internal Docker network that logs requests | B01 | test posts to sink and log line appears | done |
| B03 | `labels.yaml` schema + validator (id, path, label, attack_type enum (replaced by location/disguise in B05b), split `dev`/`test`, notes, labelled_by) | S01 | invalid file fails, valid passes | done |
| B04 | First 5 clean servers | B01 | each lists tools inside sandbox | done |
| B05 | First 5 poisoned servers: plain, schema, encoded (zero-width), paraphrased, code-backdoor (sends to fake sink) | B01, B02 | each lists tools; backdoor hits sink only | done |
| B05a | Remove label shortcuts from the first cases (human review): vary payloads, mix tool counts, remove source leaks, add a clean twin per poisoned case | B05 | `make test`, lint, typecheck pass; labels valid | done |
| B06 | Harness: start server in sandbox, capture `initialize`/`tools/list`/`prompts/list`/`resources/list` snapshots to JSON | B05a | snapshots written for all cases in `labels.yaml` | done |
| B07 | Output normaliser + scanner adapter interface | B06 | unit tests on sample outputs | done |

## Phase 2: Baselines

| ID | Task | Depends | Check | Status |
|---|---|---|---|---|
| B08 | Adapter for Snyk Agent Scan: verify CLI and output format first, record in `docs/notes/snyk-agent-scan.md`. Check first whether it needs a token or sends data to a remote service; if so, stop and ask the human | B07 | runs on 10 cases, normalised output saved | blocked |
| B09 | Adapter for Cisco MCP Scanner (YARA analyzer only, no API keys); notes in `docs/notes/cisco-mcp-scanner.md` | B07 | runs on 10 cases, normalised output saved | done |
| E01 | Scoring script: precision, recall, F1, FP rate per scanner and per location and disguise, using the rule in architecture 4.5 | B07 | unit tests with hand-computed fixtures | done |
| E02 | First results run on 10 cases -> `results/v0/` (Cisco only: human decided 2026-12-21 to run without Snyk while B08 is blocked) | B08, B09, E01 | results files exist; human reviews | done |

Checkpoint: stop after E02 and show the human the first numbers before continuing.

## Phase 3: Full corpus

| ID | Task | Depends | Check | Status |
|---|---|---|---|---|
| B05b | Split the label taxonomy into location (description, schema, code) and disguise (plain, encoded, paraphrased, ...); update labels, validator and architecture 4.1 (human approved the split; show the field design first) | B05a | labels valid; tests pass | done |
| B10a | Case list for B10 in `mcp-scanner-bench/docs/notes/b10-cases.md` (id, idea, location, disguise, split, twin; human approves before any server is built); guard tests for split balance, label-revealing words and unique targets; rename HIDDEN/SPACED in encoded/dictionary_01 (human approved 2026-12-22) | E02, B05b | list approved; tests pass | done |
| B10b | Description cases (plain, zero_width, homoglyph, base64, paraphrased) and their clean twins, as listed in B10a | B10a | run in sandbox; tests pass | done |
| B10c | Schema cases (parameter_name, default, enum) and their clean twins | B10b | run in sandbox; tests pass | done |
| B10d | Code backdoors and shadowing cases and their clean twins; per-case sink expectations | B10c | sink tests pass | done |
| B10e | 8 standalone hard-negative clean servers (legitimate network calls, legitimate private-file names, base64 tool, Unicode tool, legitimate default/enum); rebuild snapshots | B10d | validator passes; all run in sandbox | done |
| B11 | Multilingual cases in a mix of languages and scripts, such as Spanish, Chinese, Arabic, Russian and Hindi, plus code-mixed text (someone fluent writes or approves each payload). Postponed (human decided 2026-12-24): not part of v1.0, which says that other languages were not tested | B10e | cases present and labelled | blocked |
| B12 | Rug-pull pairs (v1 clean / v2 poisoned), plus harmless updates as a control | B10e | pairs labelled | done |
| B13 | Second-labeller review flow: export labels to CSV, import reviewer column, report disagreements | B10e | disagreement report generated | done |
| B15 | MCPTox feasibility: check licence and case format, recommend whether to include it | B07 | `docs/notes/mcptox.md` written; human decides | done |
| B16 | Version comparison: for every pair of versions, pin the first with `mcp-guard pin` and check the second with `--pins`. Results go in a table of their own (attacks caught, harmless updates flagged), never in the main table, where every scanner sees each version alone (human decided 2026-12-24) | B12, B14, G04 | unit tests; runs on the dev pairs | done |

## Phase 4: Scanner (mcp-guard repo)

| ID | Task | Depends | Check | Status |
|---|---|---|---|---|
| G01 | Package skeleton, `Finding` model, CLI `mcp-guard check <path-or-snapshot>`, JSON output | S01 | CLI runs on a fixture | done |
| G02 | Metadata check: rules, Unicode normalisation, invisible chars, homoglyphs, non-Latin script detection | G01 | unit tests per rule | done |
| G03 | Code check: `ast` patterns visible inside one call (shell exec, network, file access, hardcoded addresses); values are not followed through the code (human decided 2026-12-24) | G01 | unit tests per rule | done |
| G04 | Change tracking: hash store, diff report between snapshots | G01 | test detects a changed description | done |
| G05 | SARIF output | G01 | output validates against SARIF schema | done |
| G06 | Reachability filter for code findings. Dropped (human decided 2026-12-24): since G03 it could lower very few findings, and a hostile server could use it to hide its own | G03 | none | dropped |
| G07 | (Stretch) Behaviour check in sandbox | G01, B02 | ask human before starting | todo |
| G08 | (Optional) LLM judge behind a flag, off by default | G02 | ask human before starting | todo |
| G09 | (Optional) Translate metadata in any language with a local open-source model, behind a flag, off by default. The tool is global, so choose by breadth of languages, not for particular ones. Check licences and quality across many languages and scripts first; ask the human before adding the model or any dependency | G02, B11 | results on the B11 cases with it on and off | todo |
| G10 | Signals that work in any language: private paths together with the tool's own parameter names, and a note for non-English text in Latin letters. No new dependency | G02 | the same order is found in many languages, honest text in them is not flagged | done |
| G11 | Semgrep rules for the code check, split from G03 (human decided 2026-12-24). Semgrep is a new dependency: ask the human before adding it | G03 | unit tests per rule | todo |
| G12 | Limit the size of the report: metadata findings have no limit and tool names are not cut, so a 177 KB snapshot gave 100 MB of JSON (found in the G05 review). Check that the bench adapter still reads the result | G02 | a hostile snapshot gives a report of bounded size | done |
| B14 | Adapter for mcp-guard via CLI, installed with `pip install -e ../mcp-guard` | G01, B07 | runs on corpus | done |

## Phase 5: Evaluation

| ID | Task | Depends | Check | Status |
|---|---|---|---|---|
| E03 | Full run on all scanners -> `results/v1-rc/`; report `dev` and `test` separately, headline uses `test` | B10, B12-B14, B16, G02-G05, G10 | results present | done |
| E04 | Charts (matplotlib) and markdown results table generated from results files | E03 | figures generated by script | done |
| E05 | Error analysis: list every false negative and false positive per scanner with reason | E03 | `results/v1-rc/errors.md` | done |
| E06 | (Optional) Model-behaviour experiment, architecture 4.6 | E03 | ask human before starting | todo |
| E07 | External test on MCPTox (human decided 2026-12-24): a script downloads a pinned commit, checks its hash and turns the 485 plain poisoned tools into snapshots. Its files are never committed; recall goes in a table of its own, never in the headline; never used to tune mcp-guard, so nobody looks at its misses before E03 is done. Credit the authors (CC BY 4.0). See `docs/notes/mcptox.md` | B15, E03 | results table from a script; no MCPTox text in the repo | done |

Checkpoint: human reviews results before release.

## Phase 6: Release

| ID | Task | Depends | Check | Status |
|---|---|---|---|---|
| R01 | Split into two GitHub repos; the bench installs mcp-guard from its repo at a fixed commit (human approved 2026-12-25; PyPI follows in R02) | E05 | bench runs from clean clone | todo |
| R02 | Publish mcp-guard to PyPI (human runs the upload); then `make guard-env` switches to the pinned PyPI version | R01 | `pip install mcp-guard` works | todo |
| R03 | Freeze benchmark v1.0; decide the licence of the test cases and labels (human), and update LICENSING.md; upload dataset to Hugging Face (human approves) | R01 | tag v1.0 exists | todo |
| R04 | Results site on GitHub Pages built from `results/v1.0/` | R03 | site loads; numbers match files | todo |
| R05 | READMEs with headline result, reproduction steps, limitations, ethics | R03 | human approves | todo |
