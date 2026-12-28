# Batch sequence

When a goal is too large to integrate and check well in one go, you can land it in steps.

1. Write down the observable results the finished goal must show.
2. Order the steps by what later work depends on. Prepare or start independent work of a later step whenever it is useful.
3. Land each step in a working state by `tiers.md`, and revise the remaining plan with what the step settled or left open.
   Carry applicable evidence into later steps and reopen a choice only when new evidence or changed conditions could alter it.
   For example, reuse the upstream fix across clients on the same version and investigate only the client with a different API.
4. At the end, check every result of step 1 on the combined tree, not only the last step.

While the sequence runs, keep one pointer to it in the `In flight` section of current context: the goal with its
results, the base commit, the finished and remaining steps and the next one. Rewrite it in place and drop it at the end.
On resume, confirm from Git what actually landed.

While converging, follow `steering.md`: start no new step and report the ones you did not attempt.

## Scratchpad

Keep working notes in an ignored directory if they help:

```bash
run=''
if git check-ignore --no-index -- .devkit/transient/adaptive/ &&
   tracked="$(git ls-files -- .devkit/transient/adaptive)" && [ -z "$tracked" ]; then
  mkdir -p .devkit/transient/adaptive &&
    run="$(mktemp -d .devkit/transient/adaptive/run-XXXXXX)"
fi
```

If `run` is empty, keep the notes in your own context instead of editing ignore rules. Never commit the notes, and leave
their removal to the user. When they disagree with current context or Git, trust those.
