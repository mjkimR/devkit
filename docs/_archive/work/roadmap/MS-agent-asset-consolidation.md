---
id: MS-agent-asset-consolidation
title: Consolidate Personal Agent Assets, Global Scope Sync, and Cross-Agent Dispatch
summary: "Unifies essential generic subagents and explicit skills, user-global host distribution, and cross-agent Codex CLI routing inside devkit so ../setup-scripts retires duplicate skill copies and agentkit."
status: done
created_at: 2026-12-11
depends_on: []
---

# [MS-agent-asset-consolidation] Consolidate Personal Agent Assets, Global Scope Sync, and Cross-Agent Dispatch

## Goal

Advances `ARCH-01-introduction-and-goals` §1 (Asset Distribution & Guidance Delivery, Agent-First CLI Toolkit, Task Worktrees), §2 (Agent-First Design Philosophy — Bounded context without `AGENTS.md` per-subagent multiplier cost), and §3 (Transactional Safety, Strict Layering). Consolidates generic development subagents, core explicit workflow skills, receipt-tracked user-global (`$HOME`) host distribution, and cross-agent Codex CLI routing inside `devkit` as the single source of truth, decoupling generic subagents from `devkit-docs` and allowing `../setup-scripts` to retire duplicate skills and `agentkit` in favor of OS/machine bootstrap and non-agent utilities.

## Exit condition

- Generic development subagents (`role-worker`, `scout`, `reviewer`, `implementer`, `moonshot`) and core explicit workflow skills (`orchestrate`, `decision-brief`, `code-sweep`, `review-triage`, `polish-skill`) ship in a zero-dependency content package decoupled from `devkit-docs` Living Spec rules and pytest plugins, carrying zero-multiplier-cost caller guidance (self-contained subagent descriptions plus subagent roster, boundary verification, lightweight task-type routing, and a single `code-reviewer` skill-local role overlay integrated into `orchestrate`), separating workspace-auto-selected subagents (with an unprojected `kind = "document"` managed orchestration reference) from opt-in skills, and unifying sweep checklists while retiring `devkit-catalog`'s `maintenance` bundle.
- `devkit-dist` provides an isolated, receipt-tracked user-global distribution scope alongside workspace sync—projecting standalone skills (`context_prerequisite = false`) and subagents into per-host `$HOME` directories without touching `$HOME/AGENTS.md` or user host settings, rendering valid global `Role contract:` headers outside `.devkit/` repositories, surfacing non-blocking `GLOBAL_SKILL_OVERLAP` notices for cross-host skill precedence asymmetries, and keeping `just test-dist` independent of `devkit-agt`.
- Cross-agent Codex headless execution routing (`devkit codex run|resume|status|fingerprint`) and a dual-mode `.devkit`-aware `orchestrate-codex` bundle ship in a `devkit` command/bundle plugin package built on `devkit-core`, `devkit-cli`, and `devkit-advisory`, coordinating `.devkit/` SDD and `adaptive-dev` workspaces (local activity-branch and envelope commits up to human gates, sibling task worktrees, and deduplicated review verification) as well as standalone repositories, and joining the global `devkit` `uv tool` release closure.
- External cutover readiness: with all `devkit` packages and user-global distribution landed on `main`, external follow-up work in `../setup-scripts` and workbench (`../../config/cli-tools.yaml`) has a clean migration path to retire `../setup-scripts/tools/agentkit`, `polish-doc`, and duplicate skill directories while keeping non-agent machine bootstrap and human clipboard utilities in `../setup-scripts`.

## Non-goals

- **Scope Excluded**: Managing user-level host trust, permission profiles, credentials, Notification Center hooks, or global host instruction files (such as `~/.gemini/GEMINI.md`) inside `devkit-dist`.
- **Scope Excluded**: Projecting project-bound governance assets (rules, delivery workflows, commit gates, host hooks, seeded scaffolds, or context-requiring skills) into user-global `$HOME` directories.
- **Scope Excluded**: Porting retired Korean copyediting assets (`polish-doc` and headless `agy` wrappers), legacy `agentkit` commit/handoff/scratch subsystems, or non-agent human clipboard helpers into `devkit`.
- **Scope Excluded**: Introducing runtime dependencies from `devkit-dist` or `devkit-essential` onto `devkit-agt`, `devkit-docs`, or `devkit-spec`, or executing external `../setup-scripts` and workbench Git commits inside a `devkit` SDD worker turn.

## Completion review

Decomposition: confirmed
Direct proposal work: confirmed
