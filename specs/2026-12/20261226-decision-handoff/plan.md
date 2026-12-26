---
id: PLAN-decision-handoff
spec: SPEC-decision-handoff
---

# Technical Plan: `SPEC-decision-handoff` Carry required decision sources into development

## 1. Constitution & Invariant Review

No conflict. Read these originals before the corresponding edit to `SPEC-decision-handoff` guidance.

| ID | Reading |
| --- | --- |
| AC-01 | `ADR-adaptive-host-discretion` §4, `ADR-decision-context` §4, `CAP-HARN-agent-guidance#recommended-in-adaptive-development` and `CAP-DLV-adaptive-development#governing-documents` |
| AC-02 | `ADR-human-decision-authority` §4 and `CAP-DLV-proposal-handoff` §4.2 |
| AC-03 | `ADR-intent-records` §4 and `CAP-DOCS-documentation-ownership#missing-source` and `CAP-DOCS-documentation-ownership#unresolved-authority` |
| AC-04 | `CAP-DLV-proposal-planning#moonshot-brief`, `CAP-HARN-agent-guidance#explicit-orchestration-unchanged`, `CAP-DIST-essential-bundle#active-delegation` and `CAP-DIST-essential-bundle#early-dispatch` |
| AC-05 | `ADR-decision-context` §4 and `CAP-HARN-agent-guidance#no-assumed-isolation` |
| AC-06 | `ADR-decision-discovery` §4 and `CAP-DLV-delivery-workflows#change-compared-with-the-human-decision` |

## 2. Architecture Overview & Impact

At `68db86384`, `body.py` still carries the body of Acceptance Criteria and `specs.py` places it in §4.
The approved scenarios survived. The preceding discovery change already covers consumer exceptions and lexical
retries. Reuse that lookup for missing effects. Keep the overlap, architecture and independent review checks.
The existing ID avoids a second index whose links could drift.

- US-1, AC-02 and AC-05. The proposal template and Planning reference supply the decision scenario under
  `CAP-DLV-proposal-planning`. The three spec skills maintain the chain under `CAP-DLV-delivery-workflows`.
- US-2, AC-01 and AC-03 through AC-06. The settled decisions context and delegation payload apply the original,
  check read access and route gaps under `CAP-HARN-agent-guidance`. Preserve the separate brief for `moonshot`.
- Design and domain. `DESIGN-proposal-handoff` and `INV-request-ownership` retain transfer, identity and ownership.
  No persisted format or code changes. Check the original scenario IDs against the rewritten Unit.
- Operations and architecture. `ARCH-04-delivery-strategy` §§4–5 and `ARCH-04-2-delivery-policy` retain stages,
  approvals and dispatch limits. Architecture search for settled decisions, discovery, acceptance criteria and
  moonshot found no conflicting requirement. Check both workflow definitions and existing Host recovery.
- Tests use `packages/devkit-development/tests/support/spec_support/bundle_text.py#raw`,
  `packages/devkit-dist/tests/support/distsupport/guidance.py#assert_rule` and the local
  `packages/devkit-development/tests/integration/bundles/test_settled_decisions_guidance.py#_section`.
  No shared helper or dependency needed.

## 6. Verification & Test Plan

| ID | Observable result |
| --- | --- |
| AC-01 | A fresh delegate opens the originals, then edits an ignored example. Inline and one-line delegation still work. Independent review rejects a required delegate and accepts an optional one. |
| AC-02 | Check direct and incomplete input at specification and the bugfix read before a failing reproduction, then Green. Skip an unrelated typo. |
| AC-03 | Withhold the affected edit on a missing source after restart, finish unrelated work and verify current rules, the report and repair on recovery. |
| AC-04 | Inspect the designer input for constraints without rationale or sources and check early dispatch, longer lookup and trivial action. |
| AC-05 | Compare the accepted criteria with §4, this plan and both tasks. Follow one reading directly and another in a fresh assignment. Record inputs and order of reads, edits and checks. |
| AC-06 | Withhold an uncovered effect on the same file until mapped. Verify one unchanged task without rediscovery, a bounded negative and an evidence gap. |

Compare the seven source assets with their pre-edit versions at `68db86384`. Count explicit instructions to open
the original on resumption. Run focused guidance tests and proposal handoff E2E, `just lint-check`, `just check`,
`just test-affected --base main` and `uv run devkit rules check --ci --base main`. Reuse results for unchanged
source and rerun the rules after record commits.

### Replay evidence

At `68db86384` none of the seven assets explicitly required reading the original on restart before editing.
At `51255dbb6` one shared procedure does. The first three template sections must match the generated scaffold
(`CAP-DLV-proposal-authoring#purpose-prompt`), so the annotated template puts the check in its lifecycle notes.
The Planning reference applies it to either starting point.

- The accepted handoff and rewritten spec each have the same six IDs. All nine task links resolved in both
  plan sections. On the direct path I read the AC-04 rule before replacing a full assignment in an ignored
  example with the goal, outcome, size and hard constraints. A check found no source, rationale or path.
  I had the Host handoff and Unit. This was a direct check with known inputs.
- For Task 2 a fresh agent received a standalone AC-01 and AC-03 assignment, project and host instructions,
  named files and command results. It reported no copied Planning history. At `51255dbb6` it followed the
  Unit links and opened the three ADR clauses and four capability rules before editing two ignored examples.
  No incoming replacement applied. Exact readback passed for inline work, one assignment line with governing
  IDs, conflict return and optional lookup. Required checks and truthful reporting remained explicit.
  The agent received the constraints in its brief. This tested execution after restart without assuming blindness.
- The second example named an absent Intent source. The agent observed `ENOENT` and held the mandatory
  delegate field. It corrected only a spelling error without another discovery pass. In a separate recovery
  probe I verified `ADR-adaptive-host-discretion` §4 and supplied a criterion, reading and check in the
  fixture spec, plan and assignment. I reopened the clause before writing a reproduction test.
  The required field failed with “inline submission blocked” and the optional field passed the same check.
  These were ignored fixtures, without a separate bugfix Unit or a change to project authority.
