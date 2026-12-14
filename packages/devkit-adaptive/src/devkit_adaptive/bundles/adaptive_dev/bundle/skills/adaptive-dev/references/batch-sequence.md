# Batch sequence

A batch sequence runs one goal as dependency-ordered batches, each an ordinary batch of `tiers.md` that lands green before the next is planned. It adds no command, record, heading or tier.

## When to sequence

- Run the goal as a batch sequence when later work depends on what earlier work settles, or when the writers or diff exceed what one batch tier can integrate and review well.
- Work that fits one batch runs as one batch; dependency alone does not force a sequence, because one batch already orders dependent tasks.

## Decompose

1. Write the goal's success outcomes: observable results the finished goal must show, each checkable against the combined tree.
2. Decompose the goal into dependency-ordered batches; give each batch the interfaces it must settle and the outcomes it advances.
3. Record the sequence base: the commit the first batch starts from.

## Each batch

1. Plan the batch before dispatching its tasks, from the current tree, the remaining plan and what earlier batches carried forward.
2. Dispatch, run the task tier and integrate as for any batch.
3. Run the unchanged batch tier with `uv run devkit adaptive plan --tier batch --base <batch base>`, where the batch base is the commit this batch started from, and land the batch green before planning the next.

## Carry forward

- After each landing, carry the interfaces the batch settled and the open issues it left into the plan of the remaining batches, and revise that plan where it no longer holds.
- An interface that outlives its batch follows the shared-interface guidance of `documents.md`.
- An open issue that outlives its batch goes to "Open questions and limitations" in current context.

## Last batch

- In the last batch, brief its batch-tier `reviewer` pass to check each success outcome against the combined tree, with the diff from the sequence base for orientation and changes the sequence did not make out of scope; this is the whole-sequence review, not an extra pass or landing.
- Repair an unmet outcome under green landing; if meeting it needs a goal change, stop and get the user's direction.

## Sequence pointer

- While a sequence is in progress, keep one sequence pointer entry in the `In flight` section of current context: the sequence goal, its base commit, the batches completed through the record's `Source:` commit, the remaining batches and the next batch.
- Rewrite the entry in place at each current-context update; never append a history of batches.
- The last batch's update states that the sequence ends with that landing and drops the entry; a failure checkpoint after a failed landing restores it.
- On resume, confirm from Git whether the batch the record describes landed, then continue with the next batch or replan the remaining batches when the pointer and Git disagree; resume needs only current context and Git.

## Scratchpad

1. If working notes help, create one run directory per sequence; first confirm the path is ignored and holds no tracked file:

   ```bash
   mkdir -p .devkit/transient/adaptive
   run="$(mktemp -d .devkit/transient/adaptive/run-XXXXXX)"
   git check-ignore --no-index -- "$run/notes.md"   # prints the path
   git ls-files -- "$run"                           # prints nothing
   ```

   If `git check-ignore` prints nothing or `git ls-files` lists a file, write no scratchpad and keep notes in your own context; never edit ignore rules to make room.
2. Keep the notes free-form, for example the decomposition, the success outcomes, each batch's plan and handoff notes.
3. Never commit the scratchpad and never delete it automatically; the user removes the directory.
4. No command reads the scratchpad; never pass it to a role as authority or rely on it for resume, and when it disagrees with current context or Git, current context and Git win.
