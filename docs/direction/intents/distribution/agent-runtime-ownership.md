---
title: "Keep the agent loop in the agent host"
summary: "Read when a host limitation makes it tempting for devkit to take over model calls, tool execution, session history or compaction."
---

# Keep the agent loop in the agent host

Subject: agent-runtime-ownership
Owning area: none
Scope: all
Choice: #situation
Choice: #priority
Choice: #left-open
Choice: #ask-first
Basis: The project owner chose to keep devkit a development harness and defer building its own agent runtime. The owner left the choice open to reconsideration.

## Situation

A designer needs more control over an agent than its host exposes. This can happen when
delegating work, resuming a session or recovering a decision after context compaction.
Consider the combined effect of the proposed feature and existing integrations.

## Priority

Keep the agent loop in an existing agent runtime. Focus devkit on how agents carry out and
verify development work across hosts. Accept differences in host support, limited control
over individual turns and an explicit recovery step when necessary. No cost bound stated.

## Left open

Choose hosts, adapters and integration interfaces as needed. A CLI, SDK, hook or extension
can start or resume a run, request a stop, collect results or supply task context.
Supporting Pi as an agent host remains an option.

## Ask first

Ask the project owner before devkit takes over the loop that calls the model, executes
requested tools and feeds their results into the next model call. Ask also before taking
over the host's session history or context window, even if several small changes together
would cross that boundary.

Revisit the choice if host limitations repeatedly block essential work, maintaining
workarounds becomes costly or embedding an existing runtime looks simpler.
These are reasons to compare options. A change of direction still needs the owner's decision.

## Examples

- `devkit codex resume` asks Codex to continue a session. Codex runs the agent loop
  (`CAP-DLV-codex-dispatch` §1).
- A development tool can save a task checkpoint and use a hook to remind an agent to recover it.
  If devkit would decide which conversation messages to discard and rebuild the model's input
  after compaction, ask first.
