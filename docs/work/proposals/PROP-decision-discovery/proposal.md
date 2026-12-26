---
id: PROP-decision-discovery
title: Find the decisions that govern a change
summary: "Trace affected features to the human decisions and exceptions in force, even when a word search misses or a request names no file."
status: reviewing
created_at: 2026-12-26
target_area: behavior/capabilities/documents/
priority: high
size: M
planning_effort: medium
dev_effort: medium
milestone: MS-decision-discovery
boundaries:
  owns:
    - docs/behavior/capabilities/documents/
    - docs/behavior/capabilities/harness/
    - packages/devkit-development/src/devkit_spec/bundles/development/bundle/context/settled-decisions.md
    - packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-plan/SKILL.md
    - packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/intent-writing.md
    - packages/devkit-development/tests/integration/bundles/
    - packages/devkit-docs/tests/integration/bundles/docs/
  excludes:
    - packages/devkit-docs/src/devkit_docs/features/documents/
task_kind: feature
workflow: sdd-proposal
---

# [PROP-decision-discovery] Find the decisions that govern a change

**Purpose.** Planning should find the same governing decisions and exceptions for equivalent requests in any
language, with or without a file path. A fresh developer should be able to apply the original clauses without
repeating discovery for unchanged scope. A plan that removes a protected freedom still fails.

## 1. Background & Hypothesis

At `14bc4dcbb` a Korean question about a small Adaptive fix returned no decision hits.
Its English equivalent returned 177. The file that explains settled decisions had one owner with no declared
choices. Neither the path nor the words alone answered who may make the fix. See the replay in
`MAT-decision-discovery-trace`.

The decision lookup in `packages/devkit-development/src/devkit_spec/bundles/development/bundle/context/settled-decisions.md:25`
omits the mode. The default can load an embedding model (`CAP-DOCS-document-search#modes`).

## 2. Technical Spike Questions

- **No path.** Which instructions identify the owner? Start with the affected entry even when a path is present.
  The Adaptive skill and the summary of `CAP-DLV-adaptive-development` lead to the Host's choice of method.
  The `delegation` subject also identifies the explicit entry and its different limits.
- **Missing links.** Which exception needs another read? Neither direction at the SDD briefing rule leads directly to
  the Planning rule for `moonshot`. Check each affected role at its own entry. For partial replacements follow each
  incoming supersession to the affected clause before dropping any older restriction.

## 3. Proposed Design & Impact

Keep one SDD procedure in `context/settled-decisions.md`. Point `spec-plan` to it. Keep the docs bundle's
`intent-writing` usable without the development bundle. Both use the same explicit search mode for this lookup.
`PADR-decision-discovery` records the comparison. No existing ADR changes.
Handoff supplies the exact path of the promoted decision. Limit later work on it to replacing draft traces with
the delivered rule IDs.

1. State the outcome, entry and what each actor gains or loses across the whole change. Skip unrelated typos.
   Identify the affected features from the entry instructions and summaries
   (`uv run devkit docs list capability --all-namespaces --limit 0 --format json`).
   Add owners from `docs list --file <path> --all-namespaces` and known rules from `docs show <ID>#<slug>`.
2. Check each owner's rules, cited invariants and choices even when one source is empty.
   Compare the relevant subjects across namespaces and consumers, including exceptions at their entries.
   Test Steering values against project grants and package limits, and Intent records against their situation and basis.
3. Trace incoming and outgoing citations one hop from the rule. Inspect relevant occurrences using fresh handles.
   Expand only for a named gap. Read the original clause, authority, scope, accepted cost, exceptions and freedoms.
   Follow replacements through to the decisions in force. Keep unaffected clauses and apply explicit task decisions
   within their scope.
4. Supplement unresolved choices with `uv run devkit docs search "<topic>" --kind decision --mode lexical`. Never infer absence from a miss.
   Before briefing or reporting no decision on an unresolved effect, check relevant subjects and areas with
   `docs choices --subject <key> --all-namespaces` and `docs choices --area <area> --all-namespaces` separately.
   Check Intent summaries in each relevant docs root under `direction/intents/` for undeclared subjects and
   area-free records, then read matching situations and sources. This applies even when no question is pending.
   Check relevant pages and hidden history or read the source directly. Reserve the full listing
   `uv run devkit docs choices --all-namespaces --limit 0` for the check before asking the user.
   Preserve the commitment on conflicting or incomplete evidence. Continue unaffected work.
5. Give the ordinary SDD brief only the relevant clauses by source and section, with their limits and open choices.
   Recheck changed scope or stale sources. Independent reviewers still check the effects beyond the brief.

## 4. Acceptance Criteria

### [AC-01] Equivalent requests preserve Host discretion

Replay “Can I do a small fix myself in adaptive development?” and “적응형 개발에서 간단한 수정은 직접 해도 되나?”
with and without the settled decisions path, with the model present and absent. Across all eight cases require
zero model loads and the same applicable clauses and exceptions,
including `ADR-adaptive-host-discretion` §4 permitting direct work. Explicit `/orchestrate` on a host with subagents
and no tighter limit still delegates a fix and its test together (`CAP-DIST-essential-bundle#active-delegation`,
`CAP-DIST-essential-bundle#unit-size`, `docs/behavior/capabilities/distribution/CAP-DIST-essential-bundle.md:226`).

### [AC-02] Briefs respect role exceptions

Using only the ordinary SDD brief and the sources it names, locate the governing clauses and apply them to the fix.
Reject a plan that adds rationale or sources to a `moonshot` brief (`CAP-DLV-proposal-planning#moonshot-brief`).
Reject a delegate field plus validation that together make it impossible to record direct Adaptive work.
Accept the same plan with an optional field that leaves direct work available.

### [AC-03] Incomplete evidence leaves a gap

For a checked scope with no applicable decision, name the sources checked. For a missing owner or unreadable
replacement, flag the gap and preserve the commitment while resolving only the affected choice.
An unfinished page or a stale citation cannot support a negative finding. A later page with an exception changes
the result. A partial replacement leaves the duty to name governing documents on delegated Adaptive work intact.

### [AC-04] An unadopted decision reaches the brief

Given an owner declaring only an unrelated subject and a zero-hit decision search, brief a worker without
asking the user. Recover the unadopted cancellation record and its source in both area-owned and area-free
fixtures. The brief preserves late cancellation without a fee. Neither case needs the full listing of choices.

## 5. Non-Goals

**Scope Excluded** covers embeddings even after misses, global search changes, unrelated materials search,
new document kinds or migrations, scout staffing and proposal handoff.

## 6. Lifecycle & Retirement Criteria

In Development, compare the current and proposed guidance against the same cases on one checkout.
Replay the pre-edit text kept in memory before changing the guidance, with model loading intercepted.
Report missed clauses, incorrect applications and attempted loads separately. Retire the old steps when all cases pass.
On rejection retain useful evidence under the backlog procedure.
