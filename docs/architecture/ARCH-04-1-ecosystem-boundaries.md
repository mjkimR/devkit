---
id: ARCH-04-1-ecosystem-boundaries
title: Ecosystem Boundaries & Responsibilities
summary: "Package dependencies, shared delivery contracts and execution roles across devkit, devkit-docs, devkit-spec and autohub, including authority within a shared spec checkout."
status: active
created_at: 2026-10-21
---

# [ARCH-04-1-ecosystem-boundaries] Ecosystem Boundaries & Responsibilities

- **arc42**: §4 Solution Strategy (Sub-topic 1: Boundaries & Responsibilities)
- Master Strategy: `ARCH-04-delivery-strategy`. Containers: `ARCH-05-1-containers`.
- Living Spec: `CAP-DLV-delivery-workflows`, `CAP-HARN-agent-guidance`.

---

## 1. Package Dependency Architecture

The delivery ecosystem maintains strict unidirectional dependencies across foundation, harness, document, methodology, and cloud execution layers:

```mermaid
flowchart BT
    DKC["devkit-core<br/>generic primitives"]
    DKD["devkit-dist<br/>distribution & CLI"]
    DKA["devkit-agt<br/>harness & workflows"]
    DKM["devkit-mcp<br/>MCP transport & registration"]
    DKO["devkit-docs<br/>document system"]
    DKS["devkit-spec<br/>SDD methodology bundle"]
    AH["autohub<br/>cloud execution & ops"]
    PRJ[(Consumer Project<br/>.devkit/)]

    DKD --> DKC
    DKA --> DKD
    DKM -.->|transports| DKA
    DKO -->|rules engine| DKA
    DKS -->|document model & rules| DKO
    DKS -->|bundle & extension points| DKA
    AH -.->|fixed runtime pins| DKS
    AH -.->|fixed runtime pins| DKA
    PRJ -->|installed via devkit sync| DKS
    PRJ -->|installed via devkit sync| DKA

    style DKC fill:none,stroke:#64748b,stroke-width:2px
    style DKD fill:none,stroke:#3b82f6,stroke-width:2px
    style DKA fill:none,stroke:#1d4ed8,stroke-width:2px
    style DKM fill:none,stroke:#0284c7,stroke-width:2px
    style DKO fill:none,stroke:#16a34a,stroke-width:2px
    style DKS fill:none,stroke:#15803d,stroke-width:2px
    style AH fill:none,stroke:#9ca3af,stroke-dasharray:2 4
```

1. **Unidirectional flow**: Lower packages MUST NOT import higher orchestrators (`RULE-architecture`,
   `.devkit/architecture.toml`). `devkit-core` MUST NOT depend on the harness (`RULE-architecture`). `devkit-dist`
   exposes the `devkit` executable and MUST NOT import `devkit-agt` (`RULE-architecture`). `devkit-agt` mounts the
   developer harness; `devkit-mcp` exposes services over MCP. `devkit-docs` owns the document system and MUST NOT
   import `devkit-spec` (`RULE-architecture`). `devkit-spec` packages SDD assets and hooks (`ADR-document-system`).
   The distribution layer (devkit-dist bundles) ships no development asset; the `docs` bundle of devkit-docs owns
   the generic development subagents (`ADR-generic-subagents-in-docs-bundle`).
2. **Runtime pinning**: Cloud platforms (`autohub`) consume fixed distribution wheel pins, verifying contract receipts rather than running ad-hoc repository checkouts.

---

## 2. Package Responsibilities

