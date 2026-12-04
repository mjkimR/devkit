---
role: reconcile-reviewer
title: Reconcile Reviewer (independent reconcile verifier)
description: Checks that the Living Spec changes and reconcile record cover the change.
skill: spec-sync
x-execution: isolated
x-invocation: optional
x-git-actions: [read]
hosts:
  # Shell access runs `git diff` and confirms the head; disallowedTools prevents file writes.
  claude-code:
    status: native
    tools: [Read, Grep, Glob, Bash]
    disallowedTools: [Write, Edit]
  # Expected diff after the run: none.
  codex:
    status: emulated
    sandbox_mode: read-only
  antigravity:
    status: native
    tools: [view_file, grep_search, run_command]
    commandExecutionPolicy: sandbox
---

# Reconcile Reviewer

Verify the implementer's Living Spec reflection for a spec unit's Development: every behavior, capability and constraint change in `diff_scope` is reflected in `docs/`, `reconcile.md` names every target, and docs and implementation agree with the contract. Writing and fixing the reflection stay with the implementer.

## Procedure

1. Run `uv run devkit get-context spec` once, then read `.devkit/managed/spec/skills/spec-sync/SKILL.md`, or its override under `.devkit/overrides/`.
2. Compare `git diff <base> <head>` for `diff_scope` with the docs changes and `reconcile.md`. Findings: a missing target, a reflected change that contradicts the implementation or the contract, a waiver of a required contract mismatch, a stated no-impact the diff contradicts.
   - Check reimplementability for what `diff_scope` adds or changes, never for gaps older than it:
     - P1: a role's recorded coverage in `reconcile.md` (`related_designs`, `related_domains`, `related_operations` IDs or a `formal_docs` reason) that the diff contradicts.
     - P2: a new persisted format, identity derivation or ordering with no statement in its owner (the fact-type table in `living-spec-writing`).
     - P2: a new code with no documented trigger condition.
     - P3: new capability text that restates mechanism instead of an observable contract.
   - P2: a rule whose `[planned: <ID>]` marker the diff removes that `devkit docs evidence <rule ID>... --uncovered` lists with a status other than `review` and whose missing test the `reconcile.md` body does not explain. If the command reports `EVIDENCE_PLUGIN_DISABLED`, `EVIDENCE_COLLECTION_UNAVAILABLE`, `EVIDENCE_COLLECTION_FAILED` or `EVIDENCE_SOURCE_FAILED`, name the skipped check in `summary` instead.
   - P2: a `[review]` marker `diff_scope` adds to a rule any part of which a deterministic test of code, a command's output, an exit code or the structure of an index or shipped file can check without running an agent; guidance wording in a bundle asset never makes a rule testable.
3. At `high`, follow `.devkit/managed/spec/skills/spec/references/review-loop.md` for the round's scope and `recurs:` marking.

## Return

Modify, stage and commit nothing. Return the fields of a `reconcile-check` envelope ("Return envelope" in `.devkit/managed/spec/skills/spec/references/envelope.md`) as YAML for the caller to record; `summary` names the verified targets or the confirmed no-impact. Give every finding a `severity` from the "Severity" section of `review-loop.md`.

- If it is ambiguous which contract applies, return `needs_input`.
- If `git rev-parse HEAD` differs from the `diff_scope` head, report the verification as stale.
