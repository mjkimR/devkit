---
reconcile_id: REC-remove-overall-refactor
status: resolved
targets:
  - file: docs/capabilities/delivery/CAP-DLV-delivery-workflows.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-review-refactor.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-performance-pass.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-proposal-planning.md
    resolution: modified
  - file: docs/capabilities/harness/CAP-HARN-agent-guidance.md
    resolution: modified
  - file: docs/capabilities/distribution/CAP-DIST-agent-projections.md
    resolution: modified
  - file: docs/capabilities/distribution/CAP-DIST-content-packages.md
    resolution: modified
  - file: docs/usecases/delivery/UC-route-development-intent.md
    resolution: modified
  - file: docs/usecases/governance/UC-review-and-refactor-accumulated-slop.md
    resolution: modified
  - file: docs/usecases/governance/UC-speed-up-selected-slow-operations.md
    resolution: modified
  - file: docs/architecture/ARCH-04-delivery-strategy.md
    resolution: modified
  - file: docs/decisions/2026-12/20261208-remove-overall-refactor.md
    resolution: modified
  - file: docs/decisions/2026-12/20261208-moonshot-design-plus-ideas.md
    resolution: modified
  - file: docs/decisions/2026-11/20261102-delivery-classification.md
    resolution: modified
  - file: docs/decisions/2026-11/20261102-review-refactor-application.md
    resolution: modified
  - file: docs/decisions/2026-11/20261102-performance-pass.md
    resolution: modified
  - file: docs/decisions/2026-12/20261207-brief-only-moonshot-subagent.md
    resolution: modified
formal_docs:
  design: "none: no document under docs/designs names overall-refactor, sdd-overall-refactor, the review-refactor application procedure or the moonshot return (rg over docs/designs at be73707d4)"
  domain: "none: the change introduces, renames or retires no domain term; task kind, workflow and moonshot are not glossary entries (rg over docs/domain and docs/steering)"
  operations: "none: no operations procedure runs a review-refactor application, the removed workflow or moonshot (rg over docs/operations)"
---

# Reconcile: `SPEC-remove-overall-refactor`

## Living Spec reflection

| Document | Change | AC |
| --- | --- | --- |
| `CAP-DLV-delivery-workflows` | `#one-definition-per-classification` drops the task kind and routes multi-area behavior-preserving changes by the ordinary criteria (normally `spec` depth with waves); five definitions in §2, the 4.1 catalog and the 4.2 stage list | AC-01, AC-03, AC-06 |
| `CAP-DLV-review-refactor` | summary and scope; `#route` routes through the repository workflow; the Direct mode rule retired; new `#branch-and-edits` keeps "No governance relaxation" and "Unrelated changes"; `#commits-and-verification` and `#review-report-and-integration` compressed to match `applying.md` §4-§5 | AC-04, AC-06 |
| `CAP-DLV-performance-pass` | out-of-scope bullet on the direct-mode overall-refactor route removed; `#application` branch sub-rule names the routed workflow; `#reviewer-brief` names a reviewer without "fresh" | AC-05, AC-06 |
| `CAP-DLV-proposal-planning` | `#divergence-routing` per design and per idea; `#moonshot-record` counts across all designs and ideas; `#moonshot-brief` unchanged | AC-09 |
| `CAP-HARN-agent-guidance` | workflow asset row lists five workflows | AC-06 |
| `CAP-DIST-agent-projections` | `#moonshot-subagent` and its intro paragraph state the widened return | AC-08, AC-09 |
| `CAP-DIST-content-packages` | maintenance paragraph: application through the repository's development workflow | AC-06 |
| `UC-route-development-intent` | step 3 clause; alternative 3d, its postcondition mention and Scenario 7 removed; scenarios renumbered (no citation of the numbers exists) | AC-06 |
| `UC-review-and-refactor-accumulated-slop` | flow, extensions and scenarios restate the compressed application (no-workflow extension 6a, reviewer of the diff without the self-review alternative) | AC-04, AC-06 |
| `UC-speed-up-selected-slow-operations` | reviewer of the diff without "fresh" and without the self-review extension 8b, matching `applying.md` section 5 (performance-pass playbook text unchanged, Decision 5) | AC-06 |
| `ARCH-04-delivery-strategy` | constitution prose: multi-area refactors classified like any change | AC-06 |
| ADR-remove-overall-refactor, ADR-moonshot-design-plus-ideas | new accepted ADRs with `supersedes` | AC-07 |
| Four superseded ADRs | one "Superseded in part" pointer each, additions only (`git diff 8fd0c0155 --numstat`) | AC-07 |

Retired rule IDs: CAP-DLV-review-refactor#direct-mode (retired, written without a code span) has inbound citations only in history (a completed spec's
material and `docs/materials/`), which keep their text (Non-Goal 3). No other rule ID was renamed or removed.

Removed paths: `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/workflows/sdd-overall-refactor.md` has no
replacement (Decision 1, no shim); its managed projection is removed by sync and the receipt
(`.devkit/installation.json`) drops the asset.

## Planned direction

The targets hold no `[planned]` rule or `status: planned` document touched by this change; none is delivered or
re-pointed.

## Deferred work and source feedback

None deferred. The spec carries no source feedback.

## Entrypoints

`devkit spec entrypoints derive` offered 131 new pairs, the cross product of bundle-wide task boundaries and
targets; none was applied. Each target's existing `entrypoints` already name its doorway (`CAP-DLV-delivery-workflows`
keeps the `workflows/` directory, `CAP-DLV-review-refactor` the playbook `SKILL.md`, `CAP-DIST-agent-projections` the
`moonshot.md` contract), and the other candidates are tests, references or files owned by another capability. No
entrypoint names the deleted workflow file.
