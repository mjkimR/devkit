---
id: ADR-global-tool-dispatch-invocation
title: Run dispatch commands from the global devkit tool
summary: For the orchestrate-codex skill, which runs in repositories with or without devkit, we call devkit codex through the user's global devkit tool, to work from any directory, accepting a second documented invocation form for this one command group.
proposal: SPEC-dispatch-package
supersedes: [ADR-keep-uv-run-as-the-agent-facing-devkit-invocation]
status: accepted
created_at: 2026-12-11
---

# [ADR-global-tool-dispatch-invocation] Run dispatch commands from the global devkit tool

## 1. Context & Problem Statement

`ADR-keep-uv-run-as-the-agent-facing-devkit-invocation` makes `uv run devkit` the documented agent-facing form on
every path, and `ARCH-05-3-command-plugins` states that plugins run in the project environment. Both assume the agent
works inside a repository whose `uv.lock` installs devkit. The `orchestrate-codex` skill is the opposite case: the
lead agent invokes it in any repository, most of which have no devkit dependency, and it calls `devkit codex` there.
In such a repository `uv run devkit` either fails or creates an unrelated environment. In a devkit repository whose
lock does not include `devkit-dispatch`, `uv run devkit codex` and an activated `.venv` both reach a devkit without
the plugin and end in a code-less `No such command` (`packages/devkit-dist/src/devkit_dist/cli.py:161-170`).

## 2. Decision Drivers

- Portability: the skill works from any directory of any repository, with or without devkit.
- Correctness: the called command is the one the user installed for dispatch, not a project environment that lacks it.
- Structural coherence: project guidance keeps one invocation form; devkit-dist learns no package it does not ship.
- Immediate cost: no devkit-dist change and no new error code.

## 3. Considered Options

- **Project-only `uv run devkit codex`**: keeps one form; each repository that uses the skill must add
  `devkit-dispatch` to its lock, and the skill fails in every repository without devkit, which breaks the portability
  driver the earlier decision itself names.
- **Bare `devkit codex` from `PATH`**: no extra syntax; an activated project `.venv` shadows the global tool and
  reaches a devkit without the plugin.
- **Name hint in devkit-dist** (`codex` mapped to `devkit-dispatch` beside `HARNESS_COMMANDS`): a coded error instead
  of `No such command`; devkit-dist names a package it does not depend on and the name-only harness list contract
  changes, for a failure the next option avoids.
- **The skill calls the global tool's executable, resolved at run time from `uv tool dir --bin`** (selected): works in
  every repository and is never shadowed by an activated environment; adds a second documented form limited to the
  skill's own `devkit codex` calls.

## 4. Decision Outcome

Chosen: the skill resolves the global devkit tool's executable at run time and calls `devkit codex` through it,
because it is the only option that meets the portability and correctness drivers without changing devkit-dist.

- The `orchestrate-codex` skill calls `devkit codex` through the user's global devkit tool, resolved once per run from
  `uv tool dir --bin` and then used as a literal absolute path, in every repository. → `CAP-DLV-codex-dispatch#global-tool-invocation`
- A plugin command meant for use outside a project ships in the `tool` release closure, and its own skill names the
  global tool; every other agent-facing devkit invocation keeps `uv run devkit`, except the advisories of the
  user-global installation (`ADR-user-global-advisory-invocation`). → `ARCH-05-3-command-plugins` §2
- `devkit codex` output suggests no devkit invocation in its `fix` fields, so the output rule of
  `CAP-DIST-context-and-playbooks` (`uv run devkit` for every suggested invocation) stays true without a project.
  → `CAP-DLV-codex-dispatch#no-project-bound-suggestions`
- devkit-dist keeps its command lookup; no dispatch name joins `HARNESS_COMMANDS`.

Supersedes in part `ADR-keep-uv-run-as-the-agent-facing-devkit-invocation`: The documented agent-facing form is `uv run devkit` on every path.

The replaced clause continues to hold for every agent-facing devkit invocation except the `orchestrate-codex`
skill's `devkit codex` calls and the advisories of the user-global installation
(`ADR-user-global-advisory-invocation`). The earlier decision's measurement condition for a new invocation form
concerns the per-call overhead of `uv run`; this change answers its portability driver, which `uv run devkit` cannot
meet outside a devkit project, so no overhead measurement bears on it.

## 5. Consequences

- Positive: one skill text works in devkit and non-devkit repositories; projects need no `devkit-dispatch` dependency.
- Negative: two documented forms exist; the global tool can lag the project's devkit version, which matters only for
  the dispatch commands it serves.
- Risk: a user without the global tool gets a shell `not found`; the skill's preflight names the install command.
- Follow-up: if a project-bound command later needs the global tool, revisit this scope with that use instead of
  widening the exception by analogy.

## 6. Confirmation

Review only for the skill text; the release smoke test (`tests/e2e/smoke.sh`) installs the `tool` closure and runs
`devkit codex --help` from a directory without devkit.
