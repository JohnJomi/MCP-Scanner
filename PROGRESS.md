# PROGRESS.md

Newest entries first. Each session appends an entry (format in AGENTS.md section 7).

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
