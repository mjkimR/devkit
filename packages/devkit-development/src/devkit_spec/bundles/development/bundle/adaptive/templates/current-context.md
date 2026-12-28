# Adaptive-dev current context

Source: <commit>

Project-owned `.devkit/adaptive-dev.md`, written by the Host; not a Unit or immutable history. Replace `<commit>` with the last work commit this record describes, keep the headings below in this order, append the extension headings `uv run devkit adaptive extensions show` lists after them, and delete prompts that do not apply.

## Goal and intended usage

Product goal, intended users, constraints, representative flow and signs of usefulness.

## Retained decisions and current choices

User decisions, implementation choices and assumptions needing evidence, kept apart, each with the reason that still matters.
Include alternatives, evidence, reopening conditions and links to shared premises and replacement choices.

## Documents

Map each retained behavior, structure or choice to its document ID, or its path where the document has no ID; mark one without a document `undocumented`. Link, never copy document content. If the project has no document yet, say so here.

Include warranted DOMAIN, DESIGN and OPS IDs and source/detail/artifact comparison evidence, or a bounded
unaffected reason. Missing required coverage stays `undocumented`; source changes invalidate affected evidence.

## Run and verify

Setup, run and check commands with required environment. Per observed result: source/artifact identity, actual command or interaction, outcome and limitation. Mark unexecuted or skipped checks unverified.

## In flight

For each unfinished request, keep the original task ID, approach and origin with the project, goal and working source through final verification and repair.
For in-flight work, you may mention a milestone ID here for context. It grants no membership.
List active and paused requests separately. Keep recovery facts inline even for a linked workspace.
For immediate work without a workspace, keep the details here or identify their verified product notes.

Source identity, dirty or unmerged results, active ownership and the next recovery action of each; `uv run devkit adaptive boundary list` shows the recorded tasks, if any.

During a batch sequence, one sequence pointer entry: the goal with its results, the base commit, the finished and remaining steps and the next one; rewrite it in place and drop it at the end.

## Open questions and limitations

Unresolved product or technical decisions and missing evidence that still affect work. Link research notes' current evidence, surviving alternatives and reopening conditions; link a retained research material by its `MAT-<slug>` ID. Record a failure the user accepted at landing.

A failed approach that still affects work: reason, source identity, owner, surviving hypothesis, retry condition and recovery action. Recheck applicability on resume.

## Next useful action

One executable action and what its result decides; link current product documents or retained evidence when present.
