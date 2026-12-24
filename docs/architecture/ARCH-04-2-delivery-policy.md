---
id: ARCH-04-2-delivery-policy
title: Delivery Policy
summary: "Governance policy principles, three approval delegations after explicit task authorization, activity-level branch and worktree allocation, pull request rules and stale branch detection."
status: active
created_at: 2026-10-21
---

# [ARCH-04-2-delivery-policy] Delivery Policy

- **arc42**: §4 Solution Strategy (Sub-topic 2: Policy & Governance Invariants)
- Master Strategy: `ARCH-04-delivery-strategy`. Boundaries: `ARCH-04-1-ecosystem-boundaries`.
- Living Spec: `CAP-DLV-project-policy`, `CAP-WT-task-worktrees`, `CAP-INT-mcp-services`.

---

## 1. Policy Principles

1. **Minimize unnecessary interruptions**: Agents SHOULD resolve ambiguities using recommended options within agreed scope. Non-blocking
   improvements become feedback records. Execution MUST halt when agreed constraints cannot be met (`problem`
   envelope), and SHOULD NOT halt otherwise.
2. **Configuration models governance only**: Operational modes (`direct`, `orchestrated`) are transient session choices and MUST NOT be stored in `.devkit/config.toml`.
3. **Modes and effort levels do not lower policy**: High effort MUST NOT add human approvals to delegated workflows; low effort MUST NOT waive exit checks or reconcile verification.
4. **`session` depth creates no durable artifacts**: Verification relies on test execution and conversational reporting; a `session` task MUST NOT generate envelope or reconcile files, regardless of effort.
5. **Isolation policy values are `auto` or `required`**: Switches governing worktrees and pull requests (`[tool.spec] worktree` and `[worktree] pull_request`) MUST use `auto` or `required` levels; booleans are rejected (`SPEC_CONFIG_INVALID`, `WORKTREE_CONFIG_INVALID`). Approval gates use `ask` or `auto` (`[workflow.approvals]`), stage toggles use `on` or `off` (`[workflow.stages]`), and boolean flags are explicit (e.g. `[worktree] delete_branch = true`).

---

## 2. Configuration Keys

Policies are configured under `.devkit/config.toml` (`CAP-DLV-project-policy`):

| Key | Owning Package | Allowed Values (Default) | Governed Behavior |
| :--- | :--- | :--- | :--- |
| `[workflow.approvals] plan-accept` | `devkit-development` | `ask`, `auto` (`ask`) | Human acceptance vs policy-delegated direction acceptance. |
| `[workflow.approvals] proposal-handoff` | `devkit-development` | `ask`, `auto` (`ask`) | Human confirmation vs automated Development kickoff. |
| `[workflow.approvals] dev-integration` | `devkit-agt` | `ask`, `auto` (`ask`) | Human confirmation vs automated integration delegation. |
| `[workflow.stages]` | `devkit-agt` | stage: `"on"`, `"off"` | Disabling optional stages (e.g. `collect-feedback = "off"`). |
| `[worktree] pull_request` | `devkit-agt` | `auto`, `required` (`auto`) | Forcing integration exclusively through remote pull requests. |
| `[worktree] stale_after` | `devkit-agt` | `<N>d`, `<N>w` (`14d`) | Inactivity threshold for flagging abandoned activity branches. |
| `[tool.spec] worktree` | `devkit-development` | `auto`, `required` (`auto`) | Forcing separate worktrees in `direct` mode. |
| `[tool.spec] depth_escalation` | `devkit-development` | `auto`, `ask` (`auto`) | Autonomous vs human-prompted `planning-depth` escalation. |
| `[tool.spec.feedback]` | `devkit-development` | Table (`capture`, `coverage`, etc.) | Autonomous feedback capture scope and reminder behavior. |

---

## 3. Branch and Worktree Allocation

Worktree allocation applies to each independently scheduled activity. A supervised implementer MUST inherit the
activity checkout, including when its wave runs concurrently. Independent SDD specs use separate worktrees when
scheduled in parallel. Adaptive writers with disjoint scopes share one worktree (`ADR-adaptive-shared-worktree`), and so do the subagents
of one adaptive lead (`ADR-lead-shared-worktree`). The adaptive Host arranges separate worktrees where it judges that
sharing would disturb the work.
The spec dispatch guidance is checked in `packages/devkit-development/tests/integration/bundles/spec/test_wave_dispatch_guidance.py`.

The activity's mode and configuration determine whether its branch needs a dedicated worktree.

