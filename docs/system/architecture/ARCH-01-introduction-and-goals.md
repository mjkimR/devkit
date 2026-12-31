---
id: ARCH-01-introduction-and-goals
title: Introduction & Goals
summary: "Mission, goals, quality requirements, and agent-first design philosophy of devkit."
status: active
created_at: 2026-10-17
---

# [ARCH-01-introduction-and-goals] Introduction and Goals

- **arc42**: §1 Introduction and Goals
- Building blocks: `ARCH-05-1-containers`, `ARCH-05-2-components`. Cross-cutting: `ARCH-08-cross-cutting`.

---

## 1. Mission

devkit provides a **development harness** for teams working with AI coding agents across
**agent hosts** such as Codex, Claude Code and Antigravity. It coordinates development tasks and
verifies repository changes. The host provides the **agent runtime** that calls the model,
executes requested tools and manages conversation history and compaction.
For example, `devkit dispatch` can request a session continuation and collect the result
(`CAP-DLV-agent-dispatch` §1). The host controls each model turn within that session.
See [Agent runtime ownership](../../direction/intents/distribution/agent-runtime-ownership.md)
for the design choice and when to revisit it.

One release inventory selects two Python distributions with exact pins to their actual versions.
`devkit-dist` ships the shared foundation, asset distribution, host hooks, search and the `devkit`
executable. Repositories that only deploy agent assets can install it alone.
`devkit-agt` depends on `devkit-dist` and adds rules, workflows, gates, worktrees, generated files,
integration and compact output under the same executable.

Repositories that report advisories from their own code can use the separately published
`devkit-advisory` library (`devkit.advisory`), which depends only on the standard library.
Other Click tools that agents run can use the same command-line boundary through `devkit-cli`.

The optional `devkit-development` wheel adds SDD and Adaptive together. Teams select one bundle and choose each task independently (`ADR-paired-development-installation`). Document and harness consumers can omit the wheel.

The development harness brings together the following capabilities.

1. **Asset Distribution & Guidance Delivery (`devkit_dist.features.distribution`)**: packaging, versioning, selecting, and synchronizing agent guidance, instructions, playbooks, native skills, subagent roles, and bundle assets across repositories.
2. **Repository Governance & Deterministic Verification (`devkit_agt.features.rules`)**: static invariants, Markdown link integrity, and code hygiene with automated repairs and convergence rechecks.
3. **Delivery Workflow Orchestration (`devkit_agt.features.workflow`)**: multi-stage delivery procedures declared as data, tracking activity progress, envelopes, and human decisions.
4. **Commit Gates (`devkit_agt.features.gate`)**: pluggable commit-time policy enforcement through static wrappers and layered configuration.
5. **Agent Advisories (`devkit.advisory`)**: the Agent Advisory Protocol reporting structured errors, warnings, and notices with machine-actionable directives.
6. **Agent-First CLI Toolkit (`devkit_cli`, `cli-tool` bundle)**: the output contract of `devkit` commands for any click tool, with an opt-in structure guide and rules for such tools (`CAP-CLI-agent-cli-toolkit`).
7. **Compact Command Output (`devkit_agt.features.compact`)**: bounded command execution for agents with full logs saved to disk (`devkit run`).
8. **Task Worktrees (`devkit_agt.features.worktree`)**: activity branches and isolated Git worktrees for safe parallel task execution.
9. **Document Search (`devkit_dist.features.search`)**: lexical, dense, and hybrid ranking over project documents.
10. **Host & Scoped Integration (`devkit_dist.features.host`, `devkit_agt.features.integration`)**: lifecycle observation, native hooks, and scoped CLI integration.

---

## 2. Agent-First Design Philosophy

`devkit`'s primary consumer is an AI coding agent running commands through tool calls and acting deterministically on results:

- **stdout is the result**: one-line `[KIND: ...]` sentinels or a single JSON object under `--format json`. No terminal colors, emojis, progress bars, or decorative output.
- **stderr is for advisories**: Agent Advisory Protocol blocks (`[ERROR]`, `[WARN]`, `[NOTICE]`) with stable `UPPER_SNAKE` codes and explicit `[ACTION]` directives.
- **Codes over messages**: callers branch on codes and modes, never on free-form message text.
- **Bounded context**: default output carries only what affects the agent's next step.
- **Libraries never print**: output is managed strictly through `devkit_dist.adapters.cli`.

---

## 3. Quality Goals

1. **Deterministic Execution**: Given identical inputs and repository state, commands return identical exit codes and sentinels.
2. **Transactional Safety**: Synchronization operations (`devkit sync`) write atomically or roll back cleanly without leaving corrupted intermediate states.
3. **Strict Layering**: Lower foundation modules never import or depend on higher orchestrators.
4. **Platform Compatibility**: POSIX-compliant execution across macOS and Linux with zero external daemon requirements.

## Repository roadmap

The repository owns its roadmap under `docs/work/roadmap/`; a package registered as a namespace keeps its own milestones under `docs/packages/<name>/work/roadmap/` with the same lifecycle placement (`ADR-namespace-milestone-roots`). An MS milestone document SHOULD cite the mission or quality goal it advances (a namespace milestone: this document, an architecture document under its namespace docs root or, once it exists, the package's steering file named by path), state an observable exit condition and group work by proposal ID without copying task lists. Milestones alone own membership. Other documents MUST remain independent of milestone IDs, including in prose. Git preserves historical placement for outcome review (`ADR-milestone-owned-membership`). Backlog maintains explicit lifecycle decisions and spec-next recommends queued work (`ADR-roadmap-and-milestones-ledger`). External trackers and autohub integration are outside this roadmap contract.
