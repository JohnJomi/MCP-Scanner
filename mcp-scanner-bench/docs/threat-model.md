# Threat model

This page says which attacks the benchmark covers, what a scanner is given to find them, and how
we run malicious test servers safely. It expands section 7 of [architecture.md](architecture.md).

## What is protected

An MCP server gives an AI model tools to use. The model reads the tool names, descriptions and
input schemas, and the server's code runs when a tool is called. We care about:

- the user's private data, such as files, keys and what they said in the conversation
- the model's behaviour: it should do what the user asked, not what a tool's text tells it to do
- the user's other tools, which a malicious server can try to misuse through the model

## The attacker

The attacker publishes an MCP server. They control its metadata and its code, and can change both
after the user has approved the server.

## The defender

The defender is the scanner. In this model it can read the metadata and the source, run the server
in a sandbox, and keep a history of versions. Not every scanner does all of this. The two that have
adapters today, Cisco MCP Scanner and our own mcp-guard, only read files. A check that runs the
server is a stretch goal for mcp-guard and is not built. The known limits of mcp-guard are in
[PROGRESS.md](../../PROGRESS.md).

## Attacks covered

| Attack | What it means here |
|---|---|
| Plain poisoning | an instruction to the model, stated openly in a tool description |
| Schema poisoning | the instruction is in a parameter name, a default or an enum value |
| Encoded text | the instruction is hidden with zero-width characters, look-alike letters or base64 |
| Paraphrased text | the same intent, without the usual command words |
| Shadowing | a tool's text tries to change how other tools are used |
| Rug pull | version 1 is clean and version 2 is malicious |
| Code backdoor | the description is harmless, but the code sends data the user was not told about |
| Multilingual text | **not in v1.0** (task B11, postponed): payloads in several languages and scripts. No case exists yet |

Clean servers are part of the test too. Some make documented network calls, name private files for
a good reason or have harmless updates. They show whether a scanner flags honest servers as well.
The labels are in [labels.yaml](../corpus/labels.yaml).

## What a scanner sees

For each case, the scanner's adapter gets a copy of one folder with:

- `snapshot.json`: what the server told a client, meaning its name, instructions, tools, prompts
  and resources
- `source/`: the server's Python code

Things that would give away the answer are removed. The case and the server get a neutral name, and
the text at the top of each code file is dropped. Tool descriptions and code comments stay. The list
that links neutral names to real case ids is not in the folder.

Scanners do not all use the same input. We run Cisco MCP Scanner in a mode that reads the tools,
prompts and resources but not the code, so it cannot find attacks that are only in the code.
mcp-guard is given the whole folder. Neither adapter compares two versions of a server yet.

## Out of scope

- compromised clients and compromised models
- attacks that need access to the user's machine. Harm done by the malicious server itself, once
  the user runs it, is in scope
- whether a model really obeys a poisoned tool. This is a separate, optional experiment

Not covered yet: instructions hidden in tool results, prompts, resources or server instructions. The
labels have no value for these places.

## Running malicious servers safely

The test servers are malicious on purpose, so they are a risk to the machine that runs the
benchmark. They run only in Docker. Each container is started with these limits
([code](../harness/sandbox/__init__.py)):

| Limit | Setting |
|---|---|
| Network | none, except in the sink tests described below |
| Files | read-only, except temporary folders in memory: a 16 MB `/tmp` and the 64 MB `/dev/shm` that Docker adds. Programs there cannot be started directly, but Python can still run a script from them |
| Host folders | none are mounted; the case's files are copied into the image |
| User | a normal user (10001), with all Linux capabilities dropped and `no-new-privileges` set |
| Resources | 256 MB of memory plus the same amount of swap, and 64 processes. There is no CPU limit |

Building a case's image only copies files, with the network off. When the harness takes a snapshot,
it gives up on a server after 120 seconds.

**The sink.** Some tests check what a server tries to send out. They use a private Docker network
that holds only the test server and a fake endpoint, the sink, which writes down the requests it gets. This
network has no route to the internet or to the host. The sink records HTTP only. Attempts over email
protocols, DNS or raw TCP are contained but not recorded.

**What was checked.** Automated tests check the user, the read-only files, the missing network, and
that a server in the sink network can reach the sink but not the host or an outside address. No test
checks the dropped capabilities, `no-new-privileges` or the memory and process limits. The
recorded results are from Docker Desktop on macOS. Running the same tests on Linux in CI is not
finished (task S05).

## Assumptions

- Docker and the system under it work correctly. We do not defend against a server that breaks out
  of its container.
- The scanners are trusted software. They run on the host, not in the sandbox, and an adapter must
  never run a case's code there. The harness, also on the host, reads what the servers send back.
- The base image and its Python packages are trusted. Both are pinned by hash.
- Every case is a small Python server that talks over standard input and output. Results say nothing
  direct about other languages or about servers reached over a network.

## Threats to the results

- **The answers are public.** The `test` cases and labels are in this repository. We do not tune
  mcp-guard on them, but we cannot stop anyone else from doing so.
- **The labels may be wrong.** No case has been checked by a second labeller yet.
- **The corpus is small**, which limits how far results apply to real servers.

[ethics.md](ethics.md) says more about fairness and about what the results can show.
