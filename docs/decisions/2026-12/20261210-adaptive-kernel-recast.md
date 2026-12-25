---
id: ADR-adaptive-kernel-recast
title: Recast adaptive-dev as an orchestration kernel
summary: For record-free delivery that domain bundles build on, we keep the adaptive-dev approach and recast its bundle as a kernel with ledger-free boundary, plan and context commands, removing the assignment ledger and unused roles, to give one owner of orchestration, accepting a breaking upgrade.
proposal: SPEC-adaptive-orchestration-kernel
supersedes: [ADR-adaptive-assignment-commands, ADR-adaptive-assignment-ledger-storage, ADR-skill-local-swarm-roles, ADR-adaptive-development-and-research, ADR-cli-leaf-pruning, ADR-adaptive-requires-document-system, ADR-coordinator-led-adaptive-delegation, ADR-adaptive-dev-distribution]
status: accepted
created_at: 2026-12-10
---

# [ADR-adaptive-kernel-recast] Recast adaptive-dev as an orchestration kernel

Superseded in part by `ADR-paired-development-installation`: the kernel bundle identity, preset contents, separate pointer and prohibition of subagents in the entire preset. The Adaptive component still contributes no subagent.

Superseded in part by `ADR-leads-on-request`: the clause "Roles never delegate, never address one another and return only to the Host; no role lead, parent chain or child budget exists" for a lead the user asks for and its subagents only.

Superseded in part by `ADR-adaptive-host-discretion`: the clause "Roles never delegate, never address one another and return only to the Host; no role lead, parent chain or child budget exists" and the reviewer check in "Governing documents stay named in each brief and are checked by the reviewer and the Host, not by a command", and "stays Host-authored" for `.devkit/adaptive-dev.md` as a fixed limit, only.

## 1. Context & Problem Statement

The only adaptive-development consumer installs no `adaptive-dev` asset and runs its delivery on a domain bundle
(g-producer) that re-implemented a dispatch boundary, a write-path audit, a resume-record check, tiered checks and
five neutral role contracts. Meanwhile devkit ships an assignment ledger (937 source LOC), six subagents, five
skill-local overlays, an import skill and a template that no reviewed repository uses. Two owners now hold one
dispatch-boundary rule, and every new domain bundle would re-implement it again. The user accepts breaking changes for
this pilot-only approach and ruled that g-producer is rebuilt on whatever devkit ships.

## 2. Decision Drivers

- One owner per orchestration rule (dispatch boundary, tiers, current context) across devkit and domain bundles.
- Nothing ships that no consumer uses.
- Hub-only collaboration: the Host mediates every exchange between roles.
- Record-free delivery: no tracked per-change record, no shared ledger.
- Recurring cost of every domain bundle against the one-time cost of the recast.

## 3. Considered Options

- Keep today's bundle and trim unused assets: cheap, but leaves no shared boundary or tier owner and keeps g-producer
  forked.
- Reduce adaptive-dev to the approach value and delete bundle and CLI: smallest, but every domain bundle owns
  orchestration alone (g-producer already did once).
- Recast the bundle as a kernel with ledger-free commands and an extension model (selected).
- Kernel use for record-free SDD session-depth orchestration: declined by the user; `/adaptive-dev` stays
  adaptive-dev-only, and SDD adoption of the approach-independent kernel commands is a later proposal.

## 4. Decision Outcome

Chosen: the kernel recast, because it gives orchestration one owner and removes what no consumer uses.

- The approach value `adaptive-dev` stays; the `adaptive-dev` bundle becomes the orchestration kernel and its `core`
  preset deploys the entry skill, its references, the kernel role overlays, the current-context template and the
  pointer, and no subagent. → `CAP-DLV-adaptive-development#kernel-selection` (MUST).
- Kernel roles are overlays (`planner`, `implementer`, `reviewer`, `documenter`, `clarifier`) named as the role file
  of the docs bundle's generic subagents; each narrows the assignment.
  → `CAP-DLV-adaptive-development#kernel-roles` (MUST).
- Roles never delegate, never address one another and return only to the Host; no role lead, parent chain or child
  budget exists.
- The assignment ledger, its event log, lock, close state and governing-ID validation are removed; its scope services
  are trimmed into the ledger-free `devkit adaptive boundary` group, whose per-task records under the common Git
  directory hold scope and commit authority and are no ledger.
  → `CAP-DLV-adaptive-kernel#boundary-snapshot` (MUST).
- Governing documents stay named in each brief and are checked by the reviewer and the Host, not by a command.
  → `CAP-DLV-adaptive-development#governing-documents` (MUST).
- The command group stays `devkit adaptive`. → `CAP-DLV-adaptive-development#one-name` (MUST).
- `.devkit/adaptive-dev.md` stays Host-authored; `devkit adaptive context check` reads it and no command writes it.
  → `CAP-DLV-adaptive-development#current-context-record` (MUST).
- The swarm archetypes, the product-support roles, the architect, builder and qa-tester overlays and the `agents`
  preset are removed.
- The `adaptive-import` skill, the `agent-asset-conversion` playbook and the `import` preset are deleted; the bundle
  ships only the `core` preset.
- `/adaptive-dev` stays the entry of the `adaptive-dev` approach only; it runs no SDD work.
  → `CAP-DLV-adaptive-development#inactive-entry` (MUST).

Supersedes in part `ADR-adaptive-assignment-commands`: every decision clause, the assignment command group, its verbs, its recording and verification steps and its callers; the `devkit adaptive` group name is restated above.

Supersedes in part `ADR-adaptive-assignment-ledger-storage`: every decision clause, the ledger file, its events, lock and fragment handling, and the statement that no command reads `.devkit/adaptive-dev.md`.

Supersedes in part `ADR-skill-local-swarm-roles`: every decision clause, the public swarm archetypes, the `agents` preset, role leads and the session-wide child budget; narrowing overlays are restated above.

Supersedes in part `ADR-adaptive-development-and-research`: the Adaptive-dev bundle clauses "three optional support contracts" and "The bundle keeps `/adaptive-dev`, `product-clarifier`, `product-researcher`, `usage-reviewer`, the pointer and the current-context template", and the Deep research clause on the scope of `product-researcher`, only; the approach, current-context ownership, SDD adoption, materials and deep-research decisions remain in force.

Supersedes in part `ADR-cli-leaf-pruning`: the `devkit adaptive assignment show` removal and the `assignment return` fold into `assignment verify --status` clauses only.

Supersedes in part `ADR-adaptive-requires-document-system`: the clause "Recording an assignment validates its governing documents" only.

Supersedes in part `ADR-coordinator-led-adaptive-delegation`: the clause "Assignment recording permits deeper parent chains and excludes their ancestors from overlap checks" only; the coordinator-led delegation clause remains in force.

Supersedes in part `ADR-adaptive-dev-distribution`: the clause "the presets `core`, `agents` and `import` and every asset ID are unchanged" only; the bundle name and the distribution remain.

## 5. Consequences

- Positive: one dispatch-boundary owner; the ledger's event log, lock and close state go; the consumer rebuild drops two
  scripts and five subagents.
- Negative: a breaking upgrade for any project selecting `adaptive-dev:agents` or calling
  `devkit adaptive assignment`; none was found.
- Follow-up: g-foundation rebuilds g-producer on the kernel (trigger: the devkit release that ships it).

## 6. Confirmation

`packages/devkit-adaptive/tests/integration/bundles/test_adaptive_dev.py` pins the `core` asset set; the installed
consumer e2e test runs every kernel command group against the fixture domain bundle; restating rules as traced above.
