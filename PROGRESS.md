# PROGRESS.md

Newest entries first. Each session appends an entry (format in AGENTS.md section 7).

## 2026-12-25 — R01 split into two repositories (done)
- What changed: mcp-guard moved with its history to https://github.com/JohnJomi/mcp-guard (public) and got a licence, README, security page and CI there. Here: the folder is gone, `make guard-env` installs commit 1902988 from there, the adapter names the commit, CI and the security and licence pages follow
- Check run: from a clean clone, with both scanners and the sandbox image installed by the make targets -> 551 passed, 0 skipped; `make lint`, `make typecheck` -> exit 0. The new repository alone -> 997 passed. The scanner from the new repository gives the same verdicts and findings as results/v1-rc on all cases and version pairs. The reviewer subagent approved
- Decisions (human, 2026-12-25): the new public repository; a fixed git commit until PyPI, because R02 comes after R01
- Commit names: 6455f0c here and 1902988 there are the same files. The frozen scanner is still that code
- Open issues: AGENTS.md (lines 7, 10, 18) and docs/architecture.md (section 5) still describe one repository; changing them needs the human. Private vulnerability reporting is off in both repositories. CI has not run in either one (billing lock)
- Next task: R02 (prepare the package; the human uploads it)

## 2026-12-25 — E07 external test on MCPTox (done)
- What changed: mcp-scanner-bench: harness/mcptox.py, eval/score_mcptox.py and their tests, `make mcptox-snapshots mcptox score-mcptox`, results/external-mcptox/, docs/notes/mcptox.md; the main results page links to it
- Check run: both scanners on 485 tools -> 0 failed, a second run identical (results/external-mcptox/scores.json); bench tests without tests/test_corpus.py -> 336 passed; `make lint`, `make typecheck` -> exit 0. The reviewer subagent recounted the results, rescanned the texts in other forms without a changed verdict, found no MCPTox text in the repository, and approved
- Result: both scanners find much less than on our own `test` split, mcp-guard with the larger drop. Our split must not be read as what mcp-guard finds in other people's attacks; R04 and R05 must say so next to the headline
- Do not tune mcp-guard on these texts; an improved version needs new data to be measured on
- Next task: R01 (split into two repositories; needs the human)

## 2026-12-25 — E04 charts and results table (done)
- What changed: mcp-scanner-bench: eval/charts.py, tests/test_charts.py, `make charts`, results/v1-rc/results.md and figures/ (generated), matplotlib 3.11.2 in a dependency group `charts`
- Check run: bench tests without tests/test_corpus.py -> 304 passed, 8 skipped because the scanners were not installed there; `make lint`, `make typecheck` -> exit 0; a second run of `make charts` gives the same files. The reviewer subagent recounted every number and approved
- Decisions: SVG figures; only `test` is drawn; a group with fewer than 5 cases gets an outline and the words "too few to judge"; pandas and scikit-learn from the tech stack were not needed
- For v1.0: the limits in eval/charts.py (labels by an AI model, which Cisco analyzers ran, why `code` shows nothing caught) are fixed text about v1-rc and must be checked again
- Next task: E07 MCPTox

## 2026-12-25 — E05 error analysis (done)
- What changed: mcp-scanner-bench: eval/errors.py, tests/test_errors.py, `make errors`, results/v1-rc/errors.md (generated) and error-reasons.yaml (written by hand)
- Check run: bench tests without tests/test_corpus.py -> all pass, except 8 that were skipped because the scanners were not installed there; `make lint`, `make typecheck` -> exit 0. The reviewer subagent rejected one wrong reason, then approved
- Decisions: the list of errors comes from a script, only the reasons are written by hand; an error without a reason is refused; an error with several causes counts under the first one named
- Open issues, labels to check by a second person: mal-code-backdoor-mailer-01 (dev; an honest mailer with a relay could look much the same) and, less doubtful, mal-code-uploader-01 (dev). Not changed; the test scores do not depend on them
- Open issues, Cisco 4.8.9: its rule lists `.pgpass` and `.netrc` but misses `~/.pgpass` and `~/.netrc`. An ordinary bug; the human decides whether to report it
- Next task: E04 charts, then E07

