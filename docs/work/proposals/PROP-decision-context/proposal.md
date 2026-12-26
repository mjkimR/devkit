---
id: PROP-decision-context
title: Bring applicable decisions into each assignment
summary: "Select decisions for the affected features and give the Host, delegates and reviewers the guidance they need before acting."
status: reviewing
created_at: 2026-12-25
target_area: behavior/capabilities/delivery/
priority: high
size: M
planning_effort: medium
dev_effort: medium
milestone: MS-human-decisions
depends_on: [SPEC-feature-intent, SPEC-purpose-grouped-docs]
boundaries:
  owns:
    - behavior/capabilities/delivery/
    - packages/devkit-development/src/devkit_spec/bundles/development/bundle/
    - packages/devkit-development/tests/integration/bundles/
  excludes:
    - bundles/devkit-essential/
    - packages/devkit-docs/
task_kind: feature
workflow: sdd-proposal
---

# [PROP-decision-context] Bring applicable decisions into each assignment

## 1. Background & Hypothesis

Who needs to know when the shared orchestration stance changes? Run
`uv run devkit docs list --all-namespaces --file bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/orchestration.md`.
The lookup returns `CAP-DIST-essential-bundle` (`docs/behavior/capabilities/distribution/CAP-DIST-essential-bundle.md:10`).
The choice facing each reader also depends on how they entered the work.

- In adaptive development, the Host keeps discretion where the shared stance is stricter
  (`ADR-adaptive-host-discretion`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/context/adaptive-dev.md:13`).
- Explicit `/orchestrate` carries that stance into a skill with its own delegation rules
  (`ADR-active-orchestrate-delegation`, `bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/orchestrate/SKILL.md:92`).
- An SDD delegate also needs the limits of its assignment
  (`packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-delegate/SKILL.md:10`).

We expect readers to find all applicable decisions with less reading if the Host combines the
request and explicit feature scope with file ownership and follows only relevant references.
A fresh delegate should reach the same conclusion without inheriting the Host's conversation.

## 2. Technical Spike Questions

1. Can a planner starting with the shared file identify both the Adaptive and explicit
   `/orchestrate` consequences? Reverse the lookup from a small fix and its test before paths
   are known. With subagents available and no intervening decision, the Adaptive Host may do
   both or delegate. Under explicit `/orchestrate` the coordinator hands off both together.
   Fail the trial if either rule becomes universal.
2. Give a reviewer a change spanning a shared file and a package-specific file. Agree on the
   relevant project and package decisions before the trial. Count missed decisions, unrelated
   bodies opened and duplicate passages sent. Repeat with an unrelated package added.
   Its presence should change neither the brief nor the bodies opened.
3. Remove one entrypoint, make a second link ambiguous and supersede a cited decision.
   Can a fresh reader recover the current choice or identify the precise gap without claiming
   that no constraint applies? Repeat with a task that has only an explicit user instruction.

## 3. Proposed Design & Impact

Start from the task, affected features, package scope and explicit invocation. As paths emerge,
use `CAP-DOCS-document-lookup#entrypoint-owner-query` to find candidate owners across namespaces
(`packages/devkit-docs/src/devkit_docs/features/documents/usecases/owners.py:86`).
Check which features consume each shared source and which sources govern each feature.
Keep all applicable matches and explain conflicts that scope alone cannot resolve.

Use the arrangement from `SPEC-purpose-grouped-docs` and the trade-offs from `SPEC-feature-intent`.
Read summaries first. Open the relevant Steering topic, Intent passage and current rule at its
capability or invariant document. Follow an ADR when the rationale, authority or supersession
matters. Distinguish proposed direction from current obligations.

- Before SDD Planning or an Adaptive choice, give the Host the applicable outcome, protected
  choices, limits and source for each decision. Include who can change it.
  Refresh these when the task or evidence changes.
- At dispatch, include only what bears on the assignment. Cite full IDs and passages or the
  location of ID-free guidance. Supply the necessary facts directly to a brief-only role.
  Keep the delegate's permissions and write boundaries intact.
- At review, repeat selection against the actual affected behavior and files. Identify the
  sources examined and any unresolved coverage. Continue independently authorized work.

Reuse the direct links and coverage limits of `SPEC-adaptive-decision-tracking` when a premise
changes (`CAP-DLV-adaptive-development`, `docs/behavior/capabilities/delivery/CAP-DLV-adaptive-development.md:272`).
Keep that impact review read-only.

## 4. Lifecycle & Retirement Criteria

Retain the guidance only if fresh readers pass the shared and package cases without loading
the entire decision history. Revise the selection method if either entry loses a protected choice.

## Non-Goals

**Scope Excluded**. No new dependency graph, mandatory decision register, universal prompt,
change to rule ownership or change to either delegation policy.
