---
id: PROP-planning-scouts-target
title: Target Living Spec Structure for PROP-planning-scouts
status: draft
proposal: PROP-planning-scouts
created_at: 2026-12-26
targets:
  - file: docs/behavior/capabilities/delivery/CAP-DLV-proposal-planning.md
---

# [Blueprint] PROP-planning-scouts — Delegate decision discovery during Planning

## 1. Capability rule drafts

### `CAP-DLV-proposal-planning`

Apply these additions only after the matched trial passes. Add the Planning reference and Scout role
below to the capability's entrypoints. The scope is decision discovery in SDD proposal Planning.

1. **Decision lookup brief**: WHEN delegating decision discovery after the lookup in
   `CAP-HARN-agent-guidance#decisions-before-choices`, the runner SHOULD give each read-only Scout
   one question bounded by entry, affected work and evidence needed.
2. **Counterexample**: WHEN testing a general mandate, the runner SHOULD ask which permitted case it would prevent.
3. **Scout evidence**: WHEN reporting a decision, the Scout MUST identify the source clause, scope,
   consequence, exceptions and unchecked areas in the existing return fields.
4. **Verification before reliance**: WHEN a finding could change direction, the Host MUST verify
   the original clause against the combined effect of the edits before relying on it.
5. **Unresolved evidence**: IF missing or conflicting evidence could change a choice, THEN the runner MUST
   leave that choice open until resolved.
6. **Planning only**: WHEN Planning ends, the runner MUST leave Development independent of live discovery agents.
7. **Lexical discovery**: WHEN searching for governing decisions during this Scout procedure, the caller and Scout
   MUST use only lexical lookup, including after a miss (`devkit docs search --mode lexical` or text search).

## 2. Guidance and verification

Under `packages/devkit-development/src/devkit_spec/bundles/development/bundle/`, put the dispatch example
and reconciliation procedure in `skills/spec/references/planning.md`. Put the decision evidence example in
`roles/scout.md`.
For Planning decision discovery, override the role's default search command with
`uv run devkit docs search --mode lexical` and require `mode=lexical` on every search and retry.
Put that same instruction in the dispatch example. Test both examples with the search extra installed.
Discard a result from another mode and repeat the affected lookup with lexical search. Keep the caller responsible for recording envelopes. Use `evidence` for source and clause,
`issue` and `failure_condition` for scope, effect and exceptions, and `unverified_areas` for gaps.
Check the ordinary lookup and brief against `context/settled-decisions.md` without changing it.
Keep `CAP-HARN-agent-guidance` intact.

Extend guidance checks under `packages/devkit-development/tests/integration/bundles/spec/`.
Exercise the worked examples and confirm the following limits against source and independent review.

- Keep `CAP-DLV-delivery-workflows#activity-effort-sets-the-review-never-the-floor`. At low effort use
  questions only. At medium use Scouts when evidence is needed and one challenger pass. At high include
  incoming references for each affected capability, invariant document and ADR, and the required reviews.
- Under `CAP-DLV-delivery-roles`, test parallel sibling returns before challenge, direct Host dispatch
  when permitted without nesting, and `needs_input` when required isolation is unavailable.
- Keep `CAP-HARN-agent-guidance#explicit-orchestration-unchanged` and
  `CAP-DIST-essential-bundle#leads-on-request`. Delegate longer lookups under explicit `/orchestrate`.
  Keep `CAP-DLV-proposal-planning#moonshot-brief` and `ADR-adaptive-host-discretion` §4 intact.

## 3. Other responsibilities

| Responsibility | Existing owner and check |
| --- | --- |
| Design | Compare `roles/scout.md` against `CAP-DLV-workflow-envelopes`. The example uses existing fields, so no schema, consumer or persisted identity changes. |
| Domain | `CAP-DLV-delivery-roles` already assigns evidence to Scouts and decisions to the Host. Check the worker and direct routes. No role, lifecycle state or request ownership changes under `INV-request-ownership`. |
| Operations | Check a blocked lookup and a stale head against `roles/scout.md` and `skills/spec-delegate/SKILL.md`. Existing status and retry handling still apply. No recovery route changes. |
| Architecture | `ARCH-04-1-ecosystem-boundaries` and `ARCH-04-delivery-strategy` keep read-only roles and the nesting limit. Confirm the diff stays in the development bundle, its tests and documentation. `ARCH-05-1-containers` and `ARCH-05-2-components` retain generic agents in the essential bundle. |
| User interaction | The existing Planning review and gates receive the same records. No screen, use case or approval action changes. |
