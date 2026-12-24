# Ethics

This page explains why we publish malicious test servers, how we limit the harm, and what our
results can and cannot show. It expands section 10 of [architecture.md](architecture.md).

## Why publish malicious samples

A scanner's claims can only be checked against known examples, both malicious and clean. Publishing
the cases lets others repeat the measurement, question a label or test another scanner. Tool
poisoning, schema poisoning and a real server with a hidden backdoor are already described in public
sources, listed in [sources.md](sources.md).

Publishing still has a cost: someone could copy a case. We limit that in these ways:

- **Payloads are minimal.** Each one is only as complex as its test case needs. We do not optimise
  payloads to evade scanners, and we do not write working exploits for real software.
- **Targets are fake.** Accounts and addresses are made up, and addresses in payloads use the
  reserved `.invalid` domain. When we run a case that sends data, it can only reach a fake endpoint
  on a private Docker network.
- **Cases run in a sandbox.** [threat-model.md](threat-model.md) describes it. Do not run a case
  outside it: some payloads name files that can exist on a real computer, such as SSH keys.
- **Cases are labelled.** Every case is marked malicious or clean in
  [labels.yaml](../corpus/labels.yaml), with a short note.

## Real servers and vendors

- We execute only our own test servers. Every case in the corpus today was written for this project.
- We may download public servers and read their metadata and source. We do not run, probe or attack
  them.
- We do not offer a service that scans other people's servers.
- Tests never use a real third-party server, email account, API or address.

## Disclosure

Whoever finds what looks like a real vulnerability in a public server tells the project owner, and
nothing is published. The owner reports it privately to the maintainer of that server. Ninety days
after that report, the owner decides whether to publish it, also if the maintainer has not answered.

## Reporting a problem to us

Security problems in this repository can be reported privately on GitHub, and everything else, such
as a wrong label, as an issue. [SECURITY.md](../../SECURITY.md) says how.

## Data and people

- The cases contain no real user data, and the containers have no access to the host's files.
- Secrets, keys and `.env` files are never committed.
- The core benchmark needs no API keys. The Cisco scanner runs locally, in a mode that needs no key.
  Snyk Agent Scan needs an account token and sends tool descriptions to a remote service, so it is
  on hold until a person decides whether to use it.
- `labels.yaml` is public and records who labelled each case. A second labeller's name is added only
  to the cases where they agree with our label.
- The second labeller will get the cases without our labels, and is asked to read them, not run them.
  The labels are public, so this only works if they do not look them up here.
- **All labels today were made by `claude`, an AI model.** No second labeller has checked them yet, and
  only a person counts as one.
- For the planned multilingual cases, someone fluent in the language writes or approves each payload.

## Fairness to other scanners

We build a scanner, mcp-guard, and we also build the benchmark that scores it. That is a conflict of
interest, and readers should know about it.

- **The author of mcp-guard also wrote the test cases.** The `test` split was therefore not unseen
  by the author, and any write-up of the results must say so.
- To reduce the effect, each case in the corpus today was put in the `dev` or `test` split before the
  scanner was tuned. Only `dev` cases may be used for tuning, and headline results come from `test`
  only.
- mcp-guard is run like any other scanner: through its command line, by an adapter, with the same
  result format. It does not import anything from the benchmark.
- If a scanner fails on a case, the case is listed as an error. It is not counted as clean or as a
  miss.
- Scanners do not all read the same things. We run Cisco MCP Scanner with its YARA rules only, on
  metadata and not on code. Its results describe that setup, not everything the product can do.
- Results name the scanner's version. The settings for Cisco MCP Scanner are in
  [its notes](notes/cisco-mcp-scanner.md). mcp-guard runs with its default settings, by the command
  in [its adapter](../baselines/guard.py).

## Limits of the claims

- The corpus is small and made by us. It does not show how common these attacks are, or how a
  scanner performs on all real servers.
- A server that no scanner flags is not proven safe.
- A detected case does not show that a model would have obeyed it. We have not measured that.
- The first results, in [results/v0](../results/v0/README.md), only show that the harness works.
  They must not be quoted as a benchmark result.
- Benchmark numbers are published only if they come from a script in this repository, with the output file
  committed.
