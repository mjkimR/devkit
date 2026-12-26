# How the reading reaches the edit

Evidence for the original proposal of `SPEC-decision-handoff` at `28596e6c7`. The scout checked the stage order and proposed mapping
at `ea676cffe`. This is a source trace. Development verifies the actual read and resulting edit.

| Transition | Evidence | Failure to test |
| --- | --- | --- |
| Proposal to spec | `CAP-DLV-proposal-handoff` §4.2 and `packages/devkit-development/src/devkit_spec/features/proposals/services/body.py:148-154` | A reading under Proposed Design travels as optional notes. Give its scenario one H3 ID under Acceptance Criteria. |
| Rewrite | `packages/devkit-development/src/devkit_spec/features/proposals/usecases/specs.py:132-172` and the development bundle’s `skills/spec-specify/SKILL.md` §4 | The skeleton holds the clause but the author drops an exception when rewriting. Check the completed scenario against the original. |
| Plan to task | Development bundle’s `skills/spec-plan/SKILL.md` output sections 1 and 6 and `skills/spec-tasks/SKILL.md` child requirements | A task has an ID but no applicable reading or verification. Resolve both links by ID after rewriting the skeleton. |
| Bugfix | Development bundle’s `workflows/sdd-spec-bugfix.md:34-76` | The first governed edit may be the reproduction test. Map it at plan-tasks and retain Red before the fix. |
| Brief to edit | `CAP-DLV-delivery-roles#settled-decisions-in-leaf-briefs` and `MAT-decision-context-reader-check` | The brief summarizes a choice but prevents opening its source. Check the read boundary and observe the read before the edit. |

## Planning runner’s comparison

- **Minimal change.** Add an exact locator only to the existing brief. This is inexpensive for one dispatch,
  but the mapping disappears with the conversation. A direct developer also has no brief to follow.
- **Target structure.** Keep the obligation in the existing criterion and route by its ID. This costs one
  coverage check at rewrite and a reference in the plan, and requires no additional file format. The original
  still governs. Select this option because the purpose requires recovery without the planner.

The decision affects authored instructions only. The handoff implementation and the proposal’s acceptance
record need no change. No separate lookup method, staffing rule or workflow stage follows from this trace.

## Independent review

At `475b48b54` the challenger found that AC-03 covered a successful lookup only. Rechecked against
`ADR-intent-records` §4 and `CAP-DOCS-documentation-ownership#missing-source`. An unsuccessful lookup
leaves current rules and the commitment in force. AC-03 now checks that the report distinguishes a gap
from an actual read. `CAP-DOCS-documentation-ownership#unresolved-authority` governs an unjustified departure.
