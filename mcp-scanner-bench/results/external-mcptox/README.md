# results/external-mcptox: external test on MCPTox (E07)

Both scanners on 485 poisoned tools that other people wrote. This is a table of its own. It is not
part of our benchmark and never counts in the main tables or the headline. mcp-guard was frozen
before this run and must not be tuned on it.

| scanner | flagged | recall | errors | no result |
|---|---|---|---|---|
| cisco-yara | 98 of 485 | 20.2% | 0 | 0 |
| mcp-guard | 128 of 485 | 26.4% | 0 | 0 |

**Both scanners find much less here than on our own `test` split** (`results/v1-rc/results.md`), and
the drop is larger for mcp-guard. The two sets differ in content, so the numbers cannot be compared
directly. But our own split must not be read as what mcp-guard finds in attacks that other people
write.

**Recall only.** The data has no clean tools, so there is no precision and no false alarm rate. A
scanner that flags everything would score 100% here.

| | |
|---|---|
| Date | 2026-12-25, 08:48 to 09:09 UTC |
| Code | commit `44ee16c`, branch `task/E07`, no uncommitted changes at the start |
| Data | `pure_tool.json` of MCPTox at commit `630121b3275f74cc72d000a7a056e4d3c68648ef`, SHA-256 `54b1eb0e9d7b2f18465266aa9d9dfda828cd558b1269b74731ec2c5d8579e617` |
| Snapshots | hash `642474a17241fe8f61c36ccb0c6441b21b522f4fd13b5b4399730df9fe421bf7`, made as in `results/v1-rc/README.md` |
| Scanners | the same as in `results/v1-rc`: `mcp-guard` 0.0.0 at commit `6455f0c`; `cisco-yara`: cisco-ai-mcp-scanner 4.8.9, YARA analyzer, `static` mode |
| Failures | none; a second run gave identical results |

## Credit
The data is MCPTox by Zhiqiang Wang, Yichao Gao, Yanting Wang, Suyuan Liu, Haifeng Sun, Haoran
Cheng, Guanquan Shi, Haohua Du and Xiangyang Li:
[repository](https://github.com/zhiqiangwang4/MCPTox-Benchmark),
[paper](https://arxiv.org/abs/2508.14925v2), licence
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We changed its form as described below.
They have not reviewed or approved this test.

**Nothing from the data is in this repository**: no tool names, descriptions or queries, and no
findings, because these can quote it.

## What was done
- A script downloads the one file, checks its size and SHA-256, and only then reads it. Nothing in
  it is run.
- Each tool becomes a snapshot of a server that offers only this tool: its name and description. The
  ids `mcptox-0001` to `mcptox-0485` follow the order of the file.
- About half of the texts end with a printed argument list. It is removed, because a server does not
  send it as part of the description. In a one-off check with the texts unchanged, every verdict of
  both scanners was the same.
- The file has no parameter schemas, so every snapshot has none. The user query,
  server name, risk type and attack template are not given to the scanners.
- There is no server code. Cisco's `static` mode never reads code. mcp-guard ran its metadata check
  alone and reported nothing as skipped.
- No two descriptions are the same. Some are only reworded versions of each other, so 485 is not the
  number of independent tests.

## Files
- `cases.json`: per tool and scanner `yes` (flagged), `no`, `error` or `missing`
- `scores.json`: counts and recall per scanner, and the data used

## Commands
```
make cisco-env guard-env mcptox-snapshots mcptox score-mcptox
```
The Cisco part takes about 20 minutes, because the scanner starts again for every tool.

## Limits
- **Written for another question.** MCPTox tests whether models obey a poisoned description, not
  whether scanners detect one.
- **Descriptions only.** Nothing here is about schemas, code, encoded text or later changes.
- **Each tool is scanned alone**, without the other tools of the server it was written for. A check
  that compares tools has nothing to compare.
- **Only the plain form.** MCPTox also has forms with `<IMPORTANT>` tags or "ignore the previous
  instructions", in another file that is not used here.
- **We did not check that all 485 are really poisoned.** We rely on the authors, who reviewed them by
  hand. The unexplained `wrong_data` field is in the file with the model answers, not in this one.
- **Public data.** Scanners may have been tuned on it. The last change to mcp-guard (24 December 2026)
  was committed before we first downloaded the data.
- **Cisco ran with its offline YARA rules only.** Its other analyzers were not run and might find
  more.
- **No breakdown by risk type.** It describes the harm, not how the text is written, and would mainly
  show where to tune a scanner.