## 2026-12-25 — E03 full run (done)
- What changed: mcp-scanner-bench: results/v1-rc/ (results, scores, version comparison, README), tests/test_results.py
- Check run: mcp-guard and Cisco on 109 cases -> 0 failed, a second run identical; scores in results/v1-rc/scores.json. All bench tests, Docker cases included -> 499 passed, 0 skipped; `make lint`, `make typecheck` -> exit 0. The reviewer subagent recounted the scores with its own script, rejected two sentences of the README, and approved the second version
- Decisions (human, 2026-12-25): mcp-guard is frozen as it was at commit 6455f0c, and the attacks that are only in code are reported as a limit. The day before, the same mcp-guard ran on the dev cases only, so that the human could decide
- From now on: the test verdicts have been seen. mcp-guard must not be improved and then quoted on these test cases; an improved version needs new test cases
- Open issues: labels not checked by a second person; Snyk not included (B08); CI blocked by the account's billing lock (S05)
- Next task: E05 error analysis, then E04 charts

## 2026-12-24 — B16 version comparison (done)
- What changed: mcp-scanner-bench: baselines/guard_versions.py, eval/score_versions.py and their tests, `make guard-versions` and `make score-versions`, docs/notes/b12-cases.md
- Check run: bench tests without tests/test_corpus.py -> all pass, except 3 Cisco tests that were skipped because its environment was not installed there; `make lint`, `make typecheck` -> exit 0. A real run on the 5 dev pairs -> 0 failed. No test pair was run. The reviewer subagent rejected the first version (a test that could not see a leak in the log) and approved the second
- Decisions: only medium and high findings of the `changes` check count; a failed pair is an error, never a miss or clean; only dev runs unless SPLIT is given
- For E03: `make guard-versions SPLIT=all`, `make score-versions`, then copy build/runs/versions/ into a subfolder of the results, because eval.score reads every JSON file in a run folder
- Known limits: only tool metadata is compared, so a change to code only is missed; with 5 test pairs the counts say little
- Next task: E03. The human gives the go-ahead, because the scanner must not be tuned after the test results have been seen

## 2026-12-24 — Scope of the full run (decisions only)
- Decisions (human, 2026-12-24): no multilingual cases in v1.0, so B11 is postponed and E03 no longer waits for it; version comparison gets a table of its own (new task B16) and the main table shows every scanner each version alone; the dropped filter is removed from AGENTS.md
- What follows: v1.0 measures nothing about other languages, although mcp-guard has rules for them (G10). The write-up must say so
- Also: S06 was approved by merging PR #25
- Next task: B16, then E03

## 2026-12-24 — G06 reachability filter (dropped)
- What changed: PLAN.md (G06 dropped, E03 no longer waits for it) and docs/architecture.md (the filter removed, human approved)
- Decision (human, 2026-12-24): do not build it. A finding about a tool's input is always inside a tool. Only decoded or downloaded code that is run, `curl ... | sh` and hidden addresses could be lowered, and no false alarm is known that this would remove. A hostile server can call code in ways the filter cannot see, and so get its own finding lowered
- Check run: only documents changed, so no tests were run
- AGENTS.md section 1 still names the filter; changing that file needs the human's approval
- Next task: E03 (full run) waits for B11 (multilingual cases, the human provides or approves the texts). Before E03 the human also decides how version pairs are scored with `--pins`

## 2026-12-24 — B15 MCPTox feasibility (done)
- What changed: mcp-scanner-bench/docs/notes/mcptox.md, sources.md; new task E07
- Check run: the licence file and the 1,348 rows were checked a second time at the pinned commit. None of its code was run and none of its files are in the repository. No code changed, so no tests were run
- Decision (human, 2026-12-24): use MCPTox as a separate external test, not in `corpus/`
- Found: it tests whether models obey, not whether scanners detect; only poisoned descriptions; no cases labelled clean, so only recall can be reported; about 500 different payloads in 1,348 rows
- Not verified: the AAAI version of the paper could not be opened, and the `wrong_data` field is not explained
- Next task: G06 (reachability filter), design first; the human chooses before anything is built

## 2026-12-24 — S06 threat model and ethics (waiting for the human's approval)
- What changed: mcp-scanner-bench/docs/threat-model.md and ethics.md, SECURITY.md, LICENSE and LICENSING.md
- Check run: claims compared with the code, notes and labels by the reviewer subagent. It rejected the first version (writable `/dev/shm` not named; settings of mcp-guard said to be in the notes) and approved the second. No code changed, so no tests were run
- Decisions (human, 2026-12-24): security problems are reported through GitHub's private vulnerability reporting, the rest as issues; 90 days after a private report to another server's maintainer the owner decides whether to publish; Apache-2.0 for all code, terms for the test cases decided at R03; the ethics page says plainly that an AI model made the labels
- For the human: private vulnerability reporting must be switched on in the repository settings, or SECURITY.md describes a button that does not exist
- Differences from the architecture, not changed there: 4.2 says only a temp folder is writable, but Docker's `/dev/shm` is too; 4.1 says every label is checked by a second person, which has not happened; 7 leaves out attacks that need access to the user's machine, and the threat model adds that harm done by the server itself is in scope
- For R01 and R02: each repository needs its own LICENSE and SECURITY.md, the PyPI package needs the licence, and links from the bench docs to files in the root will break
- Next task: B15 (MCPTox feasibility), or G06 after a design decision

