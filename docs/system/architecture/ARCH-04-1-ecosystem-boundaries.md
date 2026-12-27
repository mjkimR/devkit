---
id: ARCH-04-1-ecosystem-boundaries
title: Ecosystem Boundaries & Responsibilities
summary: "Package dependencies, shared delivery contracts and execution roles across devkit, devkit-docs, devkit-essential and devkit-development, including authority within a shared spec checkout and the sibling autohub repository as a pinned toolchain consumer."
status: active
created_at: 2026-10-21
---

# [ARCH-04-1-ecosystem-boundaries] Ecosystem Boundaries & Responsibilities

- **arc42**: §4 Solution Strategy (Sub-topic 1: Boundaries & Responsibilities)
- Master Strategy: `ARCH-04-delivery-strategy`. Containers: `ARCH-05-1-containers`.
- Living Spec: `CAP-DLV-delivery-workflows`, `CAP-HARN-agent-guidance`.

---

## 1. Package Dependency Architecture

The delivery ecosystem maintains strict unidirectional dependencies across foundation, harness, document and methodology layers; the sibling `autohub` repository consumes the toolchain from outside them:

```mermaid
flowchart BT
    DKC["devkit-core<br/>generic primitives"]
    DKD["devkit-dist<br/>distribution & CLI"]
    DKA["devkit-agt<br/>harness & workflows"]
    DKO["devkit-docs<br/>document system"]
    DKE["devkit-essential<br/>generic subagents & stance"]
    DKS["devkit-development<br/>SDD and Adaptive bundle"]
    AH["autohub<br/>sibling toolchain consumer"]
    PRJ[(Consumer Project<br/>.devkit/)]

    DKD --> DKC
    DKA --> DKD
    DKO -->|rules engine| DKA
    DKO -->|delegation content| DKE
    DKS -->|document model & rules| DKO
    DKS -->|bundle & extension points| DKA
    AH -.->|fixed runtime pins| DKS
    AH -.->|fixed runtime pins| DKA
    PRJ -->|installed via devkit sync| DKS
    PRJ -->|installed via devkit sync| DKA

    style DKC fill:none,stroke:#64748b,stroke-width:2px
    style DKD fill:none,stroke:#3b82f6,stroke-width:2px
    style DKA fill:none,stroke:#1d4ed8,stroke-width:2px
    style DKO fill:none,stroke:#16a34a,stroke-width:2px
    style DKE fill:none,stroke:#22c55e,stroke-width:2px
    style DKS fill:none,stroke:#15803d,stroke-width:2px
    style AH fill:none,stroke:#9ca3af,stroke-dasharray:2 4
```

1. **Unidirectional flow**: Lower packages MUST NOT import higher orchestrators (`RULE-architecture`,
   `.devkit/architecture.toml`). `devkit-core` MUST NOT depend on the harness (`RULE-architecture`). `devkit-dist`
   exposes the `devkit` executable and MUST NOT import `devkit-agt` (`RULE-architecture`). `devkit-agt` mounts the
   developer harness. `devkit-docs` owns the document system and MUST NOT
   import `devkit_spec` or `devkit_adaptive` (`RULE-architecture`). `devkit-development` packages Adaptive and SDD assets and hooks (`ADR-document-system`).
   The distribution layer (devkit-dist bundles) ships no development asset; the auto-selected `essential` bundle of
   the content-only `devkit-essential` wheel owns the generic development subagents and the orchestration stance,
   and devkit-docs requires it (`ADR-essential-delegation-package`).
2. **Runtime pinning**: The sibling `autohub` repository consumes fixed distribution wheel pins rather than ad-hoc
   repository checkouts and runs `devkit sync --locked`, `devkit run`, `devkit rules check` and `devkit.advisory`. It
   is a toolchain consumer only and runs no delivery activity (`ADR-retire-host-less-topology`).

---

## 2. Package Responsibilities

