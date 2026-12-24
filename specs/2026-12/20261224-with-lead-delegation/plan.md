---
id: PLAN-with-lead-delegation
spec: SPEC-with-lead-delegation
---

# Technical Plan: `SPEC-with-lead-delegation` Leads on request

## 1. Constitution & Invariant Review

- `ADR-adaptive-kernel-recast` decides that roles never delegate and that no role lead exists, restated in
  `CAP-DLV-adaptive-development#hub-only-collaboration` (MUST NOT). A new ADR, `ADR-leads-on-request`, supersedes that
  clause in part.
- `ADR-adaptive-trial-selection` decides that the Host coordinates trials directly. `ADR-leads-on-request` supersedes
  that clause for requested leads and keeps independent comparison.
- `ADR-active-orchestrate-delegation` rules out modes and argument syntax. A request for leads is plain words, like its
  request for broader delegation, so the decision holds.
- `ARCH-04-delivery-strategy` limits SDD chains to Host, activity worker and leaf. The stance states that a workflow's
  limit overrides a request for leads, so the limit holds.
- `CAP-DLV-adaptive-development#writer-isolation` holds: a lead owns one worktree and serializes its writers.
- `CAP-DLV-adaptive-kernel#scope-overlap` holds: the Host records a lead once and its subagents get no record.
- `CAP-DIST-agent-projections#role-file-assignment` limits `role-worker` to delegating independent work, which would
  stop a lead from delegating a part it then integrates. The rule and contract gain the lead case.

## 2. Architecture Overview & Impact

| Component | Change | AC |
| --- | --- | --- |
| `orchestration.md` and the copy in the `orchestrate` skill | New `Leads` section | AC-01 to AC-04 |
| `orchestrate` skill, Routing and Boundaries | Route a request for leads; compare a lead's batch as one writer | AC-01, AC-05 |
| `role-worker` contract | A lead splits, hands off and integrates its own task | AC-03 |
| `adaptive/roles/lead.md` | New kernel role file | AC-06, AC-07 |
| `KERNEL_ROLES` in `devkit_adaptive` | `lead` on `role-worker`, last | AC-06 |
| `adaptive-dev` skill, `delegation.md`, `current-context.md`, `competing-trials.md` and context document | Lead rules, stand-in for the Host, continuity | AC-02, AC-07, AC-08 |

- **Design**: `DESIGN-adaptive-extension-schema` lists the kernel role IDs and the values of `extends`; both gain `lead`.
- **Domain**: unaffected; no domain document names a kernel role. The glossary gains **Lead**.
- **Operations**: unaffected; no operator command or recovery step changes.
- **Architecture**: `ARCH-05-1-containers` and `ARCH-07-deployment` count the role files; the count becomes six.

## 3. Component & Interface Design

```text
Host
├─ lead A (role-worker) ─┬─ scout
│                        ├─ implementer
│                        └─ reviewer
└─ lead B (role-worker) ─┬─ scout
                         └─ implementer
```

## 5. Error Handling & Edge Cases

- **Role ID conflict**: a domain bundle that already defines a role `lead` gets `ADAPTIVE_EXTENSION_CONFLICT` after the
  upgrade. The existing fix text applies: rename the entry.
- **Limited nesting**: AC-04 applies.

## 6. Verification & Test Plan

- Guidance tests in `bundles/devkit-essential/tests/integration/bundles/essential/` and
  `packages/devkit-development/tests/integration/bundles/` pin each criterion.
- Extension unit, integration and e2e tests cover the sixth role.
- `uv run devkit sync --check`, `uv run devkit rules check`, lint, type checks and `just test-affected`.
- Whether an agent follows the guidance is not covered by these checks.