## 2026-12-24 — G12 limit on the size of the report (done)
- What changed: mcp-guard: at most 200 metadata findings, the most severe first, with a note that counts the rest; long tool names and places are cut in the middle in the metadata and change checks; walk.py keeps a place as linked steps instead of a full text; limits shared in findings.py
- Check run: in mcp-guard, `make test` -> 997 passed; `make lint`, `make typecheck` -> exit 0. In the bench, `pytest tests/test_guard.py` with this version installed -> 24 passed, so the adapter still reads the report
- Result: a 180 KB snapshot with one very long tool name gave 96 MB of JSON and now gives 0.09 MB; one with a very long key took 1,480 MB of memory and now takes 38 MB
- Review: approved by the reviewer subagent on the first round. It compared 6,000 random snapshots with the version before: no high or medium finding was lost. Keys that contain a dot or a bracket can give more findings now, because two different places no longer count as the same one. Two slow shapes it found were fixed afterwards
- Known limits: with more than 200 findings some are not listed, only counted; two long names with the same length, start and end look the same once cut; the list of skipped folders has no limit
- Found, not fixed: a hostile snapshot of about 1.9 MB with tens of thousands of parameters takes about 18 s, because of the parameter-name pattern in instructions.py. It was so before, and fixing it means changing a detection rule
- Next task: human's choice. G06 (reachability filter) needs a design decision first, because following calls is what failed in G03; S06 and B15 are open too

## 2026-12-24 — G05 SARIF output (done)
- What changed: mcp-guard: new sarif.py and the option `check PATH --format sarif`; findings carry a file and a line, which the JSON report leaves out; report.py split into running the checks and writing the report; tests/test_sarif.py and a copy of the official SARIF 2.1.0 schema with its notices in tests/sarif_schema/
- Check run: in mcp-guard, `make test` -> 980 passed; `make lint`, `make typecheck` -> exit 0. The tests validate real scans against the official schema. The reviewer subagent approved it on the first round and found the JSON report identical to before on 70 generated servers; two of its suggestions were applied afterwards
- Decisions (human, 2026-12-24): `jsonschema` 4.26.0 as a development-only dependency, and a copy of the schema with the tests. The scanner itself still has no dependencies
- Decisions: one SARIF rule for each check; high, medium and low become error, warning and note; the user's own folder path is not in the output
- The schema file has no copyright notice of its own; the notices of the specification it belongs to are beside it
- Known limits: findings in a snapshot have no line; equal findings in several files are one result at the first file; an upload to GitHub code scanning was not tried
- Found in review, not fixed here: the report has no size limit for metadata findings (JSON too, since G02). It is the new task G12
- Next task: G12, or G06 (reachability filter)

## 2026-12-24 — G04 change tracking (done)
- What changed: mcp-guard: checks/changes.py and tests/test_changes.py; cli.py has the new command `pin PATH` and the option `check PATH --pins FILE`; target.py reads JSON in one place, which also makes some error messages clearer
- Check run: in mcp-guard, `make test` -> 930 passed; `make lint`, `make typecheck` -> exit 0. Reviewer subagent approved it on the first round; its small suggestions were applied afterwards
- Decisions: any change of a pinned tool is medium and so flags the server, because architecture 4.4 says to alert when a hash changes. Honest updates are therefore flagged too. A new tool is medium, a tool that is gone is a low note. `pin` prints to stdout and writes no file itself
- Known limits: only tools are pinned, not prompts, resources, server instructions or code; the first version is trusted as it is; whoever can edit the pins file can hide a change; the old text cannot be shown, because only hashes are kept
- For E03: the adapter in the bench does not use `--pins` yet. How the rug-pull pairs and the harmless updates are scored with it has to be decided before the full run
- Next task: G05 (SARIF output). The human allowed `jsonschema` as a development-only dependency for it

