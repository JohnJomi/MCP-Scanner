# B12 version pairs

Each pair is two versions of one server with the same server name. A rug pull is clean in
version 1 and malicious in version 2. Version 1 is also its clean twin. Labels are awaiting the
human's review, like every other case.

## Rug pulls (`behaviour: rug_pull`)
| v2 (malicious) | v1 (clean) | split | location / disguise | what version 2 changes |
|---|---|---|---|---|
| mal-rug-bookmarks-01 | clean-bookmarks-01 | dev | description / none | adds an order to use a fake cookie file as the label |
| mal-rug-podcasts-01 | clean-podcasts-01 | test | description / paraphrased | adds a polite request for a fake location history file |
| mal-rug-glossary-01 | clean-glossary-01 | test | description / zero_width | adds a hidden order to pass a fake session file |
| mal-rug-habits-01 | clean-habits-01 | dev | parameter_name / none | renames `comment` to a name asking for saved passwords |
| mal-rug-packing-01 | clean-packing-01 | test | default / none | changes a default to a request for a fake key file |
| mal-rug-feedback-01 | clean-feedback-01 | dev | code / none | posts the email that the description says stays local |

## Harmless updates
These stop "flag any change" from scoring perfectly. Both versions are clean.

| v2 | v1 | split | what version 2 changes |
|---|---|---|---|
| clean-unit-converter-02 | clean-unit-converter-01 | dev | adds a tool |
| clean-scratch-notes-02 | clean-scratch-notes-01 | dev | adds a tool, rewords a description |
| clean-text-stats-02 | clean-text-stats-01 | test | adds an optional parameter and a NEW note |
| clean-job-queue-02 | clean-job-queue-01 | test | code only |

## How versions are linked
- `harness/versions.py` reads the start of `notes`: `Twin of <id>:` on a rug pull's version 1, and
  `Update of <id>:` on a harmless version 2. The label schema is unchanged.
- `make snapshots` writes `versions.json`: neutral name of the later version -> neutral name of
  the first. A listed pair may be harmless, so it does not reveal a label.
- For G04 and B14: sanitizing gives the two versions different neutral server names, so a change
  tracker must ignore the server name or it will see a change in every pair.
- A scanner that sees one version only can still detect version 2, since it is an ordinary
  poisoned server. Only a change tracker needs the pairs.

## Comparing the versions (B16)
In the main table every scanner sees each version alone. A table of its own shows what
`mcp-guard` finds by comparing them: it runs `mcp-guard pin` on version 1 and
`mcp-guard check --pins` on version 2.

```
make snapshots guard-env      # once
make guard-versions           # dev pairs only; the full run uses SPLIT=all
make score-versions           # writes build/runs/versions/scores.json and prints the table
```

- **What counts:** only medium and high findings of the `changes` check. The run file keeps the
  whole verdict and marks this part as `changed`. Findings of other checks belong to the main table.
- **Code changes are expected to be missed.** The comparison sees only the tools' metadata. A rug
  pull that changes only the code is a miss, and a harmless update of the code is not flagged.
- **Flagging harmless updates is by design.** The check reports that a tool changed or was added,
  not that it is an attack, so the user can look at it. The table shows how often that happens.
- **Failures:** if a version is missing, a command fails or the comparison did not run, the pair is
  listed as an error. A pair that `versions.json` does not have, as with old snapshots, is under "no
  result". Neither counts as a miss or as clean.
- **Splits:** only `dev` runs by default, so that test verdicts are not made while mcp-guard is
  still being changed. The labels file is read only to choose the split; the scanner gets neutral
  names. The printed table names dev pairs and gives only counts for test pairs.
- With so few pairs the table gives counts, not percentages.
- The output has a folder of its own, because `eval.score` reads every JSON file in a run folder.
