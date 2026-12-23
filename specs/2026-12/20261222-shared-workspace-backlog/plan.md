---
id: PLAN-shared-workspace-backlog
spec: SPEC-shared-workspace-backlog
---
# Technical plan for `SPEC-shared-workspace-backlog`

## 1. Constitution & Invariant Review

`ADR-shared-request-ownership` narrows `ADR-roadmap-and-milestones-ledger`. The handoff base still
allows legacy unbound proposals, reads completed status for prerequisites and requires inline task
recovery. The comparison in the preserved pickup material holds. No new approval or selection rule.

## 2. Architecture Overview & Impact

Keep document classification in devkit-docs, separate from formal consumers and from the generic
workflow constraint in devkit-agt. In wave 1 the orchestrator registers the public document reader in
`.devkit/architecture.toml` and shared-backlog in
`packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/bundle.toml` for T-03.
The orchestrator registers any required existing-feature edges in wave 2. No Adaptive import of SDD.
Use the owners and maintenance matrix in `PROP-shared-workspace-backlog-target`, including the pickup
datasheet in `DESIGN-proposal-handoff` and request, attempt and feedback semantics in
`DOMAIN-delivery-relationships` and `DOMAIN-feedback-lifecycle`. The checkpoint reader checks
structure, so recovery stays in Host instructions and the handoff use case, outside operations guides.
Review identified a further impact on `DESIGN-document-graph-refresh`. Reserved workflow records
affect snapshot identity and decoding even when they add no document to the comparison.

## 3. Component & Interface Design

```text
queued proposal -> Host publication -> Adaptive spec -> returned attempt + new request
                                |                   -> completed outcome
                                +---> SDD proposal -> existing handoff
```

US-1 and US-2 use a shared docs instruction for the joined view, conditional pickup, preservation,
return and completion. These are Host procedures on existing commands, with no new UI.
US-3 extends proposal new with positional slug and --from-queue in place of creation payload.
Require --task-context and the normal binding checks, retaining the proposal output contract.
Use existing input errors for invalid adoption, and WORKFLOW_NOT_BINDABLE (2) for binding exclusions.
Shared reader in devkit_docs.features.documents.services.workspace distinguishes formal, neutral,
adaptive and invalid. Validate structure separately from prior binding and publication evidence.
The existing index and scheduling providers use this reader for history and prerequisite checks.

## 4. Storage & State Management

Use the four-field Adaptive anchor and explicit queued pair in the Planning decisions.
Neutral request and rationale are nonempty sections named Request and Rationale.
Store pickup.yaml beside the Adaptive anchor or in proposal materials, with proposal, aliases,
source, namespace, task, project, goal, rationale, links, priority, milestone and paths.
For a transferred Adaptive completion include outcome and verification (a workspace-relative file).
The Host compares the published source, maps paths, validates links and rechecks the observed tip.
Keep inline checkpoint facts and the prior commit as recovery data.

## 5. Error Handling & Edge Cases

Repair conflicts before changing ownership. Validate retained source, projected dependencies, aliases,
feedback and placement before publication. Preserve failed candidates as provisional.
Older clients upgrade before editing. Keep an unmarked legacy anchor on the existing route.

## 6. Verification & Test Plan

Tasks map each scenario to its tests. Compare the Planning baseline (summary and formal companion
requirements, completed-only readiness) to the mixed-tree fixture. Use local Git clones for real
publication conflicts, modeling Host decisions explicitly. Run rule tests after sync, lint, types,
affected unit and integration checks between waves, changed E2E tests and final `just test-affected`.