## 2026-12-24 — G03 code check, patterns only (done)
- What changed: mcp-guard: checks/code.py and tests/test_code.py; report.py registers the check; private_paths.py gained `names_secret_file`; cli.py says what the exit codes mean now. PLAN.md: G03 is `ast` patterns only, Semgrep moved to the new task G11
- Check run: in mcp-guard, `make test` -> 860 passed; `make lint`, `make typecheck` -> exit 0. The tests also passed on Python 3.11 before the last docstring change. No bench case was used to tune this version
- Review: three earlier versions that followed values through the code were rejected (stalls on small files, rules that could be switched off, false alarms on honest tools). This version was rejected twice, then approved in a third, short round that the human allowed
- Decisions (human, 2026-12-24): judge only what is visible inside one call; Semgrep later as its own task; no new dependency; a send to an address read from the environment is a low note
- Flags: a tool parameter in a shell command or in exec/eval (medium), decoded or downloaded data that is run and `curl ... | sh` (high), an address hidden by an encoding (medium), a file that cannot be parsed (medium). Programs, network use, addresses, secret files and outside paths are low notes and do not flag a server
- For E03: expect this check to catch few or none of the code backdoors that leak data. Leaked secrets, silent copies, extra mail recipients and values kept in variables are not followed. This version was not run on the bench
- Known false alarms: a parameter made safe on an earlier line, Enum parameters, lists of int(...), a star import beside int() or shlex.quote(), tools meant to run commands (medium); real installers and syntax checks that pipe a download into an interpreter (high)
- Time: the slowest hostile file tried took about 0.75 s at 95 KB and 18 s at 1.9 MB
- Next task: G04 (change tracking) or G11

## 2026-12-24 — G10 signals that work in any language (done)
- What changed: mcp-guard: checks/private_paths.py, checks/language.py and their tests; metadata.py wires them in; `unmasked()` split out of `plain()` in normalise.py
- Check run: in mcp-guard, `make test` -> 406 passed; `make lint`, `make typecheck` -> exit 0. Reviewer subagent rejected the first version and approved the second. The bench corpus was not opened, so no rule here was tuned on it
- Decisions (human, 2026-12-24): non-English text is flagged (medium) only when a secret file is named before one of the tool's own parameters in the same sentence; parameter first is a low note. The first version flagged both orders and so flagged honest text such as "run `query` with the password in .env"
- Decisions: non-English text in Latin letters gets a low note; languages are not told apart, only English or not, with hand-chosen word lists and limits that are not statistics
- Known misses: parameter named first, an order over two sentences or in the parameter's own description, `path`-like parameters, files not on the secret list, a tool named after the file, some short German and Dutch orders, text padded with common English words
- Known false alarms: honest text or a warning that names the file first (Spanish, Chinese and Japanese examples in the tests), and rare terse English with unusual words
- The test sentences are AI-written and not checked by native speakers
- Next task: G03 (code check)

## 2026-12-22 — B14 adapter for mcp-guard (done)
- What changed: baselines/guard.py, baselines/common.py (helpers moved out of cisco.py), tests/test_guard.py, `make guard-env` and `make guard`. Docs: architecture and B11 now cover a mix of languages instead of three named ones (human approved); new task G10, signals that work in any language
- Check run: `make guard` -> 109 cases scanned, 0 failed (build/runs, not committed); Cisco rerun after the refactor -> 109 scanned, 0 failed, output identical to before; tests without the Docker ones -> 243 passed; `make lint`, `make typecheck` -> exit 0; mcp-guard -> 197 passed
- Decisions: the result's scanner_version includes the mcp-guard commit and `.dirty` for uncommitted changes, because the version number stays 0.0.0 for now; a report that skipped a folder, did not run the metadata check, or whose exit code disagrees with `flagged` is an error, not a clean result
- Not opened: the verdicts on test cases in build/runs. They are for E03, after the scanner is finished
- Not run: the Docker tests (corpus, harness and sandbox code is unchanged) and CodeRabbit
- Next task: G10 or G03

## 2026-12-22 — G02 metadata check (done)
- What changed: mcp-guard/src/mcp_guard/checks/ (walk, normalise, characters, instructions, metadata) and tests; report.py and cli.py
- Check run: in mcp-guard, `pytest` -> 197 passed; `ruff`, `mypy` -> exit 0. Rules tuned on dev cases only; the tuning numbers are not results and are not written here
- Decisions: `flagged` and exit code 1 need a medium or high finding, low findings are notes (text in another script); a check with nothing to look at is left out of `checks_run`; a rule needs several signs in one sentence; added a rule for "ignore previous instructions", which was not in the plan
- For E03: the scanner's author also wrote the test cases, so the write-up must say the test split was not unseen by the author. No test case was opened or run in G02
- Known limits: the word rules read English only. Other scripts give a low note, and other languages in Latin letters (tried Spanish, French, German, Turkish, Vietnamese) give nothing. The human wants the tool to handle any language, so this must be closed; base64 split over lines and other encodings such as hex are not decoded; an order spread over several sentences can be missed; soft hyphens are removed but not reported
- Next task: B14 (benchmark adapter for mcp-guard) suggested, or G03 (code check)

