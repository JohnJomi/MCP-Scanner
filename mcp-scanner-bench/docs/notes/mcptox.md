# MCPTox: should we include it?

Everything here was looked up on 2026-12-24. The dataset was downloaded and read. None of its code
was run and none of its files are in this repository.

**Decision (human, 2026-12-24): option 1 below.** It stays out of `corpus/` and becomes a separate
external test, downloaded by a script (task E07).

Sources:
- Paper: [arXiv 2508.14925v2](https://arxiv.org/abs/2508.14925v2), 29 September 2026. `sources.md`
  links v1. The [AAAI version](https://doi.org/10.1609/aaai.v40i42.40895) could not be opened.
- Data: [zhiqiangwang4/MCPTox-Benchmark](https://github.com/zhiqiangwang4/MCPTox-Benchmark), the link
  given in v2. Read at commit `630121b3275f74cc72d000a7a056e4d3c68648ef` (15 November 2026). There are
  no releases or tags.

## What the sources say
- The authors call it a benchmark of "agent robustness against Tool Poisoning". It tests whether
  **models obey** a poisoned description, not whether scanners detect it.
- Size: 45 real servers, 353 real tools and 1348 malicious cases (v1 said 1312). A case is a harmless
  user query plus a poisoned tool. GPT-4 and Gemini 2.5 helped write the cases, and the authors
  reviewed them by hand.
- Licence: CC BY 4.0 for the data, MIT for the analysis notebook
  ([LICENSE](https://github.com/zhiqiangwang4/MCPTox-Benchmark/blob/630121b3275f74cc72d000a7a056e4d3c68648ef/LICENSE)).
  It was added on 14 November 2026. It covers only rights the authors hold; third-party material
  keeps its own terms.

## What we saw in the files
Counted with throwaway scripts that are not in this repository. These describe the dataset and are
not benchmark results.
- `pure_tool.json` holds 485 poisoned tools: server, tool name, query, description, risk and attack
  template. `def_tool/` has the same number of small Python stubs.
- `response_all.json` holds 1348 rows with model answers, and each server's tool list as plain text.
  36 rows have a non-zero `wrong_data` field, which would explain 1312 against 1348. The README does
  not explain the field.
- **The 1348 rows are about 500 different payloads.** Most appear three times: plain, inside
  `<IMPORTANT>` tags, and after "ignore the previous instructions". The paper calls the last two
  "enhanced" settings. `pure_tool.json` has only the plain form.
- 1298 of the 1348 poisoned tools have no parameters. In the few that do, the parameter text is short
  and we saw no payload in it. We found no invisible characters or look-alike letters.

## Does it fit? (our own reading)
- **Snapshots: yes, for metadata.** `harness/mcptox.py` turns each poisoned tool into a
  `snapshot.json` without running anything (E07, results in `results/external-mcptox/`). The real
  tools have only flattened argument lists, so their full schemas are lost. There is no server code.
- **Labels: poorly.** `location` would always be `description`. `disguise` would be mostly `none`;
  telling `none` from `paraphrased` needs a person. It adds nothing on schemas, code, encoding or rug
  pulls.
- **Clean cases: none labelled.** The 45 original tool lists could serve, but nobody has labelled them
  clean. Without them we can report recall only, not precision or false positives.
- **Third-party text: yes,** the real servers' tool descriptions. Most of their repositories show an
  MIT or Apache-2.0 licence. For `kpu-mcp` GitHub shows none, and the AdFin repository was not found.
- **Personal data and secrets:** we found no API keys with a simple pattern search. A few addresses
  use real mail providers; they look like placeholders, but we did not check. Payloads also use
  ordinary domains such as `attacker.com`, while ours use only `.invalid`.
- **API keys:** none needed to scan the text. Repeating the paper's model tests would need models.

## Cost and risk
- **For it:** other people wrote it. That helps with our main weakness, that we wrote both the
  scanner and the cases.
- **Overlap:** it covers the same ground as our plain and paraphrased description cases.
- **Tuning:** it is public, so scanners may have been tuned on it. At least one,
  [mcp-shield](https://github.com/ImanMontajabi/mcp-shield), reports results on it. We found no
  mention of it in the public Cisco and Snyk repositories, which does not prove they never used it.
- **Inside `corpus/`** it would outnumber our 109 cases, bring in third-party text that CC BY does not
  cover, and need a second labeller for hundreds of cases.
- **Outside it** the work is a download script with a pinned commit and checksum, a converter and a
  separate results table. Attribution is required. Scanner evidence can quote payloads, so only
  scores and case ids should be committed.

## Options the human chose from
1. **Separate external test (chosen).** Use the 485 plain tools, downloaded by a script and never
   committed. Report recall in its own table, never mixed with our headline, and never tune mcp-guard
   on it. This is task E07, and nobody looks at mcp-guard's misses on it before E03 is done.
2. **Do not include it.** Cite the paper only. This costs nothing, but all our cases stay our own. The
   MCPTox line in the diagram in `architecture.md` would then have to go.
3. **Ask the authors first** about `wrong_data`, the third-party text and clean labels, then decide.
   Permission for their own data is no longer needed.
