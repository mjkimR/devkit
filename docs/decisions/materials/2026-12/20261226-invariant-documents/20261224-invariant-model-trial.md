---
id: MAT-invariant-model-trial
title: Trial of a TLA+ model for request ownership
summary: "Results of modelling the collected request ownership rules in TLA+ without the state table or the known gaps: which gaps the checker reported, which properties failed and what the model cannot show."
created_at: 2026-12-24
---

# [MAT-invariant-model-trial] Trial of a TLA+ model for request ownership

One agent received only the 54 collected rules, without the state and event table or the known gaps, and wrote two
modules. Sections 1 to 3 report that first version, which commit `d156b423e` holds. Sections 4 and 5 report the second
and third versions, which were not kept, and section 6 the final one in `request-ownership-model/`. The checker was TLC
2.19 from `tla2tools.jar` 1.7.4 (SHA-256 `936a262061c914694dfd669a543be24573c45d5aa0ff20a8b96b23d01e050e88`) on Java 24.
A second run of all 22 configurations of the first version gave the same outcomes. A separate reviewer compared the
modules with the rules.

## 1. Missing decisions

`Decisions.tla` gives each of 8 states and 50 events an outcome: allowed, refused, impossible, owned by another document,
undecided or in conflict. Allowed and refused cells must cite a rule. TLC printed 42 undecided cells and 3 conflicts.

It found all five gaps that the hand-written table had marked: a second session, return of a formal draft, completion
while paused, a drop of owned work and repair of a conflict. The table is therefore not needed as a separate document.

The reviewer reduced the cells to 12 questions for the rule owner:

1. May two live sessions of one task act, and when must a session read the published ref again?
2. Must every refused retry report?
3. Does a retry look for its own commit in the history or for the same state at the tip?
4. What happens to the workspace when a taken request is dropped?
5. May paused work complete without resuming?
6. Does a formal draft hold a task claim, and can it return to the queue?
7. Does `competing-claim` bind a return, drop or reclassification that the user orders?
8. Who approves the repair of a conflicting record, and what may change before it?
9. May a queued request be worked on or completed without taking it?
10. Who may edit the request text after an Adaptive pickup?
11. May only the user return work?
12. Must changes other than ownership also be published conditionally?

Questions 2, 3, 7 and 9 to 12 were not in the hand-written table.

## 2. Failing orders

`Ownership.tla` lets sessions in separate clones prepare, publish, lose an acknowledgment, crash and retry.

| Property | Shortest failure | Judgment |
| --- | --- | --- |
| A retry applies a change at most once | A session pauses and loses the acknowledgment. Another session of the task resumes. The retry pauses the work again | Depends on the reading of "its published state and commit". Holds if the retry looks for its own commit |
| No session works on an ended attempt | One session works while another session of the task completes or returns the attempt | Missing rule: nothing tells a working session when to read the ref again |
| An interrupted change is published or reported | A pickup loses to a drop, and its retry stops without a report | Missing rule: a report is required only for a competing claim or an unknown outcome |

One owner, no reopening, unchanged history, no work from a candidate and one successor hold for 3 sessions, 3 request
IDs, 4 changes and 1 fault (2,254,912 states, 47 seconds). Switching off the related rule breaks each of them.

## 3. What the result does not show

- **The model can differ from the rules.** The reviewer found cells whose cited rule does not decide them, undecided cells
  that a rule decides and impossible cells that can occur. TLC accepts all three.
- **Some passing properties are weak.** Each request has one record per ID in the model, so a leftover proposal beside a
  workspace cannot appear. The return and its successor are one step by construction.
- **The model says nothing about the code.** It publishes a change in one step. The known pickup defect, an interruption
  between two file writes, is therefore invisible.
- **Runs in parallel need their own `java.io.tmpdir`.** Three of 19 runs aborted while they shared one.

## 4. Second version, after the first 12 decisions

The user settled the 12 questions. The answers became 63 rules, and the model followed.

Question 1 became one rule, `landing-check`. Two sessions that both change the state of an
attempt collide in a Git merge. A session that lands only code merges without a conflict onto an attempt that another
session has returned; a throwaway repository confirmed this.

| | First version | Second version |
| --- | --- | --- |
| Undecided cells | 42 of 400 | 13 of 540 |
| Conflicts | 3 | 0 |
| Failing properties | 3 | 0, two of them under a stated reading |
| Rules switched off whose property then fails | 5 | 13 |

