---
reconcile_id: REC-execution-size-xl-screening
status: resolved
targets:
  - file: docs/capabilities/delivery/CAP-DLV-proposal-planning.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-delivery-workflows.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-delivery-roles.md
    resolution: modified
  - file: docs/capabilities/harness/CAP-HARN-agent-guidance.md
    resolution: modified
  - file: docs/usecases/delivery/UC-plan-and-hand-off-a-proposal.md
    resolution: modified
  - file: docs/usecases/delivery/UC-route-development-intent.md
    resolution: modified
formal_docs:
  design: "none: DESIGN-proposal-handoff and the devkit-agt workflow engine never read size; the diff changes only the sdd-proposal exit list (data) and two devkit-spec use-case conditions"
  domain: "none: proposal and Unit identities and relationships are unchanged; size stays an optional frontmatter value with no persisted format, identity or ordering change"
  operations: "none: no OPS document routes by size; a changed goal or scope keeps the existing problem route of CAP-DLV-delivery-workflows rule 7"
---

# Reconcile: `SPEC-execution-size-xl-screening`

## Targets

| Target | Change | Source |
| --- | --- | --- |
| `CAP-DLV-proposal-planning` | Rule **Backlog changes only a draft not in Planning** edited in place: size predicate, intent-exit, attach and "decompose first" text removed; the Backlog screen (incl. pre-existing `XL` labels), decomposer trigger "a screen that found separate goals" and the evidence-citation sentence added. Rule **One writer of an acceptance**: size condition removed, "`size` is not a condition, as `ADR-proposal-acceptance` states" added. New rule 22 `CAP-DLV-proposal-planning#advisory-execution-estimate`. §4.3 `size` row: the four bundle/wave bands | `features/delivery/usecases/attach.py`, `features/proposals/usecases/accept.py`, `base/axes.py`, `workflows/sdd-proposal.md`, `skills/spec/references/backlog.md.jinja` |
| `CAP-DLV-delivery-workflows` | New rule 26 `CAP-DLV-delivery-workflows#an-estimate-never-gates-development` after rule 25; §4.2 `sdd-proposal` exit `anchor-exists` only; §4.7 `worktree start` row drops the size clause | `workflows/sdd-proposal.md`, `attach.py`; `skills/spec/references/worker-records.md` plan-deviations item (unchanged) |
| `CAP-DLV-delivery-roles` | §4.1 `decomposer` row: goals or task kinds, never a size; design-item ownership with Non-Goal citations; evidence pointers; any advisory child size. §4.1.2 decomposer triggers | `subagents/decomposer.md` |
| `CAP-HARN-agent-guidance` | Backlog paragraph: advisory size, legacy-label screen, evidence citation; reclassification no longer requires no `size: XL`; spec-next: size never decides eligibility, ordering kept, legacy-label screen | `skills/spec/references/backlog.md.jinja`, `skills/spec-next/references/next-work.md` |
| `UC-plan-and-hand-off-a-proposal` | Extension 1a (size exit unmet) removed; size removed from 2b and Scenario 6; new Scenario 27 (an XL draft planned like any other beside the `needs_decompose` return) | `test_advisory_size.py`, `test_attach.py` |
| `UC-route-development-intent` | 1a and 3c no longer route by `XL`; 3c compares a parser bugfix plus a search feature (two drafts) with a four-stage migration (one proposal, `size: XL`, ordinary Planning) | `skills/spec/references/backlog.md.jinja` |

## Blueprint deviations

- The blueprint's "rule 3" (its own list numbering) is written as the slug `CAP-DLV-proposal-planning#advisory-execution-estimate`; the rule lands as number 22.
- The blueprint's delivery-workflows draft cited "rule 11" (exception stage) for a changed goal or scope. The landed rule cites rule 7, the rule that stops Development as a `problem` when goal, scope or contract must change and says it is not the exception stage; the code review confirmed this reading.
- The "Replaces" drafts landed under the current rule names, so existing `@pytest.mark.contract` anchors stay valid, as the blueprint requires.

## Planned direction

The six targets hold no `[planned]` rule or `status: planned` frontmatter touched by this change; none was delivered or re-pointed.

## Unaffected owners

- `ADR-proposal-acceptance`: unchanged; its "No size limit applies" clause now holds again.
- `docs/decisions/2026-11/20261102-roadmap-and-milestones-ledger.md` ordering by size: kept (spec-next still orders by size).
- `CAP-DLV-delivery-workflows` rule 15 "small size alone is insufficient" negations: unchanged, still true.
- devkit-viewer's size filter options: descriptive display, unchanged.

## Source feedback

- `FB-decomposed-children-share-design-items`: status `promoted` (terminal); no disposition. The delivered wording is the decomposer step 3 and `CAP-DLV-delivery-roles` §4.1, tested by `test_role_contracts.py`.
- `FB-backlog-draft-premises-unverified`: status `promoted` (terminal); no disposition. The delivered wording is in `backlog.md` Requests and decomposition and `CAP-DLV-proposal-planning`, tested by `test_backlog_roles_guidance.py::test_backlog_claims_cite_their_source`.

## Deferred work

None.

## Entrypoints

`spec-entrypoints` applied two pairs: `CAP-DLV-proposal-planning` gains `packages/devkit-spec/src/devkit_spec/features/delivery/usecases/attach.py` (the `plan-` attach check its Backlog rule describes) and `CAP-DLV-delivery-roles` gains `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/subagents/decomposer.md` (the §4.1 row this change rewrote). Rejected: `base/axes.py` (shared vocabulary, no doorway), whole `features/delivery` and `features/proposals` directories (broad shared directories), bundle reference files already reached through the workflows directory or skill entrypoints, and test paths.
