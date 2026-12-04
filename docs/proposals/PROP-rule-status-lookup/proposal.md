---
id: PROP-rule-status-lookup
title: Computed rule status from contract markers, rule lookup and per-area status report
summary: Computes rule status from collected contract markers and in-text markers with no stored state, and adds a rule lookup and a per-area JSON status report generated at HEAD.
status: draft                         # draft | reviewing | accepted | rejected
created_at: 2026-12-03
target_area: capabilities/documents/
priority: high                        # critical | high | medium | low
size: M                               # S | M | L | XL (XL: would need two or more specs or task kinds; decompose before Planning)
planning_effort: medium               # low | medium | high (hint for Planning)
dev_effort: medium                    # low | medium | high (hint for Development)
milestone: MS-capability-contract-status
depends_on: [SPEC-contract-test-marker, PROP-planned-rule-markers]
boundaries:
  owns:
    - packages/devkit-docs/src/devkit_docs/
    - .devkit/architecture.toml
    - packages/devkit-docs/tests/
  excludes:
    - docs/decisions/
    - specs/
task_kind: feature                    # feature | bugfix: the spec follows sdd-spec-<task_kind>
decomposed_from: PROP-capability-contract-status
workflow: sdd-proposal
---

# [PROP-rule-status-lookup] Computed rule status from contract markers, rule lookup and per-area status report

## 1. Background & Hypothesis

This proposal is decomposed from the draft ~~PROP-capability-contract-status~~ (size XL, last present at 18da2c8dd). That draft found that
capability documents must describe current behavior only (`living-spec-writing`; spec constitution §2 calls `docs/`
"the Living Spec: the current capabilities"), so accepted direction lives in separate prose such as a proposal's or
spec's `target-docs.md`. An agent reading a capability cannot see what is accepted but not yet built, and links between
a rule, its decisions, its code and its verifying tests are loose and document-level. The Living Spec then held 59 CAP
documents (about 14k lines) with 654 bold-named numbered rules, only 33 of which cite their enforcing check.

With rule IDs, contract markers and in-text markers in place, an agent still has to assemble a rule's status,
decisions and evidence by hand. The parent also found CAP documents citing ADR IDs that do not exist, copied from CLI
examples, and code entrypoints that are document-level and churn too much at directory level to say which code serves
which rule.

Hypothesis (inherited): when each capability rule has a stable ID, evidence tests point at that ID, status is computed
from those tests and from a visible in-text marker, and accepted direction is written in place with that marker,
agents read one contract for both current behavior and the direction to stay compatible with, and evidence gaps become
measurable instead of anecdotal.

## 2. Technical Spike Questions

- **Q3'**: How do the lookup and the report obtain the collected-marker set (static scan or `pytest --collect-only`) so it matches what collection validates? (Replaces the parent's Q3 on obtaining test results, dropped by the user.) Shared between `SPEC-contract-test-marker` and `PROP-rule-status-lookup`; whichever plans first settles it.
- **Q5**: Which feature owns rule-level lookup (`docs show CAP-X#slug`) and the per-area status report, and which `feature_dependencies` edges in `.devkit/architecture.toml` that requires?

## 3. Proposed Design & Impact

Decided direction inherited from the parent (user), numbered as in the parent:

3. Rule status is computed, never hand-written: `implemented` when the rule has at least one existing, collected
   `contract` marker test; `unverified` when no such test exists; `planned` when the in-text planned marker is
   present. Only `partial` (for example a platform-limited rule) gets a short explicit marker. Test results are never
   fetched or stored: the base branch is trusted green through the CI and integration gates (user amendment).
4. No last-verified SHA is stored per rule; staleness is handled by the CI and integration gates that keep the base
   green and by the existing `drift-reconciliation` playbook.
7. ADR links are extracted from in-rule citations and filtered by existence; there is no per-rule decisions field.
   Entrypoints stay document-level by default, are optional per rule, and are file-level only.
8. A lookup (for example `devkit docs show CAP-X#slug`) assembles the rule text, the extracted ADRs with their
   status, the evidence tests listed by node ID without results, the entrypoints and the planned marker. A per-area
   status report is generated at HEAD as JSON, anchored to the commit and never stored (user amendment: no results).
9. The document-level capability `status` (`draft | active | deprecated`) keeps its lifecycle meaning, distinct from
   computed rule status.

Scope:

- Compute `implemented`, `unverified`, `planned` and `partial` with no stored state.
- `devkit docs show CAP-X#slug` assembles the rule text, existing in-rule ADR citations with their status, evidence
  tests as node IDs (no results), optional file-level entrypoints and the planned marker.
- A per-area JSON status report generated at HEAD, never stored.
- A `RULE-*` check for ADR citations that do not exist.
- The `feature_dependencies` edges the owning feature needs in `.devkit/architecture.toml`.

Sequencing: Depends on `SPEC-contract-test-marker` and `PROP-planned-rule-markers`. Precedes `PROP-reconcile-rule-evidence`.

Non-Goals:

- Hand-maintained status documents or status fields.
- Storing generated status reports, test results or per-rule verification SHAs.
- Blocking checks for planned rules without work.
- Usecase-derived status display in the viewer (deferred by the user; a later proposal may add it).
- Fetching, running or storing test results.

Transition cost is not a constraint (user).

## 4. Lifecycle & Retirement Criteria

- Decomposed from ~~PROP-capability-contract-status~~ into `MS-capability-contract-status`; the parent draft is deleted in
  the decomposition commit.
- On acceptance: `devkit spec proposal accept rule-status-lookup --by user` (after Planning, or `--direct` for an eligible draft)
  and handoff with `devkit spec proposal handoff rule-status-lookup`; decisions become ADRs at handoff.
- On rejection: no worker runs and status: rejected is never written on the base. One base commit deletes this
  proposal and keeps what is still useful (the rejection ADR when the rejection is lasting, research, open feedback,
  the prerequisite disposition), with the user's decision and reason as a decision sentence in its message (no quote);
  then devkit worktree finish plan-rule-status-lookup --discard deletes the Planning branch unmerged.
