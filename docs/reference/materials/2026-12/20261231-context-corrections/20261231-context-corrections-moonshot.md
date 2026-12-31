---
id: MAT-context-corrections-moonshot
title: Correcting a live assignment and rechecking a mixed result
created_at: 2026-12-31
---

# [MAT-context-corrections-moonshot] Correcting a live assignment and rechecking a mixed result

Isolation: brief only. Codex emulation. The designer reported no tools, files or edits.
A separate Scout inspected revision `df0bf8db70cba0490b11785ee9968c43d534cd7c`.
Tree, index and HEAD matched before and after. This comparison is a read-only trace.

## Designer return

The coordinator quotes the correction once in the existing authorized conversation, identifies
affected assumptions and sends each affected delegate a private replacement assignment with its
source message, dependencies and permissions. Unaffected work continues. No new record is needed.
Each finding carries assumptions and evidence. Recheck changed dependencies including previously
accepted downstream decisions, reconcile irrevocable effects and keep human approvals.
After loss retrieve the authorized conversation or reissue the assignment with scoped evidence.
Withhold private content and pause affected actions on uncertainty. Optional notes only accelerate lookup.

This assumes retrievable messages, identifiable supersession, private routing, surviving evidence
and recognizable dependencies. Missing history or undocumented dependencies defeat zero reconstruction.
Test one correction, two delegates, a mixed late result and replacement without notes. Reject stale
authorization, crossed privacy boundaries or guessed recovery. Vary downstream dependencies and history.

## Worker comparison and test

| Option | First useful result | Cost and classification |
| --- | --- | --- |
| Existing handoff and writer checkpoint alone (worker minimum) | A reached writer can save Y. A reader can act on a current brief but cannot save Y. | No CLI change. After compaction a reader may recover X and require the Host to reconstruct Y each time. |
| Designer's private reissue and per-claim check | A verified replacement can use the valid part of a mixed result immediately. | Better for indirect dependencies. Adopt the check and scoped brief in Planning decisions 1 and 4. Requiring a source message or verbatim quote for every result offered no gain where ordinary messages lack stable references. Use accessible evidence and scoped meaning. |
| Explicit update of the existing binding (worker selection) | A verified returning reader or writer can see Y despite missed messages. A stale writer observes a conflict. | One explicit update per affected note, plus preview when needed. Keep private slots and existing handoff. Conversation retrieval alone lacked context about the existing reader and version limits. No second ledger or new runtime. |

**Prediction.** A verified replacement can reuse a test independently of permission to publish.
On paper A's result links a test to unchanged code but assumes permission. B's unrelated work continues.
After withdrawal, the Host with the test source can report the pass and hold publication. If a downstream
readiness decision rested on permission, reopen it too. With no reachable history, an unchanged saved
brief still authorizes X in error if treated as current. A reissued verified brief solves this with an
exchange. An updated private note can recover the correction with no extra conversation lookup for that
fact. Neither path can invent missing authority. Removing both sources requires clarification.
No live delivery, compaction, or reduction in actual rework was measured.

## Evidence and reuse

At this revision the project feature's `usecases/working_context.py` validates a caller at lines 115–132,
compares versions at 179–193 and merges local progress at 245–249. Reader fields are empty. A writer
can change its own next action at a new revision. Binding replacement preserves fields under matching
role and scope. The CLI and store test references are in the Scout return. The Host's checkpoint never
changes A's slot. Carry the correction outside the private progress keys and over the existing version
boundary. The Host judges meaning because the same action text can be legitimate under another premise.

Reuse in `packages/devkit-dist/src/devkit_dist/features/project/`:
use `models/strict_json.py#strict_json_loads`, `usecases/task_approach.py#ResolveTaskApproach` and
`repositories/working_context.py#ContextStore` for parsing, evidence, locking and atomic writes.
Extend `usecases/working_context.py#WorkingContext.execute` and `cli.py#_command` in place.
Recheck these names and refresh routes against the Development baseline. No assumptions about
unmerged selection or reminder features.