| Package | Core Responsibilities | Explicit Non-Goals |
| :--- | :--- | :--- |
| **`devkit-core`** | Filesystem/Git primitives, plugin dispatch, shared errors. | Application CLI commands, workflow logic, MCP transports. |
| **`devkit-dist`** | Distribution engine (`devkit sync`), projection management, bundle packaging, `devkit` CLI executable. | SDD concepts, delivery stages, commit gate evaluation. |
| **`devkit-agt`** | Workflow engine (`devkit workflow`), worktree lifecycle, commit gates, rules engine, integration services (`CAP-INT-mcp-services`). | Methodology semantics (spec vs proposal, task classification, roadmap authoring). |
| **`devkit-mcp`** | Optional MCP transport, retained-runtime registration provider, host tool endpoint exposition. | Domain business logic, repository state mutations, direct CLI handlers. |
| **`devkit-docs`** | Document model (kinds, IDs, references, namespaces), document index, `devkit docs` lookup and search, document rule implementations, the `devkit.docs.status_overlay` and `devkit.docs.active_work` extension points, the generic development subagents and the `doc-writer` role. | SDD delivery process: proposals, spec lifecycle, workflows. |
| **`devkit-spec`** | SDD workflows (`sdd-*`), planning and development skills, spec role files and spec-only subagents, proposal Planning, roadmap & backlog procedures, lifecycle rules, extension hooks (`attach_check`, `hygiene`, the `spec` status overlay), the `spec` bundle with every rule asset. | Agent host execution, slot management, remote runner dispatch. |
| **`autohub`** | Cloud PR runner dispatch, conversational UI for questions and approvals, quota and admission control, PR merging. | File modifications requiring subjective judgement, workflow stage re-derivation. |

---

## 3. Shared Data Contracts

| Contract | Owner | devkit-spec Role | autohub Role |
| :--- | :--- | :--- | :--- |
| **Envelopes** (core: `worker`, `answer`, `resolution`, `review`, `reverify`; domain: `reconcile-check`, `challenger`, `scout`, `feedback`, `red`, `green`) | `devkit-agt` (engine & core kinds); `devkit-spec` (domain kinds) | Defines review criteria, role contracts, and evidence schemas. | Parses PR head envelopes to render question and approval cards. |
| **Human Interaction Requests** (`gate:*`, `choose`) | `devkit-agt` | Declares gate locations and question formats. | Renders interactive decision cards on PR dashboards. |
| **Branch Naming** (`plan-<slug>`, `dev-<slug>`) | `devkit-agt` | Enforces naming per activity; checks local/remote duplicates. | Reuses naming for runner checkouts and PRs; rejects duplicates. |
| **Problem & Resolution** | `devkit-agt` | Records structured problems; halts execution on unresolvable blockers. | Blocks merging when unresolvable problem envelopes exist. |
| **Extension Hooks** (`attach_check`, `hygiene`, `post_finish`) | `devkit-agt` (contracts); `devkit-spec` (providers) | Validates Unit-to-branch binding; flags stale rejected proposals. | Not invoked in cloud runner directly. |

---

## 4. Actors and Execution Roles

| Actor | Description | Allowed Actions | Restricted Actions |
| :--- | :--- | :--- | :--- |
| **Human** | Developer, project owner | Confirms intent, answers questions, approves gates. | Internal stage mechanics. |
| **Host** | Main agent in local session | Drives Backlog, inline Planning, scheduling, worker/result validation and lifecycle decisions; delegates exact lifecycle execution in local-orchestrated mode. | Inferring approvals, forging worker envelopes. |
| **Git Operator** | Reusable lifecycle executor per conversation/repository | Executes exact current Host-authorized guarded CLI jobs and returns actual effects/blockers. | Production authoring, semantic conflict resolution, approval/publication grants, repository-wide locking. |
| **Planning Worker** | One-shot proposal planner | Drafts proposals, PADRs, records worker questions and answer envelopes; writes the proposal Unit, its rule drafts in `target-docs.md` included, and a new follow-up draft (`CAP-DLV-delivery-roles`). | Modifying files outside the proposal Unit, except restoring a capability file to its merge-base content (a decomposition return or the legacy migration turn), pushing/merging. |
| **Development Worker**| One-shot unit developer | Authors specs, implements code, updates Living Spec and reconcile, runs review subagents. | Broadening scope outside the Unit, weakening tests. |
| **Read-only support roles** | `scout`, `challenger`, `code-reviewer`, `reconcile-reviewer`, `ux-reviewer` as spec role files on the generic `scout` and `reviewer` subagents; `triage`, `decomposer` as spec subagents | Read-only inspection, criticism, code and document verification, walkthrough review of drafted screens, Backlog feedback grouping and draft split proposals; returns structured messages. | Writing envelope files to disk, modifying production code. |
| **Implementer** | Writing leaf in the activity checkout | Edits its assigned literal paths, runs permitted scoped read-only checks and returns actual changes and results. | Delegation, Git writes, shared tooling and Unit records. |
| **Cloud Agent** | Remote runner agent | Mirrors worker execution inside cloud PR runs. | Handling local conversation prompts. |

