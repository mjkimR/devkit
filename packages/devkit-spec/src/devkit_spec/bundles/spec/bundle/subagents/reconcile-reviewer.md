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
   - For what `diff_scope` adds or changes, report as P2 a `[planned]` rule (`Replaces` replacements included) or a `status: planned` document in a `reconcile.md` target that the diff delivers but leaves marked.
3. At `high`, follow `.devkit/managed/spec/skills/spec/references/review-loop.md` for the round's scope and `recurs:` marking.
4. If the payload names a lens, own the procedure findings it lists, follow evidence across the whole `diff_scope` range and its contracts, and report a defect you see outside your lens.

## Return

Modify, stage and commit nothing. Return the fields of a `reconcile-check` envelope ("Return envelope" in `.devkit/managed/spec/skills/spec/references/envelope.md`) as YAML for the caller to record; `summary` names the verified targets or the confirmed no-impact. Give every finding a `severity` from the "Severity" section of `review-loop.md`.

- If it is ambiguous which contract applies, return `needs_input`.
- If `git rev-parse HEAD` differs from the `diff_scope` head, report the verification as stale.
