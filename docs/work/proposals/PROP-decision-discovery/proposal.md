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
    - docs/decisions/records/
task_kind: feature
workflow: sdd-proposal
---

# [PROP-decision-discovery] Find the decisions that govern a change

**Purpose.** Planning should find the same governing decisions and exceptions for equivalent requests in any
language, with or without a file path. A fresh developer should be able to apply the original clauses without
repeating discovery for unchanged scope. A plan that removes a protected freedom still fails.

## 1. Background & Hypothesis

Should every brief include sources? At `1aaef714d` these commands found one owner, no declared choices
and two incoming references.

```sh
uv run devkit docs list --file packages/devkit-development/src/devkit_spec/bundles/development/bundle/context/settled-decisions.md --all-namespaces
uv run devkit docs choices --owner CAP-HARN-agent-guidance --text
uv run devkit docs graph paths CAP-HARN-agent-guidance#purpose-and-decisions-in-a-brief --direction in --depth 1
uv run devkit docs graph detail h-82253ed2a31f09da
```

The handle located `ADR-decision-context` §4 at
`docs/decisions/records/2026-12/20261226-decision-context.md:71`.
The other reference was `CAP-DLV-delivery-roles#settled-decisions-in-leaf-briefs`.
Neither justifies a universal requirement. `CAP-DLV-proposal-planning#moonshot-brief` withholds rationale and
sources (`docs/behavior/capabilities/delivery/CAP-DLV-proposal-planning.md:312`).

The decision search in `packages/devkit-development/src/devkit_spec/bundles/development/bundle/context/settled-decisions.md:24`
omits the mode. The default can load an embedding model (`CAP-DOCS-document-search#modes`,
`docs/behavior/capabilities/documents/CAP-DOCS-document-search.md:63`).
Starting from affected choices should recover exceptions even when wording yields no hits.

## 2. Technical Spike Questions

- Which entry instructions and capability summaries recover every affected owner when the request names no file?
- Which missing links require another hop or direct reading to recover an exception after a partial replacement?

## 3. Proposed Design & Impact

1. State the outcome, invoked entry and what each actor could lose across the whole change. Skip unrelated typos.
   Start from `docs show` for a known rule, file owners for a path, or entry instructions and `docs list capability`.
2. Check each owner's rules even with zero choices. Compare relevant subjects across namespaces.
   For delegation run `uv run devkit docs choices --subject delegation --all-namespaces --text`.
   Check Steering against project grants and package limits, Intent against its situation and basis,
   and Invariants at the rules in force for each consumer.
3. Trace incoming and outgoing citations one hop from the rule. Inspect selected occurrences with fresh handles.
   Expand only for a named gap. Read the original clause, authority, scope, cost, exceptions and freedoms.
   Follow replacements with commands like `uv run devkit docs refs ADR-adaptive-kernel-recast --supersedes --direction in`.
   Keep unaffected clauses and apply explicit task decisions within scope.
4. For supplementary word searches specify `--mode lexical` even after a miss. For example, run
   `uv run devkit docs search "adaptive orchestration" --kind decision --mode lexical`.
   Verify leads at source regardless of rank. Before asking, inspect
   `uv run devkit docs choices --all-namespaces --limit 0`. Recheck new scope.

## 4. Acceptance Criteria

### [AC-01] Equivalent requests preserve Host discretion

Replay “Can I do a small fix myself in adaptive development?” and its Korean equivalent with and without
the file path above, with the model present and absent. Require no model loads and identical clauses and exceptions,
including `ADR-adaptive-host-discretion` §4 permitting direct work. Explicit `/orchestrate` on a host with subagents
still delegates a fix and its test together (`CAP-DIST-essential-bundle#active-delegation`,
`CAP-DIST-essential-bundle#unit-size`, `docs/behavior/capabilities/distribution/CAP-DIST-essential-bundle.md:226`).

### [AC-02] Briefs respect role exceptions

Include sources in an ordinary SDD brief. Reject a plan that adds them to a `moonshot` brief.

### [AC-03] Incomplete evidence leaves a gap

For a checked scope with no applicable decision, name the sources checked. For a missing owner or unreadable
replacement, flag the gap and preserve the commitment while resolving only the affected choice.

## 5. Non-Goals

**Scope Excluded** covers embeddings even after misses, global search changes, unrelated materials search,
new document kinds or migrations, scout staffing and proposal handoff.

## 6. Lifecycle & Retirement Criteria

Recheck the trace at Planning HEAD. Compare missed exceptions and wrong applications against existing guidance.
After acceptance, replace the lookup steps in place when the examples pass. On rejection retain useful evidence under the backlog procedure.
