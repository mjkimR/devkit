---
reconcile_id: REC-challenger-and-planning-direction-balance
status: resolved
targets:
  - file: docs/capabilities/delivery/CAP-DLV-proposal-planning.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-delivery-workflows.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-delivery-roles.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-idea-discovery.md
    resolution: modified
  - file: docs/decisions/2026-12/20261209-bidirectional-planning-criticism.md
    resolution: modified
formal_docs:
  design: "none: no DESIGN document describes challenger criteria, Planning severity or divergence routing; the change is bundle guidance text with no mechanism"
  domain: "none: no domain model or glossary term changes; direction axes are a spec-bundle reference concept, not a domain entity"
  operations: "none: no operational procedure, recovery path or runbook changes; no runtime behavior changes"
---

# Reconcile: `SPEC-challenger-and-planning-direction-balance`

## Capabilities

| Rule | Outcome | Source |
| --- | --- | --- |
| `CAP-DLV-proposal-planning#divergence-routing` | Replaced in place by the **Direction-weighed divergence routing** draft under the existing name **Divergence routing**: "better" defined by evidence and the direction axes; an unblocked better divergence the tradeoff question catches goes to the user. The `Replaces` sentence was dropped and the rule ID kept. | `skills/spec/references/planning.md`, `skills/spec/references/direction-axes.md` |
| `CAP-DLV-proposal-planning#direction-tradeoff-question` | Added after it (current rule) | `planning.md` step 3, `worker-records.md` §2 |
| `CAP-DLV-proposal-planning#ranked-tradeoff-decision` | Added (current rule) | `planning.md` step 3 |
| `CAP-DLV-proposal-planning#minimal-and-target-options` | Added (current rule) | `planning.md` step 3 |
| `CAP-DLV-delivery-workflows#declared-supersession-severity` | Added after `CAP-DLV-delivery-workflows#activity-effort-sets-the-review-never-the-floor`, whose per-kind `P1` wording stays | `skills/spec/references/review-loop.md` §3, `roles/challenger.md` item 4 |
| `CAP-DLV-delivery-roles#bidirectional-challenger` | Added after `CAP-DLV-delivery-roles#spec-role-files`; the under-scoped evidence item uses the axes reference's term (review-01 #1) | `roles/challenger.md` |
| `CAP-DLV-idea-discovery#minimal-and-target-premises` | Added after `CAP-DLV-idea-discovery#concrete-proposals`; `CAP-DLV-idea-discovery#critique-timing` unchanged | `skills/discovery/SKILL.md` step 3, `roles/idea-challenger.md` item 2 |

Rules after each insertion point were renumbered; every citation in the repository uses rule IDs, and
`devkit rules check` reports no unresolved reference. `CAP-DLV-delivery-workflows#lens-fan-out-within-one-review-pass`
states no lens content and stays unchanged; the `challenger` lens item sets stay `items 3-5` and `items 1, 2 and 6`.

## Planned direction

The four capability targets hold no `[planned]` rule of this change: the drafts lived in `target-docs.md` and were
written as current rules. Other `[planned]` rules in those documents are not delivered by this change and stay as
they are.

## Decisions

- `ADR-bidirectional-planning-criticism` (`proposal:` names this spec): its six outcome-clause citations of rule drafts
  were rewritten to `CAP-DLV-delivery-roles#bidirectional-challenger`,
  `CAP-DLV-delivery-workflows#declared-supersession-severity`, `CAP-DLV-proposal-planning#divergence-routing`,
  `CAP-DLV-proposal-planning#direction-tradeoff-question`, `CAP-DLV-proposal-planning#ranked-tradeoff-decision` and
  `CAP-DLV-proposal-planning#minimal-and-target-options`. Nothing else changed (reference repair).
- `ADR-brief-only-moonshot-subagent`: its "Superseded in part by `ADR-bidirectional-planning-criticism`" line was
  written by the handoff and repeats the superseder's statement; unchanged here.

## Unchanged documents

- `CAP-DOCS-docs-bundle`: its one-owner writing rule already makes `decision-writing` the sole owner of ADR driver and
  option wording; the edit adds wording inside that owner.
- `CAP-HARN-agent-guidance`: states no decision-writing or challenger content.
- `CAP-DLV-workflow-envelopes`, `CAP-DIST-agent-projections`: no envelope field, role frontmatter or `moonshot`
  contract changes; `Direction tradeoff:` is question text, not a field.
- `UC-plan-and-hand-off-a-proposal`: step 3 already gathers criticism as the Planning effort requires and asks the
  questions in one round; the tradeoff question is one more question of that round.
- `UC-discover-and-refine-an-idea`: step 3 already develops concrete proposals from distinct premises and step 4
  pressure-tests them; `CAP-DLV-idea-discovery#minimal-and-target-premises` changes how premises are chosen, not the
  steps, extensions or postconditions.
- Architecture: `ARCH-04-1-ecosystem-boundaries` names `challenger` only as a read-only support role.
- Glossary: no domain term introduced or renamed.

## Entrypoints

`devkit spec entrypoints derive` proposed 63 frontmatter pairs across the four capabilities (every changed bundle
file and test for each document). None was applied: each written rule ends with its own `Entrypoints:` line naming
its doorway files (`planning.md`, `direction-axes.md`, `worker-records.md`, `review-loop.md`, `challenger.md`,
`skills/discovery/SKILL.md`), and the remaining candidates are tests or files of another capability area
(for example the deep-research and docs-bundle files proposed for `CAP-DLV-proposal-planning`). No capability
`entrypoints` frontmatter changed.

## Source feedback and deferred work

No source feedback was carried from Planning, and the spec defers no work.
