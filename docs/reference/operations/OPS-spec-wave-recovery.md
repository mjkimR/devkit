---
id: OPS-spec-wave-recovery
title: "Recovering an interrupted spec wave"
status: active
summary: "Routes interrupted assignments, stale prerequisites and unexplained checkout changes to the orchestrator or the Host using committed and working-tree evidence."
related_capabilities: [CAP-DLV-delivery-workflows, CAP-DLV-spec-bundles]
related_designs: [DESIGN-spec-wave-execution]
related_usecases: [UC-drive-development-to-integration]
---

# [OPS-spec-wave-recovery] Recovering an interrupted spec wave

A checked task can still belong to a stale wave. Before dispatching dependent work after a restart, the
orchestrator needs the committed handoff history, the current checkout and the result of the combined exits.

## Routing

| Symptom or state | Discriminating evidence | Next useful owner |
| --- | --- | --- |
| A writer disappeared, or its wave failed a check | A leaf return is missing or a required exit failed or was skipped. Individual passing reports leave the combined state unverified. | The orchestrator quiesces writers, holds dependents and verifies an authorized in-scope retry under `CAP-DLV-delivery-workflows`. |
| A prerequisite was repaired | A newer `green` or `red` entry for an earlier wave follows a dependent's last `green` or `red` entry. A different wave can still have an unresolved hold. | The orchestrator rechecks the stale waves in order. A held wave needs a later `green` or `red` entry of its own. See `DESIGN-spec-wave-execution` for the worked restart. |
| A prerequisite is `red` | Its latest entry is `red` and item 4 lists the admitted expected failures not yet cleared. A failure outside that list is a failed check. | The orchestrator releases dependents with the expected-failure list under `CAP-DLV-delivery-workflows`. A failure outside the list routes as a failed check in the first row. |
| The apparent `green` or `red` entry cannot be established | The first-parent snapshots have an edited entry, a missing introduction or an unreadable parent. A heading that appears only inside a fence provides no introduction. | The orchestrator holds dependent work and follows the [committed-history procedure](../../../packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-orchestrate/references/recovery.md). |
| An unexplained edit survives quiescence | The index, working tree or untracked inventory includes a foreign path. Worker inspection reports `SPEC_WORKER_WORKTREE_DIRTY` on a dirty return. | The orchestrator preserves the path and reports the last committed HEAD, dirty paths and status of the problem envelope. The Host retains the checkout under `CAP-DLV-delivery-workflows`. |
| The committed range includes an outside path | The committed-range inspection reports `SPEC_WORKER_SCOPE_OUTSIDE`. Inspect rename endpoints and intervening commits even if the final net range appears clean. | The Host holds acceptance and owns disposition of the retained worktree. The [worker records procedure](../../../packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec/references/worker-records.md) describes the evidence for the blocked turn. |

For an unmatched observation, give the orchestrator the Unit path, last known HEAD and available check or
inspection output. A repair beyond the admitted task boundary goes to the Host for disposition before any edit.

## Normal-state observation

The checkout is clean, the inspected range is in scope and recorded problems are resolved. Every prerequisite
has a current `green` or `red` entry with a verified introducing commit. The wave's check tier passes on the repaired
combined tree, or fails only on admitted tests, and the `green` or `red` entry is committed with its source before
release. The final wave completes only on `green`. The Host verifies worker
acceptance under `CAP-DLV-delivery-workflows`.

## Update triggers

Recheck these routes when `devkit spec worker inspect` changes its dirty-tree or committed-scope results, or when
the handoff replay and release conditions in `CAP-DLV-delivery-workflows` change.
