---
id: ARCH-04-delivery-strategy
title: Delivery Strategy
summary: "The Backlog, Planning and Development lifecycle assigns decision authority, review effort and delegation depth across execution modes, including concurrent work within one spec."
status: active
created_at: 2026-10-21
---

# [ARCH-04-delivery-strategy] Delivery Strategy

- **arc42**: §4 Solution Strategy
- Boundaries: `ARCH-04-1-ecosystem-boundaries`. Policy: `ARCH-04-2-delivery-policy`.
- Living Spec: `CAP-DLV-delivery-workflows`, `CAP-DLV-project-policy`. Use cases: `UC-route-development-intent`, `UC-drive-development-to-integration`.

---

## 1. Delivery Lifecycle

A deferred request waits without a task until one of the approaches takes it; `INV-request-ownership` owns how. The stages
below apply to SDD (`ADR-shared-request-ownership`).

Every software change in `devkit` traverses three high-level activities: **Backlog → Planning → Development**.

```mermaid
flowchart LR
    subgraph BL["Backlog — direct mode"]
        direction TB
        B1([Intake Request]):::human --> B2[Classify axes & manage drafts / milestones]:::host
    end
    subgraph PL["Planning"]
        direction TB
        PI[Inline Planning<br/>intent agreement<br/>direct mode]:::host
        PP[Proposal Planning<br/>draft → reviewing → accepted<br/>direct · orchestrated]:::host
    end
    subgraph DV["Development — direct · orchestrated"]
        direction TB
        D1[(Agreed Intent Unit)]:::store --> D2[Workflow progression<br/>develop, review, verify<br/>spec Unit includes reconcile]:::host
        D2 --> D3([dev-integration]):::human
        D3 --> D4[(Merge & cleanup)]:::store
    end
    B2 -->|session / start now| PI
    B2 -->|spec / start now| PI
    B2 -->|formal proposal| PP
    PI -->|spec new / record intent| D1
    PI -->|session / no Unit| D2
    PP -->|handoff / carried approvals| D1
    D2 -.->|blocker / close & draft| B2

    classDef human fill:#fde68a,stroke:#b45309,color:#111
    classDef host fill:#bfdbfe,stroke:#1d4ed8,color:#111
    classDef store fill:#f5f5f4,stroke:#78716c,color:#111
```

| Activity | Input | Output | Applicable Modes | Key Decisions |
| :--- | :--- | :--- | :--- | :--- |
| **Backlog** | User requests, open feedback | Neutral requests, tentative classification, formal draft proposals, milestone anchors | `direct` | Classification confirmation, draft intake |
| **Planning** | Classified request | Agreed intent in conversation (`session`), spec Unit (`spec`), or accepted proposal (`proposal`) | Inline: `direct`<br/>Proposal: `direct`, `orchestrated` | `plan-accept` (proposal) |
| **Development** | Agreed intent (Unit or session agreement) | Verified changes, reports, Living Spec & reconcile updates | `direct`, `orchestrated` | `proposal-handoff`, `dev-integration` |

At the start of proposal Planning and before framing a new or reopened design in direct specification
or Development, the direction setter reads project Steering (`CAP-HARN-agent-guidance#sdd-design-reading`).
The same activities, decision makers and approval boundaries apply.

Development MUST start from agreed intent. Unit-bearing paths MUST evaluate stage exit conditions with `devkit workflow next`; `session` tasks complete within conversation context without durable envelopes or reconcile files.

---

## 2. Classification Axes

Tasks are classified across three orthogonal axes:

```mermaid
flowchart LR
    subgraph CLS["Task Classification — determined in Backlog"]
        direction TB
        K[task-kind<br/>feature · bugfix]:::host
        D[planning-depth<br/>session · spec · proposal]:::host
        K --> D
    end
    subgraph RUN["Activity Execution — chosen per activity"]
        direction TB
        M[Execution Mode<br/>direct · orchestrated]:::host
        E[activity-effort<br/>low · medium · high]:::host
    end
    subgraph POL["Policy — .devkit/config.toml"]
        direction TB
        P1[(worktree.pull_request<br/>auto · required)]:::store
        P2[(workflow.approvals<br/>ask · auto)]:::store
        P3[(tool.spec.worktree<br/>auto · required)]:::store
    end
    CLS -->|per activity| RUN
    POL -.->|applies across combinations| CLS
    POL -.->|effort does not lower policy| RUN

    classDef host fill:#bfdbfe,stroke:#1d4ed8,color:#111
    classDef store fill:#f5f5f4,stroke:#78716c,color:#111
```

### 2.1 `task-kind`
- `feature` (default): New behavior or intentional modifications to existing capabilities.
- `bugfix`: Defect violating an agreed contract. A `bugfix` MUST carry characterization (current, expected, preserved behavior) and reproduction evidence (Red → Green).

### 2.2 `planning-depth`
- `session`: No contract change, and no Living Spec change beyond the exceptions of `CAP-DLV-delivery-workflows#a-session-has-no-unit-and-no-artifacts`; fully verifiable within one session without a Unit or envelopes.
- `spec`: Contract changes with an already clear direction; bound to a spec Unit via inline Planning.
- `proposal`: Uncertain direction requiring multi-option exploration, spikes, or architectural PADRs.

| Depth × Kind | `feature` | `bugfix` |
| :--- | :--- | :--- |
| **`session`** | `sdd-session-feature` | `sdd-session-bugfix` |
| **`spec`** | `sdd-spec-feature` | `sdd-spec-bugfix` |
| **`proposal`** | `sdd-proposal` → `sdd-spec-feature` | `sdd-proposal` → `sdd-spec-bugfix` |