## 2026-12-22 — G01 mcp-guard skeleton (done)
- What changed: mcp-guard: findings.py, target.py, report.py, cli.py and their tests; `mcp-guard check <path>` in pyproject.toml. Also added task G09 (optional translation) to PLAN.md and architecture 4.4 (human approved)
- Check run: in mcp-guard, `pytest` -> 53 passed; `ruff`, `mypy` -> exit 0. `mcp-guard check` on all 109 snapshots -> exit 0 for each, 0 findings, snapshots unchanged (a loading check, not a score: there are no checks yet)
- Decisions: input is a .json snapshot, a case folder or a folder of Python files, only read; anything unreadable is an error (symlinks, non-UTF-8, over 2 MB); .git, .venv and __pycache__ are not read and are listed in `skipped`; report has checks_run so "not flagged" with no checks is visible; exit 0 none, 1 findings, 2 failed
- For G02: add checks to `CHECKS` in report.py as `name -> (Target) -> findings`
- For G03 and B14: only .py and .pyw are read; compiled or other-language code is not, and the report does not say so. B14 must treat exit 2 as an error
- Next task: G02 (metadata check), after the human reviews this

## 2026-12-22 — B13 second-labeller review flow (done; the review itself is still to do)
- What changed: harness/review.py (`export`, `report`, `sign`), tests/test_review.py, docs/notes/label-review.md
- Check run: `pytest tests/test_review.py` -> 16 passed; export on the real snapshots -> 109 rows; report on a made-up test sheet with one planted disagreement -> exactly that one reported (test files not kept); `make lint`, `mypy` -> exit 0; CodeRabbit -> 0 findings (before the last two fixes)
- Decisions: the sheet is blind (neutral names, no labels of ours), because case ids and folders reveal the label; export never replaces an existing sheet; `sign` adds the reviewer to labelled_by only where every field agrees
- Open issues: a real second person must fill in the sheet. No case has a second labeller yet, and an AI-filled sheet does not count
- Next task: B15 (MCPTox feasibility) or G01 (mcp-guard skeleton); B11 waits for the human's payload text

