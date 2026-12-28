---
id: MAT-purpose-statement-sample
created_at: 2026-12-26
---

# [MAT-purpose-statement-sample] How delivered proposals state their purpose

## Sample and method

Git history at `abf513bef` holds 205 proposals whose `proposal.md` was deleted and whose slug has a spec in `specs/`.
They were ordered by the date of the commit that deleted them, newest first, and every 13th was read. For each of the 16, the reading covered the
first 1300 characters of the first H2 section, as last present before the deletion, and the opening of the spec.

Limits: one reader judged them. A purpose stated later in a proposal is not counted. The sample shows how openings are
written, not whether a missing purpose caused a wrong result.

## Openings

| Opening says | Proposals |
| --- | --- |
| Who benefits and what improves for them (4) | `purpose-grouped-docs`, `adaptive-parallel-exploration`, `contract-evidence-platform`, `viewer-decision-supersession` |
| What improves, not for whom (7) | `oss-dispatch-feasibility`, `host-only-delivery-model`, `linter-change-notices`, `proposal-scaffold-and-handoff-pointers`, `workflow-record-auto-commit`, `seeded-paths-in-boundaries`, `snapshot-scoped-rules` |
| Neither (5) | `living-spec-guidance-cleanup`, `formal-document-templates`, `selective-package-releases`, `exact-playbook-get`, `envelope-record-gaps` |

## What helped

- `viewer-decision-supersession`: the change "lets a reader judge a decision's state on one page". It names the reader
  and the result, so a page that lists links but still sends the reader to other pages is recognizably wrong.
- `snapshot-scoped-rules`: "cutting commit gate latency by ~65 % on non-Python commits without missing
  deletion-induced violations". The second half says what would miss the point.
- `linter-change-notices`: timely guidance "without creating unresolved violations, approval requests or maintenance
  obligations". Again the excluded result carries the intent.

## What was filler or missing

- `living-spec-guidance-cleanup`: the hypothesis says a cleanup pass "aligns every surface" with the model. It restates
  the solution and has no uncertain outcome.
- `proposal-scaffold-and-handoff-pointers`: the hypothesis restates the two fixes.
- `exact-playbook-get`: the opening says the scheduled jobs milestone requires the entrypoint. A reader needs the milestone to
  learn why.
- `envelope-record-gaps`: the first section lists feedback IDs. The reason follows later.
- No opening needed a separate statement of why the change matters now. Where urgency appears, it is part of the problem.

## What the handoff keeps

- In 15 of the 205 proposals, text stands before the first H2. The handoff carries such text to the start of the spec's
  problem statement (`carry_proposal_body` in
  `packages/devkit-development/src/devkit_spec/features/proposals/services/body.py`).
- None of the 205 has an H2 that names a purpose or goal. Four H2 headings contain "Outcome" and report results.
- The carried text is a draft. The final spec of `purpose-grouped-docs` opens with a pointer to its decision and
  blueprint, and the expected improvement of the proposal is no longer stated there as a goal.

## Check with a fresh reader

One reader was given only `proposal.md` of `SPEC-proposal-purpose` at `e53be0be6`. It named the requester as the person
who benefits and the requested improvement as the result. It judged four later changes as intended: replacing the
paragraph with a milestone link and requiring confirmation both miss the purpose, dropping the `challenger` item weakens
it, and shortening the prompt is neutral.

It could not tell whether unmarked text was the requester's, so the proposal now says so. Its first answer to "what would
miss the point" was a purpose that an agent inferred wrongly. Later reviews cannot find that, and only showing the
paragraph to the user covers it. One reader and one proposal show that the format can be read, not how often it helps.

## Conclusion for the prompt

Ask for the beneficiary, the improvement and the result that would miss the point. Ask for a hypothesis only where the
outcome is uncertain. Leave out urgency and the milestone.
