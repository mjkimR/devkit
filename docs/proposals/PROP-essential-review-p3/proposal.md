---
id: PROP-essential-review-p3
title: Include P3 findings in essential review and triage
summary: "Align the essential orchestrate code-reviewer role and evaluate aligning review-triage with the P1-P3 severity scale used by spec-review, code-sweep, and external coding agents. Keeps P1=0 as the rework exit gate while letting callers receive and selectively act on non-blocking P3 improvements."
status: reviewing
created_at: 2026-12-12
target_area: capabilities/distribution/
priority: medium
size: S
planning_effort: medium
dev_effort: medium
boundaries:
  owns:
    - capabilities/distribution/
    - bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/
    - bundles/devkit-essential/tests/integration/bundles/essential/
  excludes:
    - packages/devkit-spec/
    - docs/capabilities/delivery/
    - bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/subagents/
    - bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/orchestration.md
task_kind: feature
workflow: sdd-proposal
---

# [PROP-essential-review-p3] Include P3 findings in essential review and triage

## 1. Background & Hypothesis

The `essential` bundle's `orchestrate` code-reviewer role (`bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/orchestrate/roles/code-reviewer.md:7-23`) currently emits only `P1` (reachable defect or regression) and `P2` (maintainability change with a clear payoff) findings, reporting `P1=<n> P2=<n>` and dropping everything else. That two-tier cap is enforced by `CAP-DIST-essential-bundle#code-reviewer-role` (`docs/capabilities/distribution/CAP-DIST-essential-bundle.md:77-80`) and `bundles/devkit-essential/tests/integration/bundles/essential/test_orchestrate_skill.py:91-97`. The sibling `review-triage` skill (`bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/review-triage/SKILL.md:34-58,157-164`) applies the same `P1`/`P2` split and drops any candidate outside those two tiers.

By contrast, the rest of devkit and common coding-agent conventions use a three-tier `P1`–`P3` scale:

- `spec-review` (`.agents/skills/spec-review/SKILL.md:22`) and `CAP-DLV-delivery-workflows` (`docs/capabilities/delivery/CAP-DLV-delivery-workflows.md:187,212-215`) emit `P1`, `P2`, or `P3` on every finding, allowing callers to waive `P2` or `P3` rather than suppressing `P3` at review time.
- `code-sweep` (`bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/code-sweep/SKILL.md:107-110,161`; `CAP-DLV-maintenance-sweep#priorities`) uses `P1`, `P2`, and `P3` (counting `P3` nitpicks separately from presented `P1`/`P2` items).
- External agent workflows (such as Claude Code and Codex reviews) default to `P1`–`P3` severity tiers.

Cutting `code-reviewer.md` off at `P2` discards valid low-risk, non-blocking improvements (minor clarity, naming, or local simplification suggestions that do not meet `P2`'s payoff threshold) before the caller can even inspect them. Our hypothesis is that allowing `P3` findings in `code-reviewer.md`—while keeping `P1=0` as the sole rework loop exit condition and keeping speculative guards and linter/formatter-owned style dropped—gives callers visibility to decide whether to apply or ignore `P3` items without inflating the `P1` fix loop.

## 2. Technical Spike Questions

- **Q1. `P3` admission boundary vs. noise guardrails**: What should qualify as `P3` in `code-reviewer.md` (for example, concrete low-risk clarity, naming, or minor polish suggestions) versus what must still be dropped (speculative guards for unreachable states, formatter/linter-owned style, and padding output to show effort)?
- **Q2. `review-triage` alignment**: Should `review-triage` (`bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/review-triage/SKILL.md:34-58,157-164`) also admit `P3` (or preserve incoming `P3` findings separately from `P1`/`P2`, and drop them in `re-review` just like new `P2` items), so `review-triage` does not silently discard `P3` findings produced by `code-reviewer.md` or external agents?
- **Q3. Return format and `orchestrate` caller handling**: How should `code-reviewer.md` count and order `P3` (for example, `P1=<n> P2=<n> P3=<n>`), and should `orchestrate/SKILL.md` (`bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/orchestrate/SKILL.md:35-38`) explicitly tell the orchestrator to surface `P3` findings to the user as optional without routing them back to `implementer`?

## 3. Proposed Design & Impact

- **Role contract (`bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/orchestrate/roles/code-reviewer.md`)**:
  - Keep `P1` and `P2` definitions unchanged.
  - Add `P3` for concrete, low-risk minor improvements (non-blocking polish/clarity items that do not meet `P2`'s payoff bar), while continuing to drop speculative guards for unreachable states and style/formatting remarks owned by a formatter or linter.
  - Update the count line to `P1=<n> P2=<n> P3=<n>`.
  - Keep the rework loop condition unchanged (`ends at P1=0 or after the second round`), and clarify that `re-review` checks prior `P1` fixes and regressions without turning `P3` into a rework blocker.
- **Orchestrator routing (`bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/orchestrate/SKILL.md`)**:
  - Keep `P1`-only rework routing (`Route each P1 finding back to an implementer, and stop at P1=0 or after two review rounds`), and evaluate noting how the caller handles returned `P2`/`P3` items (surface to the user or waive/skip at caller discretion).
- **`review-triage` (`bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/review-triage/SKILL.md`)**:
  - Subject to Q2, evaluate extending the rubric and `Summary:` line to `P3` (retaining `P3` as an optional/non-blocking tier in round 1 and dropping new `P2`/`P3` items during `re-review`).
- **Capability & tests**:
  - Update `CAP-DIST-essential-bundle#code-reviewer-role` (`docs/capabilities/distribution/CAP-DIST-essential-bundle.md:77-80`)—and `#review-triage` if Q2 adopts `P3` there—to require the `P1`–`P3` rubric and retained drop rules.
  - Update `bundles/devkit-essential/tests/integration/bundles/essential/test_orchestrate_skill.py:91-97` (and add `review-triage` rubric checks in `test_explicit_skills.py` if changed).
  - Verify `12288`-byte cap (`RULE-skill-document-size`, checked by `test_explicit_skills.py:31,84`) and `essential` bundle self-containment checks remain passing.

## 4. Lifecycle & Retirement Criteria

- **Completion**: Hand off to `sdd-spec-feature` when `Q1`–`Q3` are settled, `CAP-DIST-essential-bundle` rule updates are drafted in `target-docs.md`, and `plan-accept` passes.
- **Rejection**: If Planning concludes that keeping `P1`/`P2` only in `essential` is preferable to avoid reviewer noise, delete this proposal on the base checkout (recording a decision if lasting) and discard `plan-essential-review-p3`.
