---
id: FB-moonshot-live-isolation-check-not-run
title: The live Claude Code isolation check of the projected moonshot subagent has not run
scope: repo
kind: friction
category: missing-capability
target: packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/subagents/moonshot.md
origin: agent
severity: workaround
recurring: false
status: resolved
created_at: 2026-12-07
---

# [FB-moonshot-live-isolation-check-not-run] The live Claude Code isolation check of the projected moonshot subagent has not run

## 1. Friction / Question (friction, question)

- **Context**: Development of `SPEC-moonshot-designer` had to run one live spawn of the projected Claude Code
  `moonshot` (`omitClaudeMd: true`, `tools: [WebSearch, WebFetch]`) and report which instruction, memory and git
  status sources still reach the child (`ADR-brief-only-moonshot-subagent` §6 Confirmation).
- **Expectation**: The Development worker spawns the newly projected subagent in its own session and records the
  sources the child reports.
- **Actual**: The worker's session loaded its subagent registry at start from the base checkout, which had no
  `moonshot`; the Agent tool refused the type. The check did not run, and the `claude-code` row of
  `CAP-DIST-agent-projections` stays `native` as the accepted table states, with a sentence that no live run has
  confirmed it.
- **Workaround (or Interpretation Chosen)**: Recorded the check as not run in `reconcile.md` and the `worker`
  envelope; claimed nothing.
- **Suggestion**: After integration, run one probe from a fresh Claude Code session started in a checkout that
  contains `.claude/agents/moonshot.md`: spawn `moonshot` with a prompt asking it, without tools, to list every
  instruction, memory, managed-policy or git status source in its context and quote each first line. If any
  repository-derived source appears, change the `claude-code` row to `emulated` in the contract, its test and
  `CAP-DIST-agent-projections`; otherwise drop the "no live run" sentence.

## Diagnostic Details

- **Reproduction**: In a session started before the sync, call the Agent tool with `subagent_type: moonshot`.
- **Expected / Actual**: Expected a spawned child; actual refusal "Agent type 'moonshot' not found" listing only the
  agents present at session start.
- **Versions**: worktree head after the moonshot projection commit of `SPEC-moonshot-designer`.
- **Conditions**: Claude Code session rooted at the base checkout; worker operating in a sibling worktree.
- **Workarounds Attempted**: none beyond recording; an external `claude -p` process is outside the worker's
  authority and the accepted direction's Non-Goals.
- **Related Assets**: `CAP-DIST-agent-projections#moonshot-subagent`, `MAT-moonshot-isolation-evidence`.

## Evidence

```text
Agent type 'moonshot' not found. Available agents: claude, claude-code-guide, decomposer, development-worker, ...
.claude/agents/moonshot.md (worktree): tools: [WebSearch, WebFetch], omitClaudeMd: true, Host projection: native.
```
- **Disposition**: `SPEC-moonshot-isolation-criterion` (`CAP-DIST-agent-projections` Moonshot Subagent, `MAT-moonshot-live-isolation-probe`): the Host's live probe of the landed subagent found no instruction file, memory, repository document, skill or MCP instruction and no file or shell tool, only Claude Code's appended environment block with the git snapshot; by the user's decision the `claude-code` row stays `native` under a criterion that names the withheld classes and accepts that block as residue, replacing the "no live run" sentence; verified by the probe record and `devkit rules check`.
