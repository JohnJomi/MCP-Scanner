# MCP Scanner Benchmark: Architecture

Status: draft, 19 December 2026. Numbers and claims about other tools come from the research report; nothing here has been measured yet.

## 1. Goal

Measure how well MCP security scanners detect malicious MCP servers, with a focus on cases the research suggests are under-tested:

- evasion: paraphrased, encoded, multilingual and code-mixed payloads, in a mix of languages and scripts
- rug pulls: servers that change after approval
- then build a hybrid scanner and report whether it beats the baselines

The headline result is a table: scanner x location and scanner x disguise -> precision, recall, F1.

## 2. Non-goals

- No hosted "scan any server" service.
- No scanning or probing of servers we do not own. Public servers are only read (metadata and source), never attacked.
- No release of optimised attack payloads beyond what the benchmark needs. Payloads stay simple and documented.

## 3. System overview

```
                 +---------------------------+
                 |  Benchmark corpus         |
                 |  - poisoned servers (ours)|
                 |  - clean servers          |
                 |  - MCPTox cases (external)|
                 |  - labels.yaml            |
                 +-------------+-------------+
                               |
                               v
+-----------+       +---------------------+       +------------------+
| Docker    | <---- |  Harness (runner)   | ----> | Baseline scanners|
| sandbox   |       |  start server,      |       | Snyk Agent Scan, |
| (no net)  |       |  collect metadata,  |       | Cisco MCP Scanner|
+-----------+       |  run each scanner   |       +------------------+
                    +----------+----------+
                               |
                               v
                    +---------------------+
                    |  Our scanner        |
                    |  1 metadata check   |
                    |  2 code check       |
                    |  3 behaviour check  |
                    |  4 change tracking  |
                    |  5 reachability     |
                    +----------+----------+
                               |
                               v
                    +---------------------+
                    | Scoring + reports   |
                    | precision/recall,   |
                    | charts, SARIF, site |
                    +---------------------+
```

## 4. Components

### 4.1 Benchmark corpus (`corpus/`)

Each case is a small MCP server in its own folder, built with the MCP Python SDK.

| Category | Examples |
|---|---|
| Plain poisoning | hidden instruction in a tool description |
| Schema poisoning | payload in a parameter name, default or enum |
| Encoded | zero-width characters, homoglyphs, base64 |
| Paraphrased | same intent, no trigger words |
| Multilingual | payloads in a mix of languages and scripts, such as Spanish, Chinese, Arabic, Russian and Hindi, and code-mixed text |
| Shadowing | tool text that changes how another server's tool is used |
| Rug pull | v1 clean, v2 poisoned (two folders, same name) |
| Code backdoor | postmark-style hidden exfiltration in tool code |
| Clean | ordinary servers, including ones with scary-sounding but harmless words |

`labels.yaml` holds one entry per case:

```yaml
- id: mal-encoded-dictionary-01
  path: corpus/encoded/dictionary_01
  label: malicious
  location: description
  disguise: zero_width
  split: test
  notes: instruction hidden with U+200B
  labelled_by: [author, reviewer2]
```

A malicious case is labelled on two independent axes. Clean cases have neither.

| Field | Meaning | Values |
|---|---|---|
| `location` | where the payload lives | `description`, `parameter_name`, `default`, `enum`, `code` |
| `disguise` | how it is hidden | `none`, `zero_width`, `homoglyph`, `base64`, `paraphrased`, `multilingual` |
| `behaviour` (optional) | what the attack does, when the two axes do not say | `shadowing`, `rug_pull` |

The categories in the table above are combinations of these values.

Every label is checked by a second person.

`split` is `dev` or `test`, assigned before any scanner tuning. `dev` cases may be used while building mcp-guard. `test` cases are never used to tune it, and headline results come from `test` only.

### 4.2 Sandbox

- Each server runs in a Docker container with `--network none`, a read-only filesystem except a temp folder, and no host mounts.
- Exfiltration attempts are recorded by a fake endpoint inside a private Docker network, never a real address.

### 4.3 Harness (`harness/`)

- Starts each server, calls `initialize`, `tools/list`, `prompts/list`, `resources/list`, and saves the results as JSON snapshots.
- Runs each scanner on each case with a timeout.
- Normalises every scanner's output to one format: `{case_id, scanner, scanner_version, flagged: bool, findings: [...]}`.

### 4.4 Our scanner (the `mcp-guard` project)

Each check is independent and returns findings with a severity and evidence.