The three failing orders of section 2 no longer occur. A second run of all 25 configurations gave the same outcomes. The
largest passing run covers 3 sessions, 2 request IDs and 4 changes without a fault (929,888 states). Liveness was checked
with one session per task only.

The two properties under a stated reading were no landing on an ended attempt, which needs the check repeated when the
tip moves, and no work while paused, which holds only if landing is no work. The first went into the rule text. The
second is question 4 below.

The reviewer confirmed the repairs of the first version and found contradictions between the new and old rules. Six
wordings were corrected after the model ran: `capture`, `landing-check`, `competing-claim`, `reported-refusal`,
`request-content` and `fixed-original`. The third version includes them.

Questions left for the rule owner:

1. Are pause, return and drop the only exits from taken Adaptive work?
2. Which other changes may a user order from another task's session: pause, completion, takeover?
3. Must the adopting task claim its draft, where must the branch exist, and may another task claim it after release?
4. May finished work land while the workspace is paused?
5. May an approved repair change an ended attempt?

The model still cannot express repairs, edits, release of a draft claim or a change that lands and completes at once. It
assumes that a retry sees the complete history, which a shallow clone does not give.

## 5. Third version, after five more decisions

The user settled the five questions and confirmed `landing-check`. The rules grew to 65.

| | First | Second | Third |
| --- | --- | --- | --- |
| Undecided cells | 42 of 400 | 13 of 540 | 1 of 690 |
| Conflicts reported by TLC | 3 | 0 | 0 |
| Rules or guards switched off, each breaking its property | 5 | 13 | 20 |

The model gained claims of a draft through its plan branch, repair of a conflicting record, a landing that completes at
once and a retry with incomplete history. It then showed four failing orders:

| Failure | Repair |
| --- | --- |
| A session deletes a draft that another task claimed in the meantime, because a plan branch does not move the integration tip | `single-publication` also covers the observed plan branch |
| A claim is applied again after its branch was removed, because a removed branch leaves no trace | `retry-rebuilds`: a change that cannot be shown to be missing is reported |
| A retry in a shallow clone applies a pause again and undoes a resume | Same rule |
| A session works on locally until it reads that another session paused the workspace | Unavoidable between clones. `resume-before-work` judges local work by the ref last read, landing by the tip |

With the first three repairs the properties hold in all nine passing behaviour configurations. The largest explores two
sessions, four changes, one fault and one conflicting record (1,242,318 states). Liveness also holds for two sessions of
one task. The four `V_` configurations keep the failing readings on purpose. All 41 configurations ran on this version.

The reviewer found further contradictions in the wording. They were repaired in the rules.

Questions left for the rule owner:

1. Who may remove a stray or leftover plan branch? This is the undecided cell.
2. How is an ended attempt with a malformed marker repaired, and what if the dispute is whether it ended?
3. Does postponing a claimed draft release its claim?

## 6. Final version

The user settled the three questions. `MAT-request-ownership-rules` now has 67 rules: `leftover-branch` and
`disputed-end` are new, `approved-repair` and `draft-claim` changed.

| | First | Second | Third | Final |
| --- | --- | --- | --- | --- |
| Undecided cells | 42 of 400 | 13 of 540 | 1 of 690 | 0 of 836 |
| Conflicts reported by TLC | 3 | 0 | 0 | 0 |
| Rules or guards switched off, each breaking its property | 5 | 13 | 20 | 25 |

All 54 configurations gave the expected outcome:

| Configurations | Number | Outcome |
| --- | --- | --- |
| `Decisions` and `Holds_*` | 15 | pass |
| `Mut_*`, a rule or guard switched off | 25 | fail |
| `Probe_*`, a situation that must be reachable | 10 | fail, so it is reachable |
| `V_*`, a rejected reading | 4 | fail |

The largest passing run covers three sessions, three changes, one fault and one conflicting or disputed record
(2,494,304 states).

The answer to question 2 needed one condition more. If the user finds that a returned attempt never ended while its
successor is already published, the request has two owners. `Mut_disputedTwoOwners` shows this order. `disputed-end`
therefore keeps an attempt ended once its successor was published.

`Decisions.tla` also lost its three known faults: a leftover branch beside a disposed draft and a second pause are now
possible, and `capture` is no longer cited for ended attempts.

What the final version does not show:

- No reviewer has compared the last wordings with the model.
- `Ownership.tla` does not model edits, feedback, draft Planning or an unreadable ref over time. A disputed attempt that
  the user finds ended appears only in `Decisions.tla`.
- Several properties hold partly by construction, and the model says nothing about the code.
