---
id: PLAN-wave-verification-tiers
spec: SPEC-wave-verification-tiers
---

# Technical Plan: `SPEC-wave-verification-tiers` Finer wave splits and tiered verification between waves

## 1. Architecture Overview & Impact

- Target Area: `docs/capabilities/delivery/`, the `spec` bundle of `devkit-spec` and its wave reader.
- Target Docs Blueprint: `PROP-wave-verification-tiers-target` (Living Spec targets for this plan and reconcile.md).
- Decision: `ADR-wave-check-tiers` refines `ADR-spec-worktree-orchestrator` (the combined-exit clause holds per tier);
  `ADR-execution-size-screening` stands. No architecture invariant changes: `docs/architecture/` restates that the
  orchestrator runs combined exits and records the wave (`ARCH-04-1-ecosystem-boundaries`,
  `ARCH-05-2-components`), which still holds per tier, so no ADR beyond `ADR-wave-check-tiers` is needed.
- No feature edge changes: the worker feature keeps reading the journal through
  `devkit_spec.features.entrypoints.repositories.bundle`.

## 2. Component Breakdown & Interface Contracts

### Planned Boundaries:

- **Journal reader** (`features/entrypoints/repositories/bundle.py`, owner of the persisted heading format):
  `_ATTEMPT` accepts `green|red|held`; `parse_wave_handoffs(text, waves)` raises `WaveGraphInvalidError`
  (`SPEC_WAVE_GRAPH_INVALID`, exit 1) for a `red` entry of the highest declared wave. `_GRAPH_FIELD` adds
  `Expected-Red`, so the field opts a checklist into wave validation. `WaveHandoff.status` gains the value `red`.
- **Graph validator** (`features/worker/services/wave_graph.py`): `_FIELD` adds `Expected-Red`; a task takes at most
  one direct-child `_Expected-Red: <one or more backticked test IDs> until T-NN_`; after the whole graph is read,
  `T-NN` must be a declared task of a strictly later wave. Malformed, duplicate or misdirected fields raise
  `WaveGraphInvalidError`. Persisted format owner: `CAP-DLV-spec-bundles` §4.6.
- **Recovery script** (`spec-orchestrate` `references/recovery.md`): `red` entries are release evidence like
  `green`; a repair stale-marks later `green` or `red` states; the final wave completes only on `green`.
- **Living Spec** (statement owners per `living-spec-writing`): `CAP-DLV-delivery-workflows` owns the release,
  red-handoff and resume rules; `CAP-DLV-spec-bundles` the task field, heading grammar and item 4;
  `CAP-DLV-proposal-planning` the `size` bands; `CAP-DLV-delivery-roles` the implementer write scope;
  `DESIGN-spec-wave-execution` the journal identity and two consumers; `OPS-spec-wave-recovery` the routing;
  `UC-drive-development-to-integration` extension 2a and scenario 34. `CAP-HARN-agent-guidance` restates the size
  estimate and follows (scope extension). Domain: `DOMAIN-delivery-relationships` owns task dependency edges (`_Depends-On:`); `_Expected-Red:` names the
  later task that clears a declared failing test, orders nothing and is no dependency edge, and its sole statement
  owner is `CAP-DLV-spec-bundles` §4.6, so the domain document is unaffected.
- **Bundle guidance**: `spec-orchestrate` waves steps 2, 3, 5, 6 and a closing step; `spec-tasks` "Opt-in waves";
  `spec-delegate` payload `implementer` row; `roles/implementer.md`; `development-worker.md.jinja` step 3;
  `worker-records.md` "Recording a wave attempt"; `backlog.md.jinja` size table and the size phrase of the `spec` skill's intake row (`skills/spec/SKILL.md.jinja`, backlog size text in the declared bundle scope); `templates/proposal.md` and
  `scaffold.py` size comments.
- **ADR reference repair**: `ADR-wave-check-tiers` cites the new rule IDs instead of section numbers and the old rule
  ID.

### Excluded Boundaries:

- Other `docs/decisions/` files, `docs/proposals/`, `docs/architecture/`, `uv.lock`, `.devkit/managed/`.
- Integration, Host acceptance, the batch test run and CI.

### Choices

- **Rule name**: "Green wave release" becomes **Tiered wave release** (new ID `tiered-wave-release`), since the
  rule no longer requires green at every wave; every citation of the old ID is rewritten. Reason: the name would
  misstate the contract.
- **Final-wave refusal in the reader**: the reader already receives the declared waves, so it refuses a final `red`
  without a new interface; both `devkit spec wave check` and the recovery script inherit the refusal.
- **Graph-only field**: `_Expected-Red:` joins `_GRAPH_FIELD` so an unvalidated note cannot silently pass in a
  sequential checklist.

## 3. Verification & Test Plan

| AC | Proof |
| --- | --- |
| AC-01, AC-02 | `packages/devkit-spec/tests/unit/features/entrypoints/test_wave_reader.py`, `packages/devkit-spec/tests/integration/features/worker/test_wave_check.py` |
| AC-03 | `packages/devkit-spec/tests/unit/features/worker/test_wave_graph.py` |
| AC-04 | `packages/devkit-spec/tests/integration/features/worker/test_wave_recovery.py` |
| AC-05, AC-06, AC-08 | `uv run devkit docs show <rule IDs>`, `uv run --frozen devkit rules check`, reconcile review |
| AC-07 | `packages/devkit-spec/tests/integration/bundles/spec/test_backlog_roles_guidance.py`, `packages/devkit-spec/tests/integration/features/proposals/test_advisory_size.py` |
| AC-09, AC-10 | `packages/devkit-spec/tests/integration/bundles/spec/test_wave_dispatch_guidance.py` |
| AC-11 | `packages/devkit-spec/tests/integration/bundles/spec/test_role_contracts.py`, `test_wave_dispatch_guidance.py` |
| AC-12 | `just lint-check`, `just check`, `uv run --frozen devkit sync --check`, `uv run --frozen devkit generated check`, `uv run --frozen devkit rules check --ci --base 5808bdec9`, `just test-affected --base 5808bdec9` |

`devkit-dist` does not change, so `just test-dist` is not required.