```mermaid
flowchart TD
    S([Activity branch required]) --> M{Execution Mode}
    M -->|orchestrated| Y1[Always dedicated worktree<br/>one per activity]:::req
    M -->|direct| P{"tool.spec.worktree"}
    P -->|required| Y2[Dedicated worktree]:::req
    P -->|auto| E{"Isolation needed?<br/>dirty checkout · parallel work · user request"}
    E -->|yes| Y3[Dedicated worktree]:::need
    E -->|no| CUR[Current checkout with branch switch]
    Y3 -.->|reason logged| FR[(Final report<br/>assumptions)]:::store

    classDef need fill:#dbeafe,stroke:#1d4ed8,color:#111
    classDef req fill:#fee2e2,stroke:#b91c1c,color:#111
    classDef store fill:#f5f5f4,stroke:#78716c,color:#111
```

- **Branch naming**: An activity branch MUST be named `plan-<slug>` for proposal Planning and `dev-<slug>` for development.
  `devkit worktree start` MUST reject reusing an existing branch without explicit `--existing-branch`.
- **Dedicated worktrees**: A dedicated worktree MUST be managed exclusively via `devkit worktree start <branch>` to ensure synchronized hook environments and unified tracking.

---

## 4. Pull Request Integration

The choice between local merge and remote pull request depends on deployment policy and environmental constraints:

```mermaid
flowchart TD
    S([Integration step]) --> B{"pull_request = required?"}
    B -->|yes| P2[Pull Request only<br/>local integration refused]:::req
    B -->|no · auto| C{"PR needed?<br/>branch protection · CI · external review"}
    C -->|yes| P3[Pull Request]:::need
    C -->|no| M["Local merge & cleanup<br/>integration CLI (no fetch or push)"]
    P2 & P3 --> W[Push & PR creation<br/>spec-integrate]

    classDef need fill:#dbeafe,stroke:#1d4ed8,color:#111
    classDef req fill:#fee2e2,stroke:#b91c1c,color:#111
```

- When `pull_request = "required"`, local integration (`devkit integration prepare|integrate --route local`) MUST fail closed with `WORKTREE_PR_POLICY`.
- The `devkit integration integrate` CLI MUST revalidate Git identities and retained approval policy after Host
  conversational approval. It MUST NOT evaluate source content through the premerge runtime. The Host checks the
  source branch with its runtime and runs final checks after synchronizing the landed runtime in fresh processes.
  Automatic authority MUST come only from the retained base's policy. Its `local` route MUST exclude
  fetch and push, and it triggers scoped cleanup (`CAP-INT-mcp-services`). It is the only local landing route: `devkit worktree finish --merge` refuses with `WORKTREE_MERGE_RETIRED`, and publishing
  the landed base is a separate Git effect under the Host's publication authority (`ADR-single-local-landing-route`).

---

## 5. Approval Delegation Matrix

| Gate | `ask` Policy | `auto` Policy | Hard Invariants |
| :--- | :--- | :--- | :--- |
| `plan-accept` | Explicit human acceptance | Direction accepted via policy delegation | Merge is an acceptance effect, not Development approval. |
| `proposal-handoff`| Human confirms starting Development | Autonomous handoff and Unit creation | Handoff MUST have an accepted proposal anchor. |
| `dev-integration`| Explicit user confirmation prompt | Autonomous integration upon passing checks | Review, verification, and reconcile MUST pass. |

The three decision boundaries correspond to `[workflow.approvals]` configuration. Unrecoverable failures enter the `exception` workflow stage (`exception: true`), which a human MUST recover explicitly. That stage MUST NOT be delegated or configured in approvals.

Policy delegation MUST be reported as `policy`, never as fabricated human consent. Revocation of auto authority MUST
immediately halt pending effects.

---

## 6. Stale Activity Branches

Abandoned task branches are detected during project hygiene sweeps (`devkit rules check -p hygiene`):
- **Eligibility**: Activity branches matching `plan-*` or `dev-*`.
- **Precondition**: `gh auth status` succeeds (skipped gracefully if unauthenticated).
- **Evaluation**: Emits a warning when the latest commit and the linked PR activity are both older than `[worktree] stale_after`.
- **Remediation**: Output presents actionable resume or discard commands (`devkit worktree finish <branch> --discard`). The sweep MUST NOT delete a branch automatically.

---

## 7. Audit and Evidence Locations

| Question | Authoritative Record Location |
| :--- | :--- |
| **Is work active?** | Presence of active `plan-<slug>` or `dev-<slug>` Git branches. |
| **Who executed the turn?** | The worker envelope (`envelopes/worker-NN.yaml`) authored by the acting agent. |
| **Is work blocked?** | Unresolved `problem` field in any worker envelope of the unit without a matching `resolution`. |
| **Why was worktree or PR used under `auto`?** | Assumptions section of the final change report. |
| **What `activity-effort` was applied?** | Recorded in the worker envelope `activity_effort` field (authoritative runtime evidence). |
