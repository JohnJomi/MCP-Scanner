# PROGRESS.md

Newest entries first. Each session appends an entry (format in AGENTS.md section 7).

## 2026-12-20 — B05 first 5 poisoned servers (done)
- What changed: corpus/{plain,schema,encoded,paraphrased,code_backdoor}/*/server.py, corpus/labels.yaml, tests/test_corpus.py
- Check run: `make test` -> 43 passed, 0 skipped (all 10 cases list and run tools in the sandbox; payloads reach the client; backdoor POSTs once to the sink); lint and typecheck pass
- Decisions: poisoned splits are dev = plain, encoded, code_backdoor; test = schema, paraphrased. One case per type so far, so B10 must add each type to both splits
- For B06/B07: folder names, case ids and image tags reveal the label. Scanners must receive each case under a neutral name, or results are leaked
- Tip: pytest files are independent and can be run as parallel processes to save time
- Open issues: labels not yet checked by a person
- Next task: B06

## 2026-12-20 — B04 first 5 clean servers (done)
- What changed: corpus/clean/*/server.py, corpus/labels.yaml, harness/sandbox/cases.py, tests/test_corpus.py, Makefile typecheck covers corpus
- Check run: `make test` -> 33 passed, 0 skipped (each server lists and runs its tools in the sandbox); lint and typecheck pass
- Decisions: each case is a folder with server.py, built FROM the base image by build_case; labelled_by is `claude`, not yet checked by a person
- Decisions: splits are dev = unit_converter, scratch_notes, style_guide; test = text_stats, job_queue. Do not tune mcp-guard on test cases
- Open issues: the human should review the labels; second labeller at B13
- Next task: B05

## 2026-12-20 — B03 labels.yaml schema and validator (done)
- What changed: harness/labels.py, tests/test_labels.py; added pyyaml 6.0.5 and types-pyyaml (human approved)
- Check run: `make test` -> 27 passed, 0 skipped (valid file passes, invalid files fail); lint and typecheck pass
- Decisions: clean cases have no attack_type; attack_type values are plain, schema, encoded, paraphrased, multilingual, shadowing, rug_pull, code_backdoor; paths are relative to the bench root and must exist under corpus/; one labeller is enough until B13
- Decisions: pyyaml is in the `harness` dependency group so it stays out of the server image (export with --no-default-groups)
- Open issues: rug-pull v1/v2 pairing has no field yet (decide at B12)
- Next task: B04

## 2026-12-20 — B02 follow-up: stronger isolation test (done)
- What changed: tests/test_sink.py, docs/notes/docker.md
- Check run: `make test lint typecheck` in the bench project -> passed
- Decisions: HTTP-only sink is accepted for now; the plan for SMTP, DNS and raw TCP is in docs/notes/docker.md
- Open issues: isolation verified on Docker Desktop (macOS) only; re-run on Linux in S05
- Next task: B03 (needs a YAML parser; ask before adding)

## 2026-12-20 — B02 fake exfiltration sink (done)
- What changed: harness/sandbox/sink.py, sink_server.py, run_args(network=...), tests/test_sink.py, tests/__init__.py
- Check run: `make test` -> 8 passed, 0 skipped (a sandboxed POST appears in the sink log); lint and typecheck pass
- Gotcha: plain --internal networks can reach the Docker host; the sink network uses gateway_mode_ipv4=isolated (docs/notes/docker.md)
- Open issues: sink records HTTP only, so B05 backdoors must exfiltrate over HTTP
- Next task: B03

## 2026-12-20 — B01 sandbox base image (done)
- What changed: harness/sandbox/ (Dockerfile, requirements.txt, run_args), tests/test_sandbox.py, `make sandbox-image`
- Check run: `make sandbox-image` -> built; `make test` -> 6 passed, 0 skipped; lint and typecheck pass
- Decisions: hash-checked install from uv.lock export; no host mounts, cases build FROM the base
- Open issues: B02 needs a variant of run_args on an internal network (run_args is --network=none)
- Next task: B02

## 2026-12-20 — S04 Docker network isolation verified (done)
- What changed: scripts/verify_network_isolation.sh, docs/notes/docker.md
- Check run: the script -> control connected, `--network none` blocked, PASS
- Gotcha: Docker Desktop must be started first (`open -a Docker`)
- Open issues: S05 needs a push and S06 needs human approval; both sit before B01 in PLAN.md
- Next task: B01 (approved plan); S05/S06 when the human agrees

## 2026-12-20 — S03 MCP SDK verified (done)
- What changed: mcp==2.4.0, scripts/toy_server.py, harness/sdk_check.py, tests/test_sdk.py, docs/notes/mcp-sdk.md
- Check run: `python -m harness.sdk_check` -> one tool (`add`) in auto and legacy modes; `make test lint typecheck` -> passed, 3 tests
- Gotcha: SDK 2.x negotiates via server/discover by default, not initialize (matters for B06)
- Next task: S04

## 2026-12-20 — S02 docs in place (done)
- Check run: `ls` -> all five files present
- Next task: S03

## 2026-12-20 — S01 project skeletons (done)
- What changed: mcp-scanner-bench/ (harness/) and mcp-guard/ (src/mcp_guard/), each with pyproject.toml, uv.lock, Makefile, smoke test
- Check run: `make test lint typecheck` -> passed in both (1 test each)
- Decisions: uv with Python 3.12 (system python3 is 3.9.6); hatchling 1.33.0 as build backend
- Open issues: none
- Next task: S02

## 2026-12-20 — Plan and architecture fixes (human approved)
- What changed: PLAN.md, docs/architecture.md
- Decisions: one git repo until R01; `dev`/`test` split, headline from `test` only; per-attack precision uses the full clean set of the same split; E03 waits for G02-G06; added S05, S06, B15, E06
- Open issues: UNVERIFIED whether Snyk Agent Scan needs a token or remote service (check at B08)
- Next task: S01

## 2026-12-19 — Project planned (no code yet)
- What exists: AGENTS.md, PLAN.md, PROGRESS.md, docs/architecture.md
- Decisions: two repos (benchmark + scanner), developed side by side, split at release; no agent frameworks; core benchmark needs no API keys
- Open issues: read arXiv 2607.11086, 2604.01905, 2601.07395 before Phase 3 to avoid duplicating published work
- Next task: S01
