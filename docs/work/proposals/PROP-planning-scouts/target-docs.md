---
id: PROP-planning-scouts-target
title: Target Living Spec Structure for PROP-planning-scouts
status: draft
proposal: PROP-planning-scouts
created_at: 2026-12-26
targets:
  - file: docs/behavior/capabilities/delivery/CAP-DLV-proposal-planning.md
  - file: docs/behavior/capabilities/harness/CAP-HARN-agent-guidance.md
---

# [Blueprint] PROP-planning-scouts — Delegate decision discovery during Planning

## 1. Capability rule drafts

### `CAP-DLV-proposal-planning`

1. **Decision lookup brief**: WHEN delegating decision discovery, the Planning runner SHOULD give each
   read-only Scout one question bounded by entry, affected work and evidence needed.
2. **Counterexample**: WHEN testing a general mandate, the runner SHOULD ask which permitted case it would prevent.
3. **Scout evidence**: WHEN returning decision evidence, the Scout MUST identify the decisive source and clause,
   its scope, why it matters, exceptions and unchecked scope in the Scout envelope.
4. **Verification before reliance**: WHEN a finding could change the proposed direction, the Host MUST verify
   the original clause against the combined effect of the proposed changes before relying on it.
5. **Unresolved evidence**: IF missing or conflicting evidence could change a choice, THEN the runner MUST
   leave that choice open until resolved.
6. **Planning only**: WHEN Planning ends, the runner MUST leave Development independent of live discovery agents.

### `CAP-HARN-agent-guidance` if early discovery is selected

1. **Timing of decision lookup**: Replaces **Decisions before choices**. WHEN SDD work leaves a choice a person
   could care about, the Host MUST establish purpose and applicable settled decisions before briefing any worker
   or support role except a read-only Planning Scout investigating that choice.
2. **Before choosing**: WHEN such a choice arises, the Host SHOULD establish both before choosing an approach
   or asking the user about a trade-off.
3. **Decisions for discovery**: Replaces **Purpose and decisions in a brief**. WHEN briefing an SDD delegate
   other than `moonshot`, the caller MUST give the purpose and list under **Do not re-ask** every applicable decision
   with its scope, open choices and source, excluding unrelated decisions.
   For the read-only discovery brief alone, this covers decisions already known.
4. **Open question**: WHEN briefing the Scout before discovery is complete, the caller MUST identify the outstanding
   question and the scope already checked.

On delivery, apply each replacement in place under the original bold name and drop the `Replaces` sentence.
This preserves `CAP-HARN-agent-guidance#decisions-before-choices` and
`CAP-HARN-agent-guidance#purpose-and-decisions-in-a-brief`
(`docs/behavior/capabilities/harness/CAP-HARN-agent-guidance.md:145` and
`docs/behavior/capabilities/harness/CAP-HARN-agent-guidance.md:149`).
If the ordinary timing suffices, omit these drafts and remove this target. Before changing the timing, record a PADR superseding only the affected clauses of
`ADR-decision-context` §4 (`docs/decisions/records/2026-12/20261226-decision-context.md:68`).

## 2. Guidance and verification

Update `roles/scout.md`, `skills/spec/references/planning.md` and `context/settled-decisions.md` under
`packages/devkit-development/src/devkit_spec/bundles/development/bundle/`.
Test the brief and return against the proposal examples. Keep the Host’s lookup before dispatch unless the
exception takes effect. Contrast a completed empty search with an inaccessible
source (`packages/devkit-development/src/devkit_spec/bundles/development/bundle/roles/scout.md:22`).

Preserve these limits in the trial and guidance.

- `CAP-DLV-delivery-workflows` (`docs/behavior/capabilities/delivery/CAP-DLV-delivery-workflows.md:220`) keeps
  questions only at `low`, evidence-driven scouting at `medium`, incoming references for every affected capability
  and ADR at `high`, and required challenger passes at `medium` and `high`.
- `CAP-DLV-delivery-roles` (`docs/behavior/capabilities/delivery/CAP-DLV-delivery-roles.md:135` and
  `docs/behavior/capabilities/delivery/CAP-DLV-delivery-roles.md:320`) limits SDD to Host → activity worker → leaf.
  Test direct dispatch without nesting and `needs_input` when required isolation is unavailable.
- Under explicit `/orchestrate`, delegate longer lookups. A specialist directing Scouts requires a user request
  for leads and available depth. See `CAP-HARN-agent-guidance#explicit-orchestration-unchanged`
  (`docs/behavior/capabilities/harness/CAP-HARN-agent-guidance.md:178`) and
  `CAP-DIST-essential-bundle#leads-on-request` (`docs/behavior/capabilities/distribution/CAP-DIST-essential-bundle.md:280`).

## 3. Other responsibilities

The Scout remains a read-only evidence provider (`packages/devkit-development/src/devkit_spec/bundles/development/bundle/roles/scout.md:8`).
Domain roles, architecture and user interactions stay unchanged. The same envelope and isolation fallback
cover design and operations. No new persistent format, recovery procedure, screen or use case is needed.