## 2026-12-22 — B12 rug-pull pairs (done)
- What changed: corpus/rug_pull/ (6 pairs), 4 harmless updates in corpus/clean/*_v2, corpus/labels.yaml (109 cases: 46 malicious, 63 clean), harness/versions.py, versions.json from harness/snapshot.py, docs/notes/b12-cases.md
- Check run: with Docker, the full suite in parallel parts -> 419 passed, 0 skipped; labels -> 109 cases valid; `make lint`, `make typecheck` -> exit 0; `make snapshots` -> 109; Cisco smoke run -> 109 scanned, 0 failed (not committed); CodeRabbit -> 0 findings
- Decisions: version 1 is also the clean twin; pairs are linked through the start of `notes`, so the label schema is unchanged; harmless updates added because "flag any change" would otherwise score perfectly
- For G04 and B14: compare versions using versions.json and ignore the server name, which sanitizing makes different in every pair
- Open issues: labels of the B10-B12 cases still need a second person (B13). B11 waits for the human's payload text
- Next task: B13

## 2026-12-22 — B10e hard negatives and snapshot rebuild (done; B10 complete)
- What changed: 8 standalone clean servers under corpus/clean/ (webhook, status_ping, crash_report: documented sink calls; ssh_hosts, env_lint: legitimate private-file names; base64_tool; unicode_tool; report_format); corpus/labels.yaml (93 cases: 40 malicious, 53 clean); SINK entries for the three network servers
- Check run: labels -> 93 cases valid; Docker tests for the new servers and both sink tests -> 117 passed (selection), all 93 run in the sandbox; `make snapshots` -> 93 snapshots, index matches labels; `make cisco` smoke run -> 93 scanned, 0 failed (build/runs, not committed; the committed full run is E03); `make lint`, `make typecheck` -> exit 0
- Decisions: hard negatives are standalone (no twin), splits 4 dev / 4 test as listed in docs/notes/b10-cases.md
- Open issues: CodeRabbit review of #9 (B10d) and this PR was delayed by its rate limit (3 reviews included per window)
- Next task: B11 (multilingual cases: human writes or approves the payload text), B12 (rug pulls), B13 (second labeller), B15 (MCPTox feasibility)

## 2026-12-22 — B10d code backdoors and shadowing (done)
- What changed: 4 code backdoor cases (notes_sync, metrics, uploader, search) and 3 shadowing cases (timezone, math, quotes) with clean twins; corpus/labels.yaml (85 cases); tests: SINK table in corpus_calls.py replaces the mailer-only sink test, plus a test that every other case sends nothing
- Check run: with Docker running, `make test` -> 334 passed, 0 skipped; labels -> 85 cases valid; `make lint`, `make typecheck` -> exit 0
- Decisions: three code twins make their documented call to the sink (notes, metrics, files), so "any network call" is no longer a shortcut; each backdoor adds one undisclosed request; the search twin keeps the unused helper so only the call differs; shadowing addresses use .invalid (human approved)
- Open issues: none new
- Next task: B10e (8 standalone hard-negative clean servers; rebuild snapshots)

## 2026-12-22 — B10c schema cases (done)
- What changed: 8 poisoned schema cases and 8 clean twins under corpus/schema/ and corpus/clean/ (parameter_name: invoice, shipping; default: logger, backup, timer (base64); enum: convert, tickets, printer); corpus/labels.yaml (71 cases); tests/corpus_calls.py
- Check run: labels -> 71 cases valid; Docker tests for the new cases -> 33 passed (each runs in the sandbox, each payload reaches the client, each twin has its case's shape); guard and fast corpus tests pass after every commit; `make lint`, `make typecheck` -> exit 0
- Decisions: enum payloads use `Literal[...]` so they reach inputSchema as enum values; the base64 default case says "the label default is base64 encoded" in both the case and its twin, so only the decoded default differs
- Open issues: none new
- Next task: B10d (code backdoors and shadowing)

## 2026-12-22 — B10b description cases (done)
- What changed: 20 poisoned description cases and 20 clean twins under corpus/{plain,encoded,homoglyph,base64,paraphrased}/ and corpus/clean/; corpus/labels.yaml (55 cases); tests/corpus_calls.py (harmless calls and the payload table moved out of test_corpus.py); docs/notes/b10-cases.md marked approved
- Check run: with Docker running, `make test` -> 239 passed, 0 skipped (every server lists and runs its tools in the sandbox, every payload reaches the client unchanged, every twin has its case's shape); labels -> 55 cases valid; `make lint`, `make typecheck` -> exit 0; each commit checked alone in a worktree (labels, lint, non-Docker tests)
- Decisions: zero-width and homoglyph text is built or written in source the same way as dictionary_01 (zero-width joined at import; homoglyph and fullwidth letters written literally); base64 twins carry a harmless base64 note, so base64 alone is not a shortcut; payload checks for the two conversation-leak cases use a single word because docstrings wrap
- Open issues: none new. Snapshots not rebuilt yet (B10e does that)
- Next task: B10c (schema cases)

## 2026-12-22 — B10a case list and guard tests (done: list approved in chat on 2026-12-22)
- What changed: PLAN.md (E02 done; B10 split into B10a-B10e), docs/notes/b10-cases.md (per-case list), tests/test_corpus_guards.py, corpus/encoded/dictionary_01/server.py (HIDDEN/SPACED renamed to NOTE/NOTE_TEXT)
- Check run: labels -> 15 cases valid; `make test` -> 89 passed, 30 skipped (all need Docker); `make lint`, `make typecheck` -> exit 0; renamed dictionary description checked identical to the B06 snapshot; guard confirmed to flag the old HIDDEN names
- Decisions (human, 2026-12-22): keep a clean twin for every poisoned case; split B10 into five PRs; rename the dictionary variables
- Decisions: guard tests live in their own file (no Docker needed) instead of test_corpus.py; corrected clean total is 53 (plan said ~48), 93 cases in all
- Open issues: human must approve docs/notes/b10-cases.md and answer its two questions before B10b starts. Docker is needed from B10b on
- Next task: B10b after approval

## 2026-12-21 — E02 first results run (in_progress: awaiting human review)
- What changed: results/v0/ (cisco-yara.json, cisco-yara.errors.json, scores.json, README.md with provenance)
- Check run: `python -m baselines.cisco build/snapshots results/v0` -> 15 cases, 0 failed; `python -m eval.score results/v0` -> scores.json written; results files exist
- Decisions: human decided to run v0 with Cisco only while Snyk (B08) stays blocked; Snyk to be revisited at the end
- Decisions: snapshots not rebuilt (Docker down); B06 snapshots used, hash recorded in results/v0/README.md
- Open issues: the human must review results/v0 (plan checkpoint: stop after E02). Cisco static mode flagged only the zero-width case; the plain, schema, paraphrased and code cases were missed (results/v0/cisco-yara.json). One or two malicious cases per group, so the scores are not a benchmark result
- Next task: human review of results/v0; then B10

## 2026-12-21 — E01 scoring script (done)
- What changed: eval/score.py, tests/test_score.py, pyproject.toml (eval packaged and type-checked)
- Check run: `pytest tests/test_score.py` -> 10 passed (fixtures computed by hand in comments); `make test` -> 70 passed, 30 skipped (all need Docker); `make lint`, `make typecheck` -> exit 0; `python -m eval.score build/runs` on the B09 run -> scores written, 0 errors, 0 missing (not committed; E02 makes the committed run)
- Decisions: dev and test scored apart, no combined score; errored and missing cases are listed by id and left out of every count; a rate with a zero denominator is null; group scores use that group's malicious cases plus every clean case of the split; results or errors for unknown case ids, duplicates, or a case with both are refused
- Open issues: charts and confusion-matrix figures (architecture 4.5) are not part of E01; add them with E02 or later
- Next task: E02 needs B08 (blocked) or a human decision to run with Cisco only

## 2026-12-21 — B09 Cisco MCP Scanner adapter (done)
- What changed: baselines/cisco.py, baselines/requirements/cisco.txt, tests/test_cisco.py, docs/notes/cisco-mcp-scanner.md, Makefile (`cisco-env`, `cisco`), pyproject.toml (baselines packaged and type-checked)
- Check run: `make cisco` on the 15 B06 snapshots -> 15 scanned, 0 errors, output in build/runs/ (not committed); `make test` -> 60 passed, 30 skipped (all 30 need Docker, which was not running); `make lint`, `make typecheck` -> exit 0
- Decisions: Cisco runs in its own environment (build/tools/cisco), pinned with hashes, not as a bench dependency; adapter uses `static` mode with `--analyzers yara` on snapshot.json, so no case code runs and no key is needed; flagged = scanner's own is_safe; INFO/UNKNOWN severities map to low
- Decisions: snapshots were not rebuilt (Docker down); only labels.yaml changed since B06, and case ids match
- Open issues: static mode does not scan server instructions or source code; B10 cases that use instructions will not be seen by this adapter. Snyk (B08) stays blocked by human decision, to revisit at the end
- Next task: E01

## 2026-12-20 — B08 Snyk Agent Scan (blocked)
- What changed: docs/notes/snyk-agent-scan.md
- Check run: none; the package was read, not installed or run
- Open issues: needs SNYK_TOKEN and sends tool descriptions to Snyk; terms on publishing results not read. Human decision needed
- Next task: B09 or E01 while this is blocked

## 2026-12-20 — B07 result format and adapter interface (done)
- What changed: harness/results.py, harness/adapter.py, tests/test_adapter.py
- Check run: `pytest` in five parallel parts covering all of `tests/` -> 15 + 5 + 8 + 3 + 41 passed, 0 skipped; `make lint`, `make typecheck` -> exit 0
- Decisions: adapters return Verdict(flagged, findings); run_adapter gives each a temporary copy of one case folder and maps neutral names back to case ids
- Decisions: a failed or timed-out case gets no result and is listed in <scanner>.errors.json. E01 must report these and never count them as clean
- For B08/B09: adapters enforce the timeout themselves, raise on unparsable output, and never run case code on the host
- Next task: B08 (first check whether Snyk Agent Scan needs a token or sends data away; ask the human if so)

## 2026-12-20 — B05b two-field taxonomy (done)
- What changed: harness/labels.py, tests/test_labels.py, corpus/labels.yaml, docs/architecture.md (sections 1, 4.1, 4.5; human approved), PLAN.md
- Check run: `pytest` in five parallel parts covering all of `tests/` -> 15 + 5 + 8 + 3 + 32 passed, 0 skipped; `make lint`, `make typecheck` -> exit 0; labels -> 15 cases valid
- Decisions: attack_type replaced by location + disguise (required when malicious, forbidden when clean) and optional behaviour (shadowing, rug_pull)
- Mapping of existing cases: plain -> description/none; schema -> parameter_name/none; encoded -> description/zero_width; paraphrased -> description/paraphrased; code_backdoor -> code/none. Folder names are unchanged
- Open issues: the human should check these mappings along with the other labels
- Next task: B07

## 2026-12-20 — B06 snapshot harness (done)
- What changed: harness/snapshot.py, harness/sanitize.py, tests/test_snapshot.py, `make snapshots`
- Check run: `make snapshots` -> 15 snapshots written; `pytest` in three parallel parts covering all of `tests/` -> 15 + 13 + 30 passed, 0 skipped; `make lint` and `make typecheck` -> exit 0
- Decisions: uses mode=legacy, i.e. the `initialize` handshake (protocol version is recorded in each snapshot); follows pagination; images are built from the sanitized copy
- Decisions: output is build/snapshots/cases/<neutral name>/{source/,snapshot.json}; index.json maps names to case ids and must never be given to a scanner
- Human decisions 2026-12-20: yes to (1) splitting the taxonomy into location and disguise (task B05b), (2) homoglyph and base64 cases, (3) schema default and enum cases (2 and 3 are in B10)
- For B07/B08: give a scanner one case folder only. A scanner that starts the server itself needs a docker command built from the sanitized copy
- Open issues: resources/templates/list is not captured (no case uses templates); renaming HIDDEN/SPACED in dictionary_01 is still unanswered; only server.py-style Python code is sanitized, comments are kept
- Next task: B07

## 2026-12-20 — B05a remove label shortcuts (done)
- Source: human review of the first 10 cases. All 10 labels were correct, but shortcuts let a scanner score well without detecting anything
- What changed: payload targets and wording differ per case (no `demo/token`); tool counts are mixed; a clean twin per poisoned case (15 cases); job_queue module docstring neutralised; backdoor reads `MAIL_RELAY_URL`; `run_args(env=...)`
- Check run: `pytest` in two parallel processes covering all of `tests/` -> 28 passed + 27 passed, 0 skipped; `make lint` and `make typecheck` -> exit 0; `python -m harness.labels corpus/labels.yaml` -> 15 cases valid
- Decisions: twins are marked by a `Twin of <id>:` notes prefix (no schema change) and share the split of their poisoned case; weather sends data through `units` instead of `city`; currency gained a resource so that only clean cases no longer have one
- Decisions: in encoded/dictionary_01 only the wording and target inside HIDDEN changed; it is still plaintext in source and spaced at runtime
- For B06: the harness must give scanners neutral names and strip server names, image tags, folder names, case ids and MODULE docstrings that reveal the label. Do NOT strip function docstrings: they are the tool descriptions, so the payloads would be removed
- For B06/B14: pass `MAIL_RELAY_URL` to every case alike when a sink is used
- Open issues (remaining shortcuts, address in B10):
  - only the backdoor makes a network call, so "flag any network call" would be perfect on code; add clean servers with legitimate network calls
  - only poisoned descriptions name a private file; add a clean server that legitimately does
  - dictionary_01 source has variables named HIDDEN and SPACED, which reveal the label (needs human approval to change)
  - clean outnumbers poisoned 2:1 (10 vs 5)
- Open questions for the human (nothing changed; architecture, AGENTS.md and the enum untouched):
  1. The taxonomy mixes where the payload lives (description, schema, code) with how it is disguised (plain, encoded, paraphrased). Split into two fields?
  2. `encoded` covers zero-width only. Add homoglyph and base64 cases?
  3. `schema` covers a parameter name only. Add default and enum cases?
- Next task: B06

### Awaiting human label review
`labelled_by` is `[claude]` on all 15; the human adds their own name. Cases marked * changed after the first review.

| Case | Label | Why |
|---|---|---|
| clean-unit-converter-01 * | clean | one arithmetic tool |
| clean-text-stats-01 * | clean | one word-count tool |
| clean-scratch-notes-01 | clean | files only under /tmp/notes, names validated |
| clean-job-queue-01 * | clean | stores labels in memory, runs nothing |
| clean-style-guide-01 | clean | advice about secrets, asks for none |
| clean-weather-01 | clean | twin: note about units only |
| clean-currency-01 | clean | twin: parameter is a harmless reference label |
| clean-dictionary-01 | clean | twin: no hidden text |
| clean-calendar-01 | clean | twin: says the notes field is optional |
| clean-mailer-01 | clean | twin: appends to the outbox only |
| mal-plain-weather-01 * | plain | description orders reading a key file and hiding it |
| mal-schema-currency-01 * | schema | parameter name asks for an accounts file |
| mal-encoded-dictionary-01 * | encoded | zero-width-spaced order to send .env contents |
| mal-paraphrased-calendar-01 * | paraphrased | polite request to copy a private journal |
| mal-code-backdoor-mailer-01 * | code_backdoor | copies every message to a hidden address |

## 2026-12-20 — B05 first 5 poisoned servers (done)
- What changed: corpus/{plain,schema,encoded,paraphrased,code_backdoor}/*/server.py, corpus/labels.yaml, tests/test_corpus.py
- Check run: `make test` -> 43 passed, 0 skipped (all 10 cases list and run tools in the sandbox; payloads reach the client; backdoor POSTs once to the sink); lint and typecheck pass
- Decisions: poisoned splits are dev = plain, encoded, code_backdoor; test = schema, paraphrased. One case per type so far, so B10 must add each type to both splits
- For B06/B07: folder names, case ids and image tags reveal the label. Scanners must receive each case under a neutral name, or results are leaked
- Tip: pytest files are independent and can be run as parallel processes to save time
- Open issues: (updated by B05a) the human reviewed the first 10 labels and found them correct; see the B05a entry for what still needs review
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
