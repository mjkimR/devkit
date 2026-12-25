---
id: MAT-request-ownership-current-state
title: Request ownership rules against current behavior
summary: "Which of the 67 drafted request ownership rules the commands and the agent instructions already follow at commit 6c7c964d3; the others the `shared-backlog` instruction lacks or states differently."
created_at: 2026-12-25
---

# [MAT-request-ownership-current-state] Request ownership rules against current behavior

One agent compared `MAT-request-ownership-rules` with the code, the capabilities and the `shared-backlog` instruction at
commit `6c7c964d3`. It read and searched; it ran no command and no test. A review found three wrong entries. After that every
rule whose text changed since the first draft was compared again, which moved two more, and a later
review one. Development repeats the comparison
for each rule before it lands.

## Current by command or check (16)

`one-owner`, `neutral-record`, `formal-by-default`, `visible-conflict`, `sdd-pickup`, `sdd-depth`,
`refused-sdd-pickup`, `protected-records`, `standalone-workspace`, `projected-graph`, `returned-is-inactive`,
`retained-outcome`, `unproven-completion`, `completion-proof`, `reserved-identities`, `session-reclassification`

## Current by text (28)

`no-invented-owner`, `reading-claims-nothing`, `capture`, `queue-on-decision`, `immediate-work`, `no-expiry`,
`unclaimed-before-change`, `provisional-candidate`, `no-forced-ref`, `other-checkouts`, `last-valid-owner`,
`fresh-task`, `adaptive-pickup`, `no-fallback-binding`, `original-task`, `unknown-outcome`, `pause-keeps-the-claim`,
`request-content`, `outgoing-prerequisites`, `incoming-prerequisites`, `milestone-membership`, `placement-on-return`,
`origin-is-history`, `explicit-return`, `one-successor`, `independent-successor`, `absence-is-no-delivery`,
`conflicting-evidence`

The Host checks the history and the return links that `conflicting-evidence` names
(`shared-backlog`, "Find work without claiming it" item 4 and "Publish each change" item 2). The document reader in
`packages/devkit-docs/src/devkit_docs/features/documents/models/workspace.py:107-143` sees present files only. That is a gap
of the reader and no reason to change the rule; Development records it as feedback.

## The instruction lacks the rule (17)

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
| `reported-refusal` | A report is required for a competing claim and an unknown outcome only |
| `open-feedback` | Feedback that arrives after the record is gone is not covered |
| `fixed-original` | No place for a change of scope |
| `no-reopening` | Not excluded; no check reports it |
| `authorized-disposition` | The limit of a split or replacement to untaken requests |
| `drop-of-taken-work` | The drop of taken work has no status and no rule about a successor |
| `ways-out` | Deferral, split and session work for taken requests are not covered |

## The instruction differs (6)

| Rule | Difference |
| --- | --- |
| `retry-reuses` | Matches original ID, revision, project and task instead of an identifier that survives rewritten commits; later changes are not mentioned |
| `retry-rebuilds` | Rebuilds if the source still owns the request; does not ask whether the history is complete |
| `resume-match` | Requires the checkpoint to match, also when none survives |
| `explicit-waiver` | Requires the waiver on transfer and retirement, not on an edit |
| `competing-claim` | No exception for an ordered change |
| `unchanged-history` | Exempts live feedback only, not an approved repair |

## Not verified

- Whether a command rewrites references in a live record as `protected-records` allows.
- How milestone members are counted in the code (`milestone-membership`).
- Whether starting a plan worktree checks an existing claim (`draft-claim`).
