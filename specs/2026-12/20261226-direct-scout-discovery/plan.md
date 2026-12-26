---
id: PLAN-direct-scout-discovery
spec: SPEC-direct-scout-discovery
---

# Technical Plan for `SPEC-direct-scout-discovery`

## 1. Constitution & Invariant Review

- AC-01. Read the user's decision in this task, `ADR-sdd-delegation-depth` §4 and `ADR-decision-context` §4.
  Record ADR-direct-scout-discovery first, keeping the earlier decisions accepted with reciprocal partial markers.
- AC-02. Read the user’s progressive disclosure decision in this task, `ADR-decision-discovery` §4 and `CAP-HARN-agent-guidance#discovery-by-effect`.
- AC-03. Read `CAP-HARN-agent-guidance#decisions-before-choices` and
  `CAP-HARN-agent-guidance#purpose-and-decisions-in-a-brief` against `ADR-decision-context` §4.
- AC-04. Read `ADR-sdd-delegation-depth` §4, `ADR-decision-context` §4, `CAP-DLV-proposal-planning#moonshot-brief`,
  `CAP-DLV-delivery-workflows` §3 and `CAP-DLV-delivery-roles#delegation-authority`.

## 2. Architecture Overview & Impact

US-1. Keep one exception in the shared decision guide and route callers through `spec-delegate`.
`CAP-HARN-agent-guidance` owns brief timing. `CAP-DLV-delivery-roles` owns direct dispatch and evidence.
Update both Intent records to separate discovery from general delegation. Check their adoption at the roles owner.
US-2. Link the Scout role to that owner and share the staged lookup with planners and reviewers.
Use exact paths and references first. Align standalone Intent, specification overlap and sync impact guidance.
The revised request excludes word and embedding queries, even for unlinked decisions. Broaden through paged
metadata only when the narrower route cannot establish coverage.
Use `packages/devkit-development/tests/integration/bundles/test_settled_decisions_lookup.py#_run` and
`packages/devkit-dist/tests/support/distsupport/guidance.py#assert_rule` for command and prose checks.
No new imports across features.

The architecture search for Scout and delegation found `ARCH-04-delivery-strategy` §5. Its depth,
writing leaf and lifecycle constraints stand. The existing Scout envelope, CLI and authority boundaries
remain, so no persisted design, domain identity or operational recovery changes.

## 6. Verification & Test Plan

- AC-01. Compare the Scout role source at 8400f834 (only harness via `docs list --file`)
  to head. Expect both owners and `docs choices --owner CAP-DLV-delivery-roles --text` to reach the new Basis.
  Check direct parallel requests, no required intermediary and the early brief in rendered guidance.
- AC-02. Exercise actual CLI commands in a fixture with a Korean question, source path, subject,
  partial replacement and an exception outside the first result. Check no free-text search or embedding load, bounded positive lookup and paged fallback.
- AC-03. Pin verified absence, stale and conflicting returns, caller checks, records and reuse in guidance tests.
- AC-04. Exercise existing effort, role, orchestration, decision and workflow tests. Verify the moonshot and
  Adaptive exceptions against their original rules. Run `uv run devkit sync --check`, `just lint-check`,
  `just check`, `just test-affected --base main`, selected E2E and CI rules.
