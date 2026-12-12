---
id: MAT-oss-dispatch-candidates
title: Open-source runners for development and independent UI reviews
summary: "Compares documented runner capabilities and local CLI prerequisites. Live model selection, screenshot delivery and session continuity remain unverified."
created_at: 2026-12-12
---

# [MAT-oss-dispatch-candidates] Open-source runners for development and independent UI reviews

MCO is the first candidate to evaluate because its CLI can send a shared prompt to several named agents in
parallel. The Host could call it directly, use its [upstream skill](https://github.com/mco-org/mco/blob/main/skills/mco-cli/SKILL.md)
or connect to its [MCP server](https://github.com/mco-org/mco/blob/main/docs/guides/workflows.md).
Each route leaves provider adapters upstream.

## What the MCO interface covers

| Need | Evidence and remaining uncertainty |
| --- | --- |
| Independent reviews | Repeating `--agent alias=provider:model` selects individual invocations. Each returns its own answer and status. Synthesis is optional. See the [CLI reference](https://github.com/mco-org/mco/blob/main/docs/reference/cli.md) and [invocation contract](https://github.com/mco-org/mco/blob/main/docs/contracts/invocation-runtime-v1.md). |
| Reusable role assignments | [Configuration](https://github.com/mco-org/mco/blob/main/docs/reference/configuration.md) supports provider defaults and perspectives keyed by provider. The documentation does not establish saved role assignments for individual aliases. |
| Shared visual evidence | The [task input](https://github.com/mco-org/mco/blob/main/runtime/contracts.py) carries a text prompt and paths. A shared path leaves image access and interpretation to each agent. |
| Resume after interruption | The [session daemon](https://github.com/mco-org/mco/blob/main/runtime/session/daemon.py) builds a prompt from saved turns. History replay alone cannot establish continuity of the original Codex thread under `CAP-DLV-codex-dispatch`. |
| Workspace protection | [Execution modes](https://github.com/mco-org/mco/blob/main/docs/reference/providers.md) map to provider-specific controls. The caller still owns worktree isolation and concurrent writes. |

## Local prerequisites checked on 2026-12-12

The installed CLIs reported `agy` 1.5.29, Codex 0.177.3 and Claude Code 2.1.346 via `--version`.
Their help output, including `codex exec --help`, listed the relevant headless flags used by the
[Antigravity](https://github.com/mco-org/mco/blob/main/runtime/adapters/agy.py),
[Codex](https://github.com/mco-org/mco/blob/main/runtime/adapters/codex.py) and
[Claude](https://github.com/mco-org/mco/blob/main/runtime/adapters/claude.py) adapters.
The [upstream compatibility audit](https://github.com/mco-org/mco/blob/main/docs/reference/agent-compatibility-2026-11-07.md)
excluded Claude from live requests.

`node --version` reported 22.23.4, above the [Node 18 minimum](https://github.com/mco-org/mco/blob/main/package.json).
The [launcher](https://github.com/mco-org/mco/blob/main/bin/mco.js) needs
[Python 3.10 or later](https://github.com/mco-org/mco/blob/main/pyproject.toml).
The default `python3 --version` reported 3.9.13. A compatible interpreter was installed separately.
MCO was absent from the command search path. No installation, account check or live invocation took place.

## Alternatives for specific gaps

| Gap | Candidate and maintenance cost |
| --- | --- |
| Saved role assignments | [Agent Triforge](https://github.com/Ninety2UA/agent-triforge/blob/main/docs/models.md) maps roles to CLIs and models. Its [team workflow](https://github.com/Ninety2UA/agent-triforge/blob/main/docs/team-work.md) documents Claude or Codex as lead. A Neon lead remains unverified. |
| Persistent workers | [Orca](https://github.com/stablyai/orca/blob/main/docs/site/content/docs/cli/orchestration.mdx) tracks tasks and worker models through a running service. [Image delivery](https://github.com/stablyai/orca/issues/38386) is an upstream issue. |
| Provider-specific profiles | [CAO profiles](https://github.com/awslabs/cli-agent-orchestrator/blob/main/docs/agent-profile.md) support role and model settings. [Parallel workflows](https://github.com/awslabs/cli-agent-orchestrator/blob/main/docs/workflows.md) require Python. Its [Antigravity integration](https://github.com/awslabs/cli-agent-orchestrator/blob/main/docs/antigravity-cli.md) treats role restrictions as advisory. |
| Session control | [acpx](https://github.com/openclaw/acpx/blob/main/docs/CLI.md) offers ACP sessions. Its comparison command runs agents sequentially. Persistent [session records](https://github.com/openclaw/acpx/blob/main/docs/sessions.md) retain conversation content. |