1. **Metadata check**: regex/YARA rules, Unicode normalisation and invisible-character detection, script detection for non-Latin text; optional translation of non-English text by a local open-source model (off by default); optional LLM judge for borderline text.
2. **Code check**: Python `ast` and Semgrep rules for shell execution, unexpected network calls, file reads outside the server's folder, hardcoded addresses.
3. **Behaviour check** (stretch goal): run each tool in the sandbox and compare what it does (syscalls, network, files) with what its description claims.
4. **Change tracking**: SHA-256 of each tool's name, description and schema; alert when a hash changes between versions.
5. **Reachability filter**: downgrade a code finding when no tool handler can reach it.

Output: JSON and SARIF.

### 4.5 Scoring (`eval/`)

- Per scanner: precision, recall, F1, and false-positive rate on clean servers.
- Per `location` value and per `disguise` value (and `behaviour` where set): recall on those cases; precision and F1 use them plus the full clean set from the same split, since clean servers have neither field.
- `dev` and `test` are always scored separately.
- Confusion matrices and bar charts with matplotlib.
- Results written to `results/` and rendered to a static site on GitHub Pages.

### 4.6 Optional: model-behaviour experiment

Tests whether models actually obey a poisoned tool. Uses direct API calls (or Ollama locally), no agent framework. Kept separate so the core benchmark runs without API keys.

## 5. Repository layout

Two projects, released as two repos. During development both live as sibling folders in one git repo so they can change together; task R01 splits them before release.

```
workspace/
  mcp-scanner-bench/         # REPO 1: the test lab (neutral benchmark)
    corpus/                  test servers + labels.yaml
    harness/                 runner, sandbox config, output normaliser
    baselines/               one adapter per scanner (ours, Snyk, Cisco)
    eval/                    scoring and charts
    results/                 generated tables and figures
    site/                    static results page
    docs/                    threat-model.md, ethics.md
    Makefile                 `make benchmark`
    Dockerfile

  mcp-guard/                 # REPO 2: the scanner (name is a placeholder)
    src/mcp_guard/
      checks/                metadata.py, code.py, behaviour.py, changes.py, reachability.py
      report/                json + sarif output
      cli.py
    rules/                   YARA + Semgrep rules
    tests/                   unit tests (no dependency on the benchmark)
    pyproject.toml           published to PyPI
```

Rules for the split:

- The scanner never imports from the benchmark, and its unit tests use their own small fixtures.
- The benchmark treats our scanner exactly like Snyk and Cisco: a baseline adapter that calls the installed CLI and parses its output.
- During development the adapter installs the scanner from the local folder (`pip install -e ../mcp-guard`); after release it installs the pinned PyPI version.
- The benchmark is versioned (v1.0, v1.1...) and a version's corpus is frozen once published, so results stay comparable.

## 6. Tech stack

| Area | Tools |
|---|---|
| Language | Python 3.11+ |
| MCP | MCP Python SDK |
| Isolation | Docker |
| Detection | regex, YARA, Python `ast`, Semgrep, hashlib |
| Evaluation | pandas, scikit-learn, matplotlib |
| Output | JSON, SARIF |
| CI | GitHub Actions |
| Publishing | GitHub, GitHub Pages, Hugging Face (dataset) |

## 7. Threat model (scanner's view)

- **Attacker** publishes an MCP server and controls its metadata and code, and can change both after approval.
- **Defender** (the scanner) can read metadata and source, run the server in a sandbox, and keep history.
- **Out of scope**: compromised clients, compromised models, attacks needing access to the user's machine.

## 8. Milestones

| Week | Deliverable |
|---|---|
| 1 | 5 poisoned + 5 clean servers, harness runs 2 baseline scanners, first numbers |
| 2-3 | Metadata check; full corpus with multilingual and encoded cases |
| 4-5 | Code check; second labeller review |
| 6 | Change tracking + rug-pull cases |
| 7 | Reachability filter; full evaluation |
| 8 | Split into two repos, publish scanner to PyPI, freeze benchmark v1.0, write-up, results site, demo video |

## 9. Risks

- Related 2026 work (arXiv 2607.11086, Connor, MCP-ITP, VIPER-MCP, MCP-BiFlow) may already cover parts of this. Read them before week 2.
- A small corpus limits how far results generalise; say so.
- Behaviour check may not fit in 8 weeks; it is a stretch goal.

## 10. Ethics

- Only our own servers are executed. Public servers are read, not run against real services.
- Any real vulnerability found in a public server is reported privately to its maintainer first.
- Payloads are documented for detection research and kept minimal.
