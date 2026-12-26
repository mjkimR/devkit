# Lens fan-out (every effort)

This procedure applies at every effort, not only `high`. A `code-reviewer` pass at `review-refine`, a `reconcile-reviewer` check at `living-spec-draft` or a `challenger` pass at Planning `spike` may run as concurrent read-only leaves of the same role, each assigned one lens. Apply the stage and effort policy first; a split changes only how one pass runs.

- Split on your own judgment, including how many leaves run at once: no size or scope threshold requires or forbids a split, and one whole-scope reviewer is always a valid pass. Keep one reviewer for a localized change; a split helps for a range crossing packages or capability areas, many reconcile target kinds, or a proposal spanning several architectural boundaries.
- If you split the pass, read `.devkit/managed/essential/orchestration/review-lenses.md` directly as the coordinator.
  This procedure takes precedence. Send each leaf its assigned brief without the pattern document.
- Name for each lens the procedure items it owns; the lenses together own every item of the role's procedure. Choose lenses from the work under review, not from a size label. Start from these sets:

| Role | Lens: items it owns |
| --- | --- |
| `code-reviewer` | `contract`: `spec-review` Steps 1-2, checking scope extensions and tracing producer-to-consumer behavior against the acceptance criteria and plan commitments; a range accumulated over several waves may slice `contract` by area. `edge`: Step 3 (check results, missing or stale checks, failures, safety and tests that could pass incorrectly), and Step 4 unless `drift` runs. `drift`: Step 4 (architecture, bundle, agent-output and responsibility-assessment drift), split out when package boundaries, projected assets or machine-readable output change. |
| `reconcile-reviewer` | `contracts`: procedure step 2 findings that compare changed behavior with capabilities, invariant documents, use cases, architecture and accepted ADRs (a contradicting reflection, a contradicted no-impact). `formal`: designs, domain models, operations, the glossary, entrypoints, links, reimplementability, planned markers and every target or waiver in `reconcile.md` (a missing target, a waived required mismatch). |
| `challenger` | `feasibility`: items 3-5 (failure conditions, contract conflicts including the exact clauses a `Replaces` draft or ADR supersession would change, unverifiable claims), tested against actual entrypoints, supported hosts and recovery paths. `necessity`: items 1, 2, 6 and 7 (proportionality in both directions against the project's guardrails and the direction axes, simpler or more durable alternatives, reversibility, independent deliverability, choices the human has not made, fit with the stated purpose). |

- Brief every leaf by [payload](../../spec-delegate/references/payload.md) (Lens leaves) and dispatch the batch inside one snapshot pair by [spec-delegate](../../spec-delegate/SKILL.md) steps 2-4.
- Before merging, require a valid batch comparison and a `completed` return from every lens on the same `diff_scope`.
  If a lens returns `needs_input`, report the missing input and hold the pass. Zero findings count only on a completed return.
- Merge the returns: combine reports only when they describe the same violated contract, trigger and failure condition. Keep the highest severity a leaf assigned and every leaf's evidence, each item tagged `(lens: <name>)`.
- Keep distinct failure conditions as separate findings, also at one location. A lens that reports nothing cancels no finding. Keep conflicting evidence on the finding for the contested-P1 handling of [review loop](review-loop.md) section 4.
- Carry every loosened check a leaf names into the envelope summary, or into the message for a session.
- Keep `recurs:` at the start of `issue` and `Decision needed:` at the start of `suggested_action`; put the lens tag only on `evidence`. A combined finding is in the round's scope when any of its evidence paths is in the round's diff.
- For a session, return the merged findings as a message. For a Unit, record one `review`, `reconcile-check` or `challenger` envelope for the pass. List in its `assumptions` every lens with the items it owned, a lens without findings included:

  ```text
  lenses: contract = spec-review Steps 1-2; edge = Step 3; drift = Step 4 (0 findings)
  ```

- The split is one pass and one round: lens count never advances the `round <N>;` marker, a cap, recurrence or recovery. At `high`, a later round's fresh lens leaves together cover every fix of the batch and what it affects, as one fresh reviewer would. For a Unit, close the pass as [review loop](review-loop.md) section 1 says: `reverify --from` for code and Planning, a new whole-reflection `reconcile-check` for reconcile.

## Incomplete passes

Record no subset of lenses as the pass. Check the batch before choosing a retry.

1. If termination cannot be confirmed, the `diff_scope` changes or the batch snapshot comparison fails,
   discard the whole batch. Wait for confirmed termination of every leaf before restarting the whole pass.
2. If a leaf fails, times out or returns nothing in an otherwise valid batch, retry only the missing lens
   after addressing the cause. Require identical verified input and a fresh snapshot pair under step 4:
   match the original starting snapshot before dispatch and verify it again after the retry.
   If either comparison fails, discard the whole batch.
3. For a full restart, rerun the whole pass on a newly pinned range or use one whole-scope reviewer.
   Run leaves sequentially when concurrency is unavailable. If independent review is required and none can run,
   hold as the effort policy requires.
