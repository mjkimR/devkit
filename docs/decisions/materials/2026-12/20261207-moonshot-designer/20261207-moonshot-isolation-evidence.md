---
id: MAT-moonshot-isolation-evidence
created_at: 2026-12-07
---

# [MAT-moonshot-isolation-evidence] How far a host can withhold repository context from a subagent

Evidence for Q2 and the placement of `SPEC-moonshot-designer`, from the two first-turn scouts (historical Git `c91edc6ed86fb5a17c2e9b53e4a4826822261764:docs/proposals/PROP-moonshot-designer/envelopes/scout-01.yaml`,
historical Git `c91edc6ed86fb5a17c2e9b53e4a4826822261764:docs/proposals/PROP-moonshot-designer/envelopes/scout-02.yaml`). Worktree HEAD `5d83917ff`; official documentation read on 2026-12-07, no live host run.

## Host behavior

- **Claude Code.** A custom or `general-purpose` subagent starts with its own system prompt, the delegation prompt,
  the `CLAUDE.md` hierarchy (user, project, local, managed policy), `AGENTS.md` loaded as project instructions and a
  git status snapshot (https://code.claude.com/docs/en/sub-agents, "What loads at startup"). This repository has no
  root `CLAUDE.md`, so its root `AGENTS.md` loads. The subagent frontmatter field `omitClaudeMd: true` (v2.1.271 and
  later) drops user, project and local `CLAUDE.md`, and per the memory page `AGENTS.md` too; managed policy still loads
  (https://code.claude.com/docs/en/memory, "AGENTS.md"). `tools` is an allowlist; an empty list is undocumented.
- **Codex.** A child inherits the parent's permissions, provider and MCP servers. No documented field disables
  `AGENTS.md` for a child, and the documentation is silent on whether a child receives it
  (https://learn.chatgpt.com/docs/agent-configuration/subagents).
- **devkit projection.** `hosts.claude-code` accepts `tools`, `disallowedTools` and `omitClaudeMd`
  (`packages/devkit-dist/src/devkit_dist/features/distribution/services/bundles/subagents.py:28-45`), so the Claude
  Code settings need no projection change.

## Options for enforcing brief-only

| Option | Cost | Risk |
| --- | --- | --- |
| Prompt instruction only, on an existing subagent | none | the repository rules are already in context and Read, Grep and Bash stay available; the dogfood run (`MAT-moonshot-dogfood`) ran this way |
| Dedicated subagent: Claude Code `omitClaudeMd: true` and `tools: [WebSearch, WebFetch]`; other hosts disclose instruction-only isolation | one subagent file and its projection test | git status snapshot and managed policy may remain; Codex isolation rests on the brief |
| External fresh process (`claude --bare -p --tools ""`, `codex exec` outside the repository) | a spawn outside the Agent tool, result parsing, API-key login | heaviest; out of proportion to the owner's modest expectation |

## Consequence for placement

A role file on an existing generic subagent (`ADR-generic-subagents-in-docs-bundle`) cannot carry brief-only: every
generic subagent has Read, and a child without Read cannot read a role file from disk. The moonshot therefore needs
its own subagent whose body is the whole contract, which matches that ADR's driver of one subagent file per host
permission set.
