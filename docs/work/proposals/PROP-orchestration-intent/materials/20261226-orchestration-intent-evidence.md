# Evidence: lookup and wording tests

Both probes ran on copies of HEAD `c9af63921` in the ignored probe directory of the Planning worktree.

## Lookup

The copy held both records and both adoption blocks of `target-docs.md`. Each query ran with `--strict` and exited 0.
The queries were repeated with the same result after the review findings changed the record bodies. `devkit rules check`
reports nothing on the two record files.

| Query | Passages returned |
| --- | --- |
| `--owner CAP-DLV-adaptive-development` | `#host-discretion`, `#one-writer-per-file` and the four sections of `global/intent/adaptive-delegation`, all in scope `adaptive` |
| `--owner CAP-DIST-essential-bundle` | `#active-delegation`, `#unit-size` and the four sections of `global/intent/explicit-delegation`, all in scope `explicit` |
| `--subject delegation --namespace global` | Both records and the three delegation rules, each under its own scope |

A first draft named `SPEC-adaptive-shared-worktree` in `Basis`. The lookup then dropped the whole record with
`DOCS_CHOICES_INCOMPLETE`, because a completed spec is no evidence in force. The reference now stands in `Priority`.

## Wording tests

One edit at a time in copied bundle sources, then `test_adaptive_dev_kernel.py` and `test_adaptive_dev.py` for Adaptive
edits or `test_orchestrate_skill.py` for `/orchestrate` edits. The unedited copy passes. One packaging test was left out,
because it needs the installed distribution.

| Edit | Result |
| --- | --- |
| Adaptive: remove "Work directly when a separate context adds nothing" | passes, gap |
| Adaptive: add a fifth fixed limit | fails |
| Adaptive: add "Give every fix to a subagent." under "Choose a pattern" | passes, review only |
| Adaptive: remove the precedence over a stricter shared stance | fails |
| Explicit: replace the trivial action by "a small fix" | fails |
| Explicit: add a fourth action the coordinator keeps | fails |
| Explicit: add "Keep a fix that takes under five minutes." after "In doubt, hand it off." | passes, review only |
| Explicit: replace "whatever its size" by "a large unit" | fails |