Each spec activity MUST have one orchestrator for its checkout and combined result. In `direct` mode the Host
owns the assignments. In `local-orchestrated` mode the activity worker owns them. The orchestrator admits disjoint
leaf scopes and tool outputs, verifies the union of actual changes, runs combined exits and records the wave.
When concurrent emulated-host leaf writes contribute, the orchestrator commissions an independent whole-spec
code review at every effort. Reconciliation follows the effort policy in `ARCH-04-delivery-strategy` §2.3.
The Host retains lifecycle and integration decisions in both modes (`ADR-spec-worktree-orchestrator`).
Role contracts and dispatch guidance are checked in `packages/devkit-spec/tests/integration/bundles/spec/test_role_contracts.py`
and `packages/devkit-spec/tests/integration/bundles/spec/test_wave_dispatch_guidance.py`.

The git-operator boundary is message-level and MUST preserve existing CLI guards
(`ADR-delivery-approval-and-lifecycle-authority`). On Codex its projection is emulated: explicit paths, current-job
authority, per-operation permission requests and Host effect verification substitute for native role/path
enforcement. Claude Code is native; Antigravity live continuation remains unverified. The bundle projection
checks are in `packages/devkit-spec/tests/integration/bundles/spec/test_git_operator.py`; runtime compliance is
Review only.

### Role-to-Execution Actor Mapping

| Role | `direct` Mode | `local-orchestrated` Mode | `cloud-pr` Mode |
| :--- | :--- | :--- | :--- |
| **Backlog & Inline Planning** | Host | Host | — |
| **Proposal Planning** | Host | Planning Worker | Cloud Agent |
| **Development** | Host | Development Worker | Cloud Agent |
| **Read-only support roles** | Host delegates | Activity worker delegates | Cloud agent delegates |
| **Wave implementation** | Host assigns leaves directly | Development worker assigns leaves or executes serially when nesting is unavailable | — |
| **Verification & Integration** | Host | Host decisions/acceptance; git-operator guarded execution | autohub + Human / Local Host via the `devkit integration` CLI |

---

## 5. Responsibility Matrix

| Area | `devkit-agt` | `devkit-spec` | `autohub` |
| :--- | :--- | :--- | :--- |
| **Flow Evaluation** | Stage exit checks and gate transitions | Methodology definitions, stage ordering, effort presets | Cloud run lifecycle tracking |
| **Workspace Isolation** | Worktree creation, cleanup, stale branch checks | Unit binding, scope registration, attach verification | Ephemeral cloud runner checkouts |
| **Delegation** | Envelope contracts and request parsing | Subagent role system prompts and handoff inputs | Remote agent dispatch and admission |
| **Decision Handling** | Question and answer serialization | Question consolidation and rewrite procedures | Web UI cards and approval webhooks |
| **Integration** | Approved CLI Git effects and scoped cleanup | Methodology, proposal acceptance, Living Spec sync and cleanup hooks; Host guidance for source-runtime branch checks and fresh landed-runtime final checks | CI observation and PR merge |

---

## 6. Terminology Disambiguation

| Term | Exact Delivery Meaning | Distinguish From |
| :--- | :--- | :--- |
| **Workflow handoff** | Rebinding an existing Unit to the next workflow in `devkit workflow`. | Proposal handoff, worker handoff. |
| **Proposal handoff** | Replacing a proposal bundle with a spec bundle and promoting PADRs to ADRs. | Cloud runner dispatch. |
| **Worker handoff** | Providing initial task payload and context to a delegated worker instance. | CLI handoff commands. |
| **Stage isolation** | Instruction to run a specific role in a fresh conversation context. | Git worktree directory isolation. |
| **Envelope** | Structured YAML file capturing findings, questions, or verification results. | Agent memory or session transcript. |

