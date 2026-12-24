---
id: MAT-invariant-model-trial
title: Trial of a TLA+ model for request ownership
summary: "Results of modelling the collected request ownership rules in TLA+ without the state table or the known gaps: which gaps the checker reported, which properties failed and what the model cannot show."
created_at: 2026-12-24
---

# [MAT-invariant-model-trial] Trial of a TLA+ model for request ownership

One agent received only the 54 rules of `MAT-request-ownership-rules`, without the state and event table or the known gaps, and wrote the two
modules in `request-ownership-model/`. The checker was TLC 2.19 from `tla2tools.jar` 1.7.4 (SHA-256
`936a262061c914694dfd669a543be24573c45d5aa0ff20a8b96b23d01e050e88`) on Java 24. A second run of all 22 configurations
gave the same outcomes. A separate reviewer compared the modules with the rules.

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

The modules are kept as written, with the reviewer's findings unrepaired.