| Package | Core Responsibilities | Explicit Non-Goals |
| :--- | :--- | :--- |
| **`devkit-core`** | Filesystem/Git primitives, plugin dispatch, shared errors. | Application CLI commands, workflow logic. |
| **`devkit-dist`** | Distribution engine (`devkit sync`), projection management, bundle packaging, `devkit` CLI executable. | SDD concepts, delivery stages, commit gate evaluation. |
| **`devkit-agt`** | Workflow engine (`devkit workflow`), worktree lifecycle, commit gates, rules engine, scoped CLI integration (`CAP-INT-mcp-services`). | Methodology semantics (spec vs proposal, task classification, roadmap authoring). |
| **`devkit-docs`** | Document model (kinds, IDs, references, namespaces), document index, `devkit docs` lookup and search, document rule implementations, invariant documents with the command and the check for their models (the checker file stays with the project), the `devkit.docs.status_overlay`, `devkit.docs.active_work` and `devkit.docs.blockers` extension points and the `doc-writer` role. | SDD delivery process: proposals, spec lifecycle, workflows; the generic development subagents and the orchestration stance (`devkit-essential`). |
| **`devkit-essential`** | The auto-selected `essential` bundle: the generic `role-worker`, `scout`, `reviewer`, `implementer` and `moonshot` subagents, shared orchestration and moonshot guidance and the opt-in skills of its `skills` preset. The separate `moonshot` bundle supplies the explicit competition. The wheel is required by devkit-docs and devkit-catalog. | Runtime code and dependencies, document rules, always-loaded guidance. |
| **`devkit-development`** | Adaptive kernel and SDD workflows (`sdd-*`), planning and development skills, spec role files and spec-only subagents, proposal Planning, roadmap & backlog procedures, lifecycle rules, extension hooks (`attach_check`, `hygiene`, the `spec` status overlay), the `development` bundle with every rule asset. | Agent host execution, slot management. |
| **`autohub`** (sibling consumer) | Pins devkit wheels and runs `devkit sync --locked`, `devkit run`, `devkit rules check` and `devkit.advisory` in its own repository. | Delivery activities: Planning, Development, review or integration of devkit Units. |

---

## 3. Shared Data Contracts

The docs bundle supplies the shared backlog procedure and structural interpretation of proposal and spec
anchors. The Host verifies ownership against the published source. SDD guards its mutations and Adaptive
keeps task recovery in its checkpoint. Neither methodology owns the other’s lifecycle (`ADR-shared-request-ownership`).

| Contract | Owner | devkit-development Role |
| :--- | :--- | :--- |
| **Envelopes** (core: `worker`, `answer`, `resolution`, `review`, `reverify`; domain: `reconcile-check`, `challenger`, `scout`, `feedback`, `red`, `green`) | `devkit-agt` (engine & core kinds); `devkit-development` (domain kinds) | Defines review criteria, role contracts, and evidence schemas. |
| **Human Interaction Requests** (`gate:*`, `choose`) | `devkit-agt` | Declares gate locations and question formats. |
| **Branch Naming** (`plan-<slug>`, `dev-<slug>`) | `devkit-agt` | Enforces naming per activity; checks local/remote duplicates. |
| **Problem & Resolution** | `devkit-agt` | Records structured problems; halts execution on unresolvable blockers. |
| **Extension Hooks** (`attach_check`, `hygiene`, `post_finish`) | `devkit-agt` (contracts; `worktree-stale` hygiene provider); `devkit-docs` (`docs-adr-traces`, `docs-remarks` hygiene providers); `devkit-development` (`attach_check`, `post_finish`, and `spec-planned-rules`, `spec-rejected-proposals` hygiene providers) | Checks SDD completion readiness before integration; cleans up after `devkit worktree finish`; notes rejected proposals awaiting cleanup and capability rules whose planned or partial marker needs attention. |

---

## 4. Actors and Execution Roles

