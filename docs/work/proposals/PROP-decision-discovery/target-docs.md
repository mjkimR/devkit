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

1. **Evidence for applicability**: WHEN citing a human decision as authority for an effect, agents MUST ground
   that claim in the applicable clause in force for the affected actor, entry and scope.
2. **Limits of a negative finding**: WHEN reporting that no decision applies, agents MUST limit that conclusion
   to the scope whose owners, sources and relevant exceptions they verified.

Keep `CAP-DOCS-documentation-ownership#steering-values`, `CAP-DOCS-documentation-ownership#source-before-record`
and `CAP-DOCS-documentation-ownership#unresolved-authority` as the authorities for priority, conflicts and escalation.

### CAP-HARN-agent-guidance

1. **Discovery by effect**: WHEN `CAP-HARN-agent-guidance#decisions-before-choices` applies, SDD guidance MUST
   direct the planner to trace each affected feature to its governing clauses and consumer exceptions independently
   of search ranking.
2. **Supplementary search**: WHEN the settled decision procedure uses word search, the guidance MUST specify
   `--mode lexical` on each such search, including retries.
3. **Incomplete discovery**: IF SDD discovery leaves an owner, source, replacement or relevant page unchecked,
   THEN the guidance MUST direct the planner to identify the unresolved effect and missing evidence.

In **Discovery by effect**, include relevant records the owner did not adopt even when no user question is pending.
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

Replay `[AC-01]` through `[AC-04]` and inspect commands for model loading. Include the zero-hit lexical query
`적응형 개발에서 간단한 수정은 직접 해도 되나?` at `adae79855` with `--kind decision --mode lexical --namespace global --limit 0`.
Check `global/intent/adaptive-delegation` (`docs/direction/intents/delivery/adaptive-delegation.md:25`) against `SPEC-adaptive-shared-worktree` §1 and
`ADR-adaptive-host-discretion` §4. Allow less uniform runs. Disregard the replaced ban on further delegation while retaining unaffected clauses
of `ADR-adaptive-kernel-recast` (`docs/decisions/records/2026-12/20261224-adaptive-host-discretion.md:80`).
Extend `packages/devkit-development/tests/integration/bundles/test_settled_decisions_lookup.py:104` and
`packages/devkit-docs/tests/integration/bundles/docs/test_intent_guidance.py:63` with the applicable cases.

Extract the actual lookup commands from all three assets. Exercise the model available and unavailable paths
with a spy on the loader used by `SearchIndex`. Require zero calls even on retries. Extend the unadopted Intent fixture with
a lexical miss and no pending question. Exercise both an area match and an area-free record with an unknown
subject key. Check the summaries and basis directly before a negative finding or a brief.
Preserve the separate pre-question listing in `SPEC-decision-review` [AC-09]. Add the missing source,
incomplete page and partial replacement cases. Compare the actor, entry,
clause, protected outcome, cost, exceptions and open choices for each paired replay. Review the actual brief and
both cumulative edits in [AC-02]. Keep these observations in the verification evidence, without a new record format.

## 3. Other responsibilities

| Responsibility | Reason to retain the current owner |
| --- | --- |
| Domain | `CAP-DOCS-documentation-ownership#protected-changes` still defines who can change a commitment. |
| Design and architecture | `CAP-DOCS-document-lookup#rule-seed` and `CAP-DOCS-document-lookup#citation-detail` supply the existing traversal. No stored result, command or component changes. |
| Operations | `CAP-DOCS-documentation-ownership#missing-source` already covers a missing basis. No recovery action changes. |
| Use cases and UX | Existing planning goals and interfaces remain. No screens change. |
| Decisions | Promote `PADR-decision-discovery` at handoff. Replace its draft references with the delivered rule IDs in Development. Keep all existing authority and delegation decisions. |

Architecture search covered decision lookup, settled decisions, delegation, Steering, Intent, graph paths,
search modes and embeddings. `ARCH-05-2-components` keeps the existing document commands and bundle owners.
The role limits, gates and reporting duties in `ARCH-04-delivery-strategy` and `ARCH-04-2-delivery-policy`
stay in force. The procedure changes no library output or milestone lifecycle.
