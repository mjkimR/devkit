# Batch sequence

A batch sequence runs one goal as dependency-ordered batches, each an ordinary batch of `tiers.md` that lands green before the next is planned. It adds no command, record, heading or tier.

## When to sequence

Weigh two signals: later work depends on what earlier work settles, and the writers or diff exceed what one batch tier can integrate and review well. Run the goal as a batch sequence when they show it does not fit one batch; work that fits one batch runs as one batch, and dependency alone does not force a sequence, because one batch already orders dependent tasks.

## Decompose

1. Write the goal's success outcomes: observable results the finished goal must show, each checkable against the combined tree.
2. Decompose the goal into dependency-ordered batches; give each batch the interfaces it must settle and the outcomes it advances.
3. Record the sequence base: the commit the first batch starts from.

## Convergence during a sequence

When converging, follow `steering.md` before planning or resuming a batch.
Freeze unstarted batches. Verify the retained scope together and report unattempted outcomes separately.
Keep an interrupted sequence recoverable. Never report the original sequence complete on partial delivery.

## Each batch

1. Plan the batch before dispatching its tasks. Use the current tree, remaining plan and earlier handoffs.
   Dispatch the tasks, run the task tier and integrate their results.
   Run the unchanged batch tier with `uv run devkit adaptive plan --tier batch --base <batch base>` using this batch's starting commit.
   Land the batch green before planning the next.

## Carry forward

- After each landing, carry the interfaces the batch settled and the open issues it left into the plan of the remaining batches, and revise that plan where it no longer holds.
- An interface that outlives its batch follows the shared-interface guidance of `documents.md`.
- An open issue that outlives its batch goes to "Open questions and limitations" in that batch's own current-context update (batch tier step 4, before landing), so it survives a context loss after the landing.

## Last batch

- In the last batch, brief its batch-tier `reviewer` pass to check each success outcome against the combined tree, with the diff from the sequence base for orientation and changes the sequence did not make out of scope; this is the whole-sequence review, not an extra pass or landing.
- Repair an unmet outcome under green landing; if meeting it needs a goal change, stop and get the user's direction.

## Sequence pointer

- While a sequence is in progress, keep one sequence pointer entry in the `In flight` section of current context: the sequence goal (including its checkable success outcomes), its base commit, the batches completed through the record's `Source:` commit, the remaining batches and the next batch.
- Rewrite the entry in place at each current-context update; never append a history of batches.
- The last batch's update states that the sequence ends with that landing and drops the entry; any failure checkpoint or pause taken before that landing succeeds restores it.
- On resume, confirm from Git whether the batch the record describes landed, then continue with the next batch or replan the remaining batches when the pointer and Git disagree; after the entry verifies the live request, sequence progress needs only current context and Git.

## Scratchpad

1. If working notes help, create one run directory per sequence, only after Git confirms its parent is ignored and holds no tracked file:

   ```bash
   run=''
   if git check-ignore --no-index -- .devkit/transient/adaptive/ &&
      tracked="$(git ls-files -- .devkit/transient/adaptive)" && [ -z "$tracked" ]; then
     mkdir -p .devkit/transient/adaptive &&
       run="$(mktemp -d .devkit/transient/adaptive/run-XXXXXX)"
   fi
   ```

   If `git check-ignore` prints nothing, `git ls-files` lists a file or either check fails, create no directory and write no scratchpad.
   If `run` is empty, keep notes in your own context. Never edit ignore rules to make room.
2. Keep the notes free-form, for example the decomposition, the success outcomes, each batch's plan and handoff notes.
3. Never commit the scratchpad and never delete it automatically; the user removes the directory.
4. No command reads the scratchpad; never pass it to a role as authority or rely on it for resume, and when it disagrees with current context or Git, current context and Git win.