A behavior-preserving change across several areas, including a work item agreed in the decision round of the
`kit-code-sweep` skill (`CAP-DLV-maintenance-sweep`), is classified like any other change when the caller routes it
through delivery, normally at `spec` depth with waves (`ADR-remove-overall-refactor`).

```mermaid
flowchart LR
    S["session<br/>in-memory / conversation"]:::host -->|contract or doc changes discovered| SP["spec<br/>spec Unit on dev-slug"]:::host
    SP -->|direction unclear / architectural tradeoffs| P["proposal<br/>proposal Unit on plan-slug"]:::host
    S -->|direction unclear / architectural tradeoffs| P
    P -->|accepted & handed off| SP

    classDef host fill:#bfdbfe,stroke:#1d4ed8,color:#111
```

Depth MAY escalate during Development (`session → spec`) when contract or documentation changes are discovered. Depth MUST NOT be lowered, with the sole exception of session reclassification of unreviewed draft proposals at pickup (`ADR-delivery-classification`).

### 2.3 `activity-effort`
Determines the thoroughness of inspection and review per activity (`low`, `medium`, `high`, default `medium`):
- `low`: If concurrent leaf edits on an emulated host contribute to the spec, an independent `code-reviewer` MUST review the whole spec against the actual change range. Otherwise, the working actor self-reviews the code. In both cases the working actor verifies reconciliation.
- `medium`: An initial `code-reviewer` subagent MUST run. Self-verification MAY replace `reconcile-reviewer` only when contracts and diff coverage are provably unambiguous.
- `high`: Bounded re-review loop (`ADR-review-loop`) reviewing whole batches, stopping when rounds find no issues or only minor fixes. An independent `reconcile-reviewer` MUST run.

`ADR-spec-worktree-orchestrator` assigns the independent whole-spec code review at every effort when concurrent emulated-host edits contribute. The effort contract is checked in `packages/devkit-development/tests/integration/bundles/spec/test_effort_procedure.py`.

---

## 3. Unit Model and Boundaries

A **Unit** is an isolated directory containing an anchor file bound to a delivery workflow:
- **Proposal Unit**: `docs/work/proposals/PROP-<slug>/` anchored by `proposal.md` bound to `sdd-proposal`.
- **Spec Unit**: `specs/<YYYY-MM>/<YYYYMMDD>-<slug>/` anchored by `spec.md` bound to `sdd-spec-<task-kind>`.

```mermaid
flowchart LR
    subgraph BASE["Base Branch"]
        direction TB
        P0[(proposal Unit<br/>draft)]:::store
        P2[(proposal Unit<br/>accepted)]:::store
        S2[(spec Unit<br/>completed history)]:::store
    end
    subgraph PLAN["plan-slug Branch"]
        P1[(proposal Unit<br/>reviewing)]:::store
    end
    subgraph DEV["dev-slug Branch"]
        S1[(spec Unit<br/>proposal deleted on handoff)]:::store
    end
    P0 -->|Start Planning| P1
    P1 -->|Accept & merge| P2
    P2 -->|Start Development<br/>handoff = replace unit| S1
    S1 -->|dev-integration & merge<br/>reconciled to base| S2

    classDef store fill:#f5f5f4,stroke:#78716c,color:#111
```

A slug identifies the line of work across activities, while each activity runs in its respective Unit and branch. Units MUST NOT nest; `session` tasks operate without a Unit.

---

## 4. Decision Boundaries and Gates

The three decision boundaries represent explicit authorization boundaries in `[workflow.approvals]`:

| Gate | Scope | Authority & Delegation |
| :--- | :--- | :--- |
| `plan-accept` | Accepts proposal direction and merges Planning branch | Defaults to `ask`; supports policy delegation (`auto`). Supports direct acceptance in Backlog. |
| `proposal-handoff`| Authorizes starting Development and Unit transition | Defaults to `ask`; supports policy delegation (`auto`). Schedulable independently of `plan-accept`. |
| `dev-integration` | Authorizes merging verified Development changes | Evaluated by `approvals.dev-integration` (`ask` or `auto`). Requires passing verification and reconcile. |

Unrecoverable failures (retry caps, tool crashes, semantic conflicts) transition to the `exception` workflow stage (`exception: true`). Unlike decision gates, `exception` is a workflow stage that a human MUST handle explicitly. It MUST NOT be delegated or configured in `[workflow.approvals]`.

---

## 5. Core Architectural Principles

1. **State lives in branches**: Workers are one-shot entities; incoming workers MUST resume execution only from committed branch state, Unit files, and envelopes.
2. **The working actor records its own evidence.** An implementer MAY edit files within its assigned paths. Read-only roles return findings to the invoking actor, and a reviewer MAY write throwaway probe tests under its ignored probe path. The activity orchestrator owns shared Unit records, the index, combined checks and wave commits.
3. **Autonomous progression within agreed boundaries**: Actors SHOULD proceed on recommended choices within agreed intent, and non-blocking improvements SHOULD become feedback. Agreement breaches MUST halt as structured problems.
4. **Nested execution.** SDD Planning and Development MUST NOT impose a fixed delegation depth
   (`ADR-sdd-delegation-depth`). Host → activity worker → leaf is one example.
   A writing leaf MUST neither delegate nor write to Git.
   When nested leaf invocation is unavailable, the Host may delegate directly or the activity worker may implement the tasks serially.
   The Host retains lifecycle decisions.
   `CAP-DLV-delivery-roles#delegation-authority` defines role authority.
   `packages/devkit-development/tests/integration/bundles/spec/test_wave_dispatch_guidance.py` checks the dispatch guidance.