| Actor | Description | Allowed Actions | Restricted Actions |
| :--- | :--- | :--- | :--- |
| **Human** | Developer, project owner | Confirms intent, answers questions, approves gates. | Internal stage mechanics. |
| **Host** | Main agent of the user's session (local, remote or provider-hosted) | Drives Backlog, inline Planning, scheduling, worker/result validation and lifecycle decisions; delegates exact lifecycle execution in orchestrated mode. | Inferring approvals, forging worker envelopes. |
| **Git Operator** | Reusable lifecycle executor per conversation/repository | Executes exact current Host-authorized guarded CLI jobs and returns actual effects/blockers. | Production authoring, semantic conflict resolution, approval/publication grants, repository-wide locking. |
| **Planning Worker** | One-shot proposal planner | Drafts proposals, PADRs, records worker questions and answer envelopes; writes the proposal Unit, its rule drafts in `target-docs.md` included, and a new follow-up draft (`CAP-DLV-delivery-roles`). | Modifying files outside the proposal Unit, except restoring a capability file to its merge-base content (a decomposition return or the legacy migration turn), pushing/merging. |
| **Development Worker**| One-shot unit developer | Authors specs, implements code, updates Living Spec and reconcile, runs review subagents. | Broadening scope outside the Unit, weakening tests. |
| **Read-only support roles** | `scout`, `challenger`, `code-reviewer`, `reconcile-reviewer`, `ux-reviewer` as spec role files on the generic `scout` and `reviewer` subagents; `triage`, `decomposer` as spec subagents | Read-only inspection, criticism, code and document verification, walkthrough review of drafted screens, Backlog feedback grouping and draft split proposals; returns structured messages. | Writing envelope files to disk, modifying production code. |
| **Implementer** | Writing leaf in the activity checkout | Edits its assigned literal paths, runs permitted scoped read-only checks and returns actual changes and results. | Delegation, Git writes, shared tooling and Unit records. |

Each spec activity MUST have one orchestrator for its checkout and combined result. In `direct` mode the Host
owns the assignments. In `orchestrated` mode the activity worker owns them. The orchestrator admits disjoint
leaf scopes and tool outputs, verifies the union of actual changes, runs combined exits and records the wave.
When concurrent emulated-host leaf writes contribute, the orchestrator commissions an independent whole-spec
code review at every effort. Reconciliation follows the effort policy in `ARCH-04-delivery-strategy` §2.3.
The Host retains lifecycle and integration decisions in both modes (`ADR-spec-worktree-orchestrator`).
Role contracts and dispatch guidance are checked in `packages/devkit-development/tests/integration/bundles/spec/test_role_contracts.py`
and `packages/devkit-development/tests/integration/bundles/spec/test_wave_dispatch_guidance.py`.

The git-operator boundary is message-level and MUST preserve existing CLI guards
(`ADR-delivery-approval-and-lifecycle-authority`). On Codex its projection is emulated: explicit paths, current-job
authority, per-operation permission requests and Host effect verification substitute for native role/path
enforcement. Claude Code is native; Antigravity live continuation remains unverified. The bundle projection
checks are in `packages/devkit-development/tests/integration/bundles/spec/test_git_operator.py`; runtime compliance is
Review only.

### Role-to-Execution Actor Mapping

| Role | `direct` Mode | `orchestrated` Mode |
| :--- | :--- | :--- |
| **Backlog & Inline Planning** | Host | Host |
| **Proposal Planning** | Host | Planning Worker |
| **Development** | Host | Development Worker |
| **Read-only support roles** | Host delegates | Activity worker delegates |
| **Wave implementation** | Host assigns leaves directly | Development worker assigns leaves or executes serially when nesting is unavailable |
| **Verification & Integration** | Host | Host decisions/acceptance; git-operator guarded execution |

---

## 5. Responsibility Matrix

| Area | `devkit-agt` | `devkit-development` |
| :--- | :--- | :--- |
| **Flow Evaluation** | Stage exit checks and gate transitions | Methodology definitions, stage ordering, effort presets |
| **Workspace Isolation** | Worktree creation, cleanup, stale branch checks | Unit binding, scope registration, attach verification |
| **Delegation** | Envelope contracts and request parsing | Subagent role system prompts and handoff inputs |
| **Decision Handling** | Question and answer serialization | Question consolidation and rewrite procedures |
| **Integration** | Approved CLI Git effects and scoped cleanup | Methodology, proposal acceptance, Living Spec sync and cleanup hooks; Host guidance for source-runtime branch checks and fresh landed-runtime final checks |

---

## 6. Terminology Disambiguation

| Term | Exact Delivery Meaning | Distinguish From |
| :--- | :--- | :--- |
| **Workflow handoff** | Rebinding an existing Unit to the next workflow in `devkit workflow`. | Proposal handoff, worker handoff. |
| **Proposal handoff** | Replacing a proposal bundle with a spec bundle and promoting PADRs to ADRs. | Workflow handoff, worker handoff. |
| **Worker handoff** | Providing initial task payload and context to a delegated worker instance. | CLI handoff commands. |
| **Stage isolation** | Instruction to run a specific role in a fresh conversation context. | Git worktree directory isolation. |
| **Envelope** | Structured YAML file capturing findings, questions, or verification results. | Agent memory or session transcript. |

