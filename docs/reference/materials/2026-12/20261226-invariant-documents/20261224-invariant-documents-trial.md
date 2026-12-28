---
id: MAT-invariant-documents-trial
title: Trial of an invariant document for request ownership
summary: "Results of sorting, consolidating and querying the request ownership rules in one invariant document, with a judgment of each difference from the sources."
created_at: 2026-12-24
---

# [MAT-invariant-documents-trial] Trial of an invariant document for request ownership

The trial ran on the local branch `dev-invariant-trial`, started from `4893cffe6`. The corrected document is
`MAT-request-ownership-rules`. The reduced sources and the prototype of the document kind stay uncommitted in that
branch's worktree. All agents used the same model family.

## 1. Sorting (Q1)

An inventory found 352 statements about request ownership in 35 files. Two agents sorted them without seeing the source.
They agreed on 322 (91.5%, Cohen's kappa 0.84). Both called 210 statements behavior rules. Most disagreements concern
working steps that hold a condition, and required fields.

## 2. Length (Q2)

| | Removed words | Added words |
| --- | --- | --- |
| 14 source documents | 1,054 | 241 |
| New document, 54 rules and a table, after correction | 0 | 2,354 |

`docs/` grew by 1,541 words (1,304 before the corrections of section 4). 79 of the 210 agreed rules are in bundle text, which may not cite this repository's documents
(`CAP-DIST-content-packages`), so those restatements stay. Fourteen rule IDs disappeared. One accepted ADR cites three of
them, which `devkit rules check` reports as errors.

## 3. Finding rules (Q3)

Four agents answered the same 14 questions, two from the current documents and two from the trial documents. Two graders
scored anonymized answers from 0 to 2 per question, so 28 is the maximum.

| Documents | Grader 1 | Grader 2 | Wrong answers | Files opened | Tokens |
| --- | --- | --- | --- | --- | --- |
| Current, run 1 | 17 | 16 | 0 | 18 | 113,634 |
| Current, run 2 | 18 | 17 | 0 | 8, and about 8 through search output | 112,150 |
| Trial, run 1 | 17 | 16 | 1 | 10 | 92,620 |
| Trial, run 2 | 17 | 17 | 1 | 9 | 109,754 |

The totals show no gain. Both graders found the answer key strict on side facts, which compresses the scores.

Both answers marked wrong say that a completed attempt must not be reopened. The key marked this wrong because the
current documents do not decide it. The trial document does, so both agents applied its rule correctly. Counted as
fully correct, the trial runs score 19/18 and 19/19. The difference stays too small to show a gain.

## 4. Differences from the sources

A reviewer compared all 54 rules with their sources and found a difference in 8. A difference is not a defect by
itself, so each was judged by its effect, against the sources and the real commands in a disposable clone.

| Rule | Judgment | Effect | Correction |
| --- | --- | --- | --- |
| `no-reopening` | Decides an open case | Sources forbid reopening only from an old checkpoint. Setting a completed attempt back to `active` passes `devkit rules check` and blocks its dependents | Later work runs as new, linked work |
| `explicit-waiver` | Decides an open case | Sources require a waiver on transfer and retirement only. An edit can drop a prerequisite with no finding from the checks | Names the operations; excludes correction of a malformed reference |
| `resume-match` | Exposes a disagreement | One source requires the checkpoint to match, another omits it | Match the checkpoint if one survives |
| `conflicting-evidence` | Mistake, and exposes an ambiguity | Stopped every reader, while `devkit docs list` reports the record and continues; omitted a stripped binding | Stops only work on that record |
| `session-reclassification` | Mistake, and exposes an ambiguity | Omitted the conditions of `ADR-delivery-classification`. "Queued draft" means a formal draft, while `queued` marks a neutral request | Cites the conditions and names the status |
| `origin-is-history` | Mistake | Denied that `pickup.yaml` proves completion, while readiness requires its outcome and verification | Separates origin fields from completion fields |
| `unknown-outcome` | Mistake | Omitted "stop" | Restored |
| `protected-records` | Mistake | Allowed a command to do nothing silently instead of refusing | Operations refuse, cleanup skips |

So 2 rules decide open cases, 1 exposes a disagreement and 5 were mistakes, 2 of which also expose an ambiguity. All
could be corrected in a sentence or two. The two decisions need the user's confirmation before they count as rules.

The corrections needed care themselves. The first round left or introduced mistakes in five rules, among them an omitted
condition; a second review found two smaller ones. The last corrections, to `retained-outcome`, `retry-reuses`,
`retry-rebuilds` and two notes of the table, had no further review. Four kinds of table cell that cited a wrong rule and
two `gap` cells that a source decides were corrected too.

The second review also found a gap in the sources: a retry compares original ID, source revision, project and task, which
an unpublished pause, return or completion matches as well. The draft now compares the published state for these.

## 5. Gaps found in the current rules

The table exposed three gaps that the review confirmed: returning a formal draft to the queue, completing a paused
workspace, and who may repair conflicting records. A fourth is confirmed in part: whether two sessions of one task may
run at once and how a running one learns of a return.

## 6. Prototype of the kind

Listing, resolving, searching, rule IDs, `contract` links, `devkit docs evidence` and `devkit docs show` work for `INV`
documents, and a capability can follow them through `invariants:`. The change is 21 files with 214 insertions and 59
deletions, plus a template and a test file. Open points:

- `INV-1001` in prose reads as an unresolved document ID, so the prefix collides with invoice numbers.
- Area counts and scoped evidence sources see capability rules only.
- The frontend checks did not run.

## 7. Limits

One subject, two runs per condition and one model family. No person's reading was measured. The table was written by the
same agent as the rules.
