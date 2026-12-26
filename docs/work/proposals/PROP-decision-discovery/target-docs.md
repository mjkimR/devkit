---
id: PROP-decision-discovery-target
title: Target Living Spec Structure for PROP-decision-discovery
status: draft
proposal: PROP-decision-discovery
created_at: 2026-12-26
targets:
  - file: docs/behavior/capabilities/documents/CAP-DOCS-documentation-ownership.md
  - file: docs/behavior/capabilities/harness/CAP-HARN-agent-guidance.md
---

# [Blueprint] PROP-decision-discovery: Find the decisions that govern a change

## 1. Capability additions

### CAP-DOCS-documentation-ownership

1. **Evidence for applicability**: WHEN judging whether a human decision governs an effect, agents MUST check
   the original clause in force for the affected actor, entry and scope.
2. **Limits of a negative finding**: WHEN reporting that no decision applies, agents MUST limit that conclusion
   to the scope whose owners, sources and relevant exceptions they verified.

Keep `CAP-DOCS-documentation-ownership#steering-values`, `CAP-DOCS-documentation-ownership#source-before-record`
and `CAP-DOCS-documentation-ownership#unresolved-authority` as the authorities for priority, conflicts and escalation.

### CAP-HARN-agent-guidance

1. **Discovery by effect**: WHEN `CAP-HARN-agent-guidance#decisions-before-choices` applies, SDD guidance MUST
   direct the planner to trace each affected feature to its governing clauses and consumer exceptions independently
   of search ranking.
2. **Supplementary search**: WHEN the discovery procedure uses word search, its instructions MUST specify
   `--mode lexical` on every search, including retries.
3. **Incomplete discovery**: IF a relevant owner, source, replacement or result page remains unchecked,
   THEN the planner MUST identify the unresolved effect and missing evidence.

Keep the Adaptive recommendation and explicit orchestration limits of `ADR-decision-context` §4
(`docs/decisions/records/2026-12/20261226-decision-context.md:79`).

## 2. Guidance and verification

Within `packages/devkit-development/src/devkit_spec/bundles/development/bundle/`, expand
`context/settled-decisions.md:18` progressively from owner and subject to exact rules, then targeted paths and detail.
Finish relevant pages and check hidden history when it bears on the choice. Retry incomplete queries or read directly.
Where attribution is unclear, check the cited work record. If still unclear, follow the accepted ADR in force
and flag the gap. Gate acceptance alone proves no human decision.

Align the decision search at `skills/spec-plan/SKILL.md:14` and
`packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/intent-writing.md:20`.
Neither route should use `auto`, dense or hybrid search for this procedure.

Replay `[AC-01]` through `[AC-03]` and inspect commands for model loading. Include the zero-hit lexical query
`적응형 개발에서 간단한 수정은 직접 해도 되나?` at `1aaef714d` with `--kind decision --namespace global --limit 0`.
Check `global/intent/adaptive-delegation` (`docs/direction/intents/delivery/adaptive-delegation.md:25`) against `SPEC-adaptive-shared-worktree` §1 and
`ADR-adaptive-host-discretion` §4. Allow less uniform runs. Remove the former ban on further delegation while retaining unaffected clauses
of `ADR-adaptive-kernel-recast` (`docs/decisions/records/2026-12/20261224-adaptive-host-discretion.md:80`).
Extend `packages/devkit-development/tests/integration/bundles/test_settled_decisions_lookup.py:104` and
`packages/devkit-docs/tests/integration/bundles/docs/test_intent_guidance.py:63` with the applicable cases.

## 3. Other responsibilities

| Responsibility | Reason to retain the current owner |
| --- | --- |
| Domain | `CAP-DOCS-documentation-ownership#protected-changes` still defines who can change a commitment. |
| Design and architecture | `CAP-DOCS-document-lookup#rule-seed` and `CAP-DOCS-document-lookup#citation-detail` supply the existing traversal. No stored result, command or component changes. |
| Operations | `CAP-DOCS-documentation-ownership#missing-source` already covers a missing basis. No recovery action changes. |
| Use cases, UX and decisions | Existing planning goals and interfaces remain. No change to the authority or delegation decisions under review. |
