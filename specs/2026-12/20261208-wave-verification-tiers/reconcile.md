---
reconcile_id: REC-wave-verification-tiers
status: resolved
targets:
  - file: docs/capabilities/delivery/CAP-DLV-delivery-workflows.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-spec-bundles.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-proposal-planning.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-delivery-roles.md
    resolution: modified
  - file: docs/capabilities/harness/CAP-HARN-agent-guidance.md
    resolution: modified
  - file: docs/designs/delivery/DESIGN-spec-wave-execution/design.md
    resolution: modified
  - file: docs/operations/OPS-spec-wave-recovery.md
    resolution: modified
  - file: docs/usecases/delivery/UC-drive-development-to-integration.md
    resolution: modified
  - file: docs/decisions/2026-12/20261208-wave-check-tiers.md
    resolution: modified
related_designs: [DESIGN-spec-wave-execution]
related_operations: [OPS-spec-wave-recovery]
formal_docs:
  domain: "none: DOMAIN-delivery-relationships owns task dependency edges; _Expected-Red names the later task that clears a declared failing test, orders nothing and is no dependency edge, and CAP-DLV-spec-bundles section 4.6 is its sole statement owner"
---

# Reconcile: `SPEC-wave-verification-tiers`

## Living Spec reflection

- `CAP-DLV-delivery-workflows`: the rule "Green wave release" became `CAP-DLV-delivery-workflows#tiered-wave-release`
  (renamed because the rule no longer requires green at every wave); `CAP-DLV-delivery-workflows#declared-red-handoff`
  is new (case (b) is named "recorded", and a `red` entry requires the wave to add an admitted failing test, so
  carried failures alone record `green`); `CAP-DLV-delivery-workflows#resume-at-a-verified-commit` has the replacement body under its unchanged ID.
  Later rules were renumbered. No citation of the old rule ID remains outside this Unit's plain-text mentions.
  Source: `bundle.py` (`_ATTEMPT`, final-wave refusal), `recovery.md` script, `spec-orchestrate` waves steps 5, 6, 8.
- `CAP-DLV-spec-bundles` §4.6 and §4.7: the `_Expected-Red:` field, the between-wave and final exit placement, the
  `— red` heading refused on the final wave, item 4 with the carried list, and the clearing-task defect, checked
  after the rest of the task graph (source: `wave_graph.py`).
- `CAP-DLV-proposal-planning`: `CAP-DLV-proposal-planning#advisory-execution-estimate` uses the wave bands of §4.3
  and the `size` row counts dependent waves only (source: `backlog.md.jinja`, `templates/proposal.md`,
  `scaffold.py`).
- `CAP-DLV-delivery-roles` §4.1: the `implementer` write scope includes its own ignored probe subdirectory.
- `CAP-HARN-agent-guidance`: its restatement of the size estimate reads "advisory wave estimate". Its mention of
  labels that predate the bundle/wave bands names a past event and stays.
- `UC-drive-development-to-integration`: extension 2a, 2b and scenario 34 follow the `green` or `red` handoff and
  "once the final wave is green".
- `ADR-wave-check-tiers` (promoted by the handoff, `proposal:` names this spec): reference repair only. The context
  no longer cites the old rule ID and the outcome traces cite `CAP-DLV-delivery-workflows#tiered-wave-release` and
  `CAP-DLV-delivery-workflows#declared-red-handoff`; the decision is unchanged.

## Design, domain and operations

- `DESIGN-spec-wave-execution` (modified): datasheet status `green`, `red` or `held`, identity unchanged; the two
  consumers treat `red` like `green` and the final wave completes only on `green`; the check tier paragraph with the
  devkit e2e selection example (the Host placed that example in devkit docs only; the design is its devkit
  instance); update triggers name `test_wave_reader.py`. Source identity: `bundle.py`, `recovery.md`.
- `OPS-spec-wave-recovery` (modified): a `red` prerequisite row and the normal-state observation.
- Domain: unaffected, reason in the frontmatter.

## Planned direction

No target carries a `[planned]` rule or `status: planned` frontmatter for this change; the rule drafts of
`PROP-wave-verification-tiers-target` were written as current rules. Nothing remains planned.

## Architecture

`docs/architecture/` restates that the orchestrator runs combined exits and records the wave
(`ARCH-04-1-ecosystem-boundaries`, `ARCH-05-2-components`, `ARCH-04-delivery-strategy`), which still holds per tier;
no architecture edit was needed.

## Entrypoints

`devkit spec entrypoints derive` offered 130 new pairs; none was applied. The touched documents already declare their
doorways (`DESIGN-spec-wave-execution`: `recovery.md`, `bundle.py`; `CAP-DLV-delivery-workflows` and
`UC-drive-development-to-integration`: `spec-orchestrate` SKILL; `CAP-DLV-proposal-planning`: `scaffold.py`;
`CAP-DLV-delivery-roles`: `implementer.md`, `development-worker.md.jinja`). The candidates are helpers, tests or
bundle files the document touched only for wording, and `CAP-DLV-spec-bundles` changed only its format statements,
whose reading start (`devkit spec wave check`) lies outside this Unit's boundaries.

## Source feedback

All four sources are open and live in other spec bundles, outside this Unit's write scope; the Host records their
dispositions.

- `FB-wave-commit-refused-by-repo-wide-gate`: addressed by add-migrate-remove ordering in `spec-tasks` and the red
  scope limited to tests (lint, type, rule, sync and generated failures always hold); verified by
  `test_wave_dispatch_guidance.py`. Recommended outcome: resolved by `SPEC-wave-verification-tiers`.
- `FB-leaf-uv-run-relocks-reserved-lockfile`: the `implementer` brief and role require `uv run --frozen`; verified by
  `test_role_contracts.py`. Recommended outcome: resolved.
- `FB-implementer-leaves-share-helper-scratch`: each leaf gets its own `<probe path>/<task ID>/` as an assigned path
  (payload, role, `spec-orchestrate` step 3, `CAP-DLV-delivery-roles`); verified by `test_role_contracts.py`.
  Recommended outcome: resolved.
- `FB-wave-graph-has-no-home-for-final-check-ac`: `spec-tasks` and `CAP-DLV-spec-bundles` §4.6 place a final-check
  acceptance criterion on a final-wave task; verified by `test_wave_dispatch_guidance.py`. Recommended outcome:
  resolved.

## Deferred work

None.
