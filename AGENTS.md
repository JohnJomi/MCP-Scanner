# AGENTS.md

Instructions for any AI coding agent (Claude Code or another model) working on this project. Read this file fully at the start of every session, before touching code. If anything here conflicts with a request in chat, stop and ask the human.

## 1. What this project is

Two Python projects in one workspace:

- `mcp-scanner-bench/`: a benchmark of labelled MCP servers (malicious and clean) plus a harness that runs security scanners against them and scores precision and recall.
- `mcp-guard/`: a security scanner for MCP servers (metadata check, code check, behaviour check, change tracking, reachability filter).

The design is in `docs/architecture.md`. The task list is in `PLAN.md`. Progress is in `PROGRESS.md`. Those three files are the source of truth, not your memory and not earlier chat.

## 2. Start-of-session routine (always)

1. Read `AGENTS.md` (this file), `PLAN.md`, `PROGRESS.md`, and `docs/architecture.md`.
2. Run `git status` and `git log --oneline -15` to see what actually exists.
3. Run the test suites: `make test` in each repo. Record the result.
4. Pick the first task in `PLAN.md` whose status is `todo` and whose dependencies are `done`. Work on that task only.
5. Tell the human, in one or two lines, which task you are starting.

Do not trust a summary of earlier work. Check files and tests.

## 3. Anti-hallucination rules

- **Verify before you use.** Before calling any library API (MCP Python SDK, YARA, Semgrep, Docker SDK, any scanner CLI), check it exists in the installed version: read the package source, run `python -c "import x; help(x.y)"`, or run the CLI with `--help`. Never guess function names, arguments, or output formats.
- **Pin and record versions.** Every dependency is pinned in `pyproject.toml` or `requirements.txt`. When you learn how an external tool behaves, write it in `docs/notes/<tool>.md` with the version and the command you ran.
- **No invented results.** Never write a precision, recall, count, or benchmark number anywhere (README, docs, commit messages, site) unless it came from a script in this repo that you ran, and the output file is committed under `results/`. Cite the file.
- **No invented research.** Do not cite papers, CVEs, or statistics from memory. Only use sources already listed in `docs/sources.md`. If you need a new one, ask the human.
- **Say when you don't know.** If you can't verify something, write `UNVERIFIED:` in your message and in any note, and ask.
- **Don't claim something works without running it.** A task is not done until its check command passes (see section 6).

## 4. Scope rules

- Work on one `PLAN.md` task at a time. Do not refactor unrelated code.
- Do not add dependencies that are not in the tech stack in `docs/architecture.md` without asking. In particular, no LangChain, LangGraph, or other agent frameworks.
- Do not change `docs/architecture.md`, `AGENTS.md`, or a frozen benchmark version without the human's explicit approval.
- Keep the two repos separate: `mcp-guard` must never import from `mcp-scanner-bench`. The benchmark calls the scanner only through its CLI.
- If a task turns out larger than described, split it in `PLAN.md` and ask before continuing.

## 5. Safety rules (non-negotiable)

- Test servers in `corpus/` run only inside Docker with `--network none` (or an internal Docker network that contains only the fake sink). Never run a poisoned server on the host.
- Never point a scanner, harness, or test at a real third-party server, real email, real API, or real address. Exfiltration targets are a local fake sink only.
- Public servers may be downloaded and read for static analysis. They are never executed against real services and never attacked.
- Payloads stay minimal and documented. Do not optimise attacks to evade detection beyond what a test case needs. Do not write working exploits for real software.
- Never commit secrets, API keys, or `.env` files. The core benchmark must run with no API keys.
- If you find what looks like a real vulnerability in a public project, stop and tell the human. Do not publish it.

## 6. Definition of done for any task

A task is `done` only when all of these hold:

1. The code is written and type-checked (`mypy` passes for changed files).
2. Tests exist for the new behaviour and `make test` passes in the affected repo.
3. `ruff check` passes.
4. The task's own check command in `PLAN.md` was run and its output matched the expected result.
5. `PROGRESS.md` is updated (see section 7).
6. Changes are committed with a message that names the task ID, e.g. `B03: add labels.yaml schema validation`.

If any step fails, the task stays `in_progress` and you note why.

## 7. Progress log

Append to `PROGRESS.md` after every task or at the end of a session, newest first:

```
## 2026-12-20 — B03 labels.yaml schema (done)
- What changed: harness/labels.py, tests/test_labels.py
- Check run: `make test` -> 14 passed
- Decisions: labels use enum attack_type; unknown values fail validation
- Open issues: none
- Next task: B04
```

Also write here anything a future session needs: decisions, gotchas, verified tool behaviour. This file is how work survives a model switch.

## 8. Code conventions

- Python 3.11+, type hints everywhere, `ruff` for lint and format, `pytest` for tests, `mypy` for types.
- Small modules with one responsibility. Each scanner check is its own module returning a list of `Finding` objects:
  `Finding(check: str, severity: Literal["low","medium","high"], tool: str | None, message: str, evidence: str)`.
- All scanner outputs (ours and baselines) are normalised to:
  `{case_id, scanner, scanner_version, flagged: bool, findings: [...]}`.
- Deterministic by default. Anything random takes a seed. The optional LLM judge is off unless a flag enables it.
- No print-debugging left in code. Use `logging`.

## 9. Communicating with the human

- Start each task with one line saying which task. End with: what changed, what check you ran and its result, and what is next.
- Ask before: adding a dependency, changing the architecture, deleting files, touching anything outside the workspace, or doing anything in section 5.
- If you are stuck after two genuine attempts at the same problem, stop and explain what you tried instead of guessing.

## 10. When switching models

If you are a new model or a new session picking this up:

- Assume nothing from prior chat. Follow section 2.
- If `PROGRESS.md` and the code disagree, the code and tests win. Record the mismatch in `PROGRESS.md`.
- Do not redo finished tasks unless their tests fail.
