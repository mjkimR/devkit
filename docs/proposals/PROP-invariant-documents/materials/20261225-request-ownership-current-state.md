---
id: MAT-request-ownership-current-state
title: Request ownership rules against current behavior
summary: "Which of the 67 drafted request ownership rules the commands and the agent instructions already follow at commit 6c7c964d3, which ones only the instruction lacks and which one needs a changed command."
created_at: 2026-12-25
---

# [MAT-request-ownership-current-state] Request ownership rules against current behavior

One agent compared `MAT-request-ownership-rules` with the code, the capabilities and the `shared-backlog` instruction at
commit `6c7c964d3`. It read and searched; it ran no command and no test. No second reviewer checked the result, so
Development repeats it for each rule before the rule lands.

## Current by command or check (16)

`one-owner`, `neutral-record`, `formal-by-default`, `visible-conflict`, `sdd-pickup`, `sdd-depth`, `refused-sdd-
pickup`, `protected-records`, `standalone-workspace`, `projected-graph`, `returned-is-inactive`, `retained-outcome`,
`unproven-completion`, `completion-proof`, `reserved-identities`, `session-reclassification`

## Current by text (32)

`no-invented-owner`, `reading-claims-nothing`, `capture`, `queue-on-decision`, `immediate-work`, `no-expiry`,
`unclaimed-before-change`, `provisional-candidate`, `no-forced-ref`, `other-checkouts`, `last-valid-owner`, `fresh-
task`, `adaptive-pickup`, `no-fallback-binding`, `original-task`, `resume-match`, `retry-rebuilds`, `unknown-outcome`,
`pause-keeps-the-claim`, `reported-refusal`, `request-content`, `outgoing-prerequisites`, `incoming-prerequisites`,
`explicit-waiver`, `milestone-membership`, `placement-on-return`, `origin-is-history`, `explicit-return`, `one-
successor`, `independent-successor`, `absence-is-no-delivery`, `authorized-disposition`

## The instruction lacks the rule (15)

| Rule | What is missing |
| --- | --- |
| `approved-repair` | No approval step for a repair; nothing says that an ended attempt stays ended |
| `disputed-end` | Not mentioned |
| `take-before-work` | Working on a queued request is not excluded |
| `single-publication` | The condition covers the integration tip, not the plan branch or a claim |
| `landing-check` | Not mentioned |
| `draft-claim` | No text says what claims a draft or that adoption claims nothing |
| `leftover-branch` | Not mentioned |
| `ordered-change` | No owner shown and no confirmation |
| `resume-before-work` | A resume is described, but work, landing and completion while paused are not excluded |
| `sessions-of-one-task` | Not mentioned |
| `open-feedback` | Feedback that arrives after the record is gone is not covered |
| `fixed-original` | No place for a change of scope |
| `no-reopening` | Not excluded; no check reports it |
| `drop-of-taken-work` | The drop of taken work has no status and no rule about a successor |
| `ways-out` | Deferral, split and session work for taken requests are not covered |

## The instruction differs (3)

| Rule | Difference |
| --- | --- |
| `retry-reuses` | Matches original ID, revision, project and task instead of an identifier that survives rewritten commits; later changes are not mentioned |
| `competing-claim` | No exception for an ordered change |
| `unchanged-history` | Exempts live feedback only, not an approved repair |

## A command differs (1)

`conflicting-evidence`: the reader checks the present files. It does not see from the history that a neutral record was
bound before, and it does not check the links between a returned attempt and its successor.
`packages/devkit-docs/src/devkit_docs/features/documents/models/workspace.py:107-143`

## Not verified

- Whether a command rewrites references in a live record as `protected-records` allows.
- How milestone members are counted in the code (`milestone-membership`).
- Whether starting a plan worktree checks an existing claim (`draft-claim`).
