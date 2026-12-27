---
id: PLAN-shared-moonshot
spec: SPEC-shared-moonshot
---

# Technical Plan: `SPEC-shared-moonshot` Shared moonshot exploration and explicit skill

## 1. Constitution & Invariant Review

No conflict. Read `ADR-brief-only-moonshot-subagent` §4 and `CAP-DIST-agent-projections#moonshot-subagent` for AC-01,
global/intent/essential-skill-invocation §Priority and the user's explicit entry request for AC-02,
and global/intent/bundle-placement §Priority, `ADR-essential-delegation-package` §4 and
`CAP-DLV-proposal-planning#moonshot-brief` for AC-03.

## 2. Architecture Overview & Impact

Keep the zero-dependency wheel. Asset IDs are unique per bundle and the existing role key is in use.
Register an optional sibling bundle to keep both public names. Use existing load_bundle and sync_project in projection tests.
Update `ARCH-05-2-components` and the inventory in `CAP-DIST-essential-bundle`.
No new storage, domain states or operational recovery paths arise from prompt content and ordinary asset selection.
No separate design, domain or operations document is needed.

## 3. Component & Interface Design

`/moonshot [task] → shared caller guidance → moonshot → separate evidence check`

Deploy `moonshot.md` in the default essential preset and check its standalone copy for equality.
Existing callers retain their own budgets. Assume two conventional hypotheses and one radical design for up to two rounds on explicit use.
Keep the designer advisory, with execution assigned separately under available permissions.

## 5. Error Handling & Edge Cases

Preserve an unverified idea as a hypothesis. Disclose unavailable roles or isolation and never infer write authority.

## 6. Verification & Test Plan

AC-01 uses the subagent tests and review of leaked anchors. AC-02 uses opt-in projection tests and review of stopping
and winner selection. AC-03 uses parity, default selection and caller tests.
Run `just lint-check`, `just check`, `just test-affected` and the essential integration tests on the combined change.
