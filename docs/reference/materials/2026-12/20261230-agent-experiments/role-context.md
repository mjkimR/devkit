---
id: MAT-role-context
title: "Role-specific development context and the cost of restoring instructions"
summary: "A seven-role SDD replay measures input savings, missed clauses and recovery costs. A separate lookup checks whether prior Knowledge informed the trial."
created_at: 2026-12-30
---

# [MAT-role-context] Role-specific development context and the cost of restoring instructions

## Baseline and denominators

At `ce33449ce`, a fresh SDD reader received 643 tokens from `uv run devkit get-context development`
and 2,191 from the SDD guide. Count the two strings separately with `o200k_base`.
The current workflow requires both reads and repeats them after context loss.
All shortened variants model hypothetical delivery changes.

A local check covered 93 devkit threads including experiments between December 29 UTC and December 30 at 14:20 KST.
Stored command outputs contained the constitution and guide in 30 threads.
Rollout tool responses contained both exact full inputs in 15 threads, including no Planning worker.
The matching criteria differ. Missing matches cannot establish skipped reads.
The replay assigns one reader to each role. This mix does not estimate production frequencies.

The fixed subtotal includes Codex delegate instructions and the assigned implementer, code-reviewer or Scout role file.
It also includes the spec skill for Host and spec-review for Reviewer.
System messages, agent guides outside these files, briefs, Steering, conditional reads and tool traffic remain unmeasured.

## Candidate comparison

Sum `common` by arm in `measurements/role-context.csv`. Add `fixed` once per reader to obtain `subtotal`.
The `complete` column checks full normalized instruction text. The `omissions` column checks the narrower rubric.

| Arm | Seven common inputs | Saved | Result |
|---|---:|---:|---|
| base | 19,838 | 0 | Current reads |
| a | 19,173 | 665 | Full wording retained |
| b | 19,041 | 797 | Routine checks passed |
| m | 17,315 | 2,523 | Three roles missed required passages |
| revised | 17,772 | 2,066 | Missing passages restored |
| combined | 17,173 | 2,665 | Formatting and revised selection passed routine checks |

A joined soft wraps for 80 tokens per reader and omitted four empty JSON fields for another 15.
Changing the response shape would require separate compatibility review.
B deferred session exceptions and template details, plus UX for Git.
The Moonshot design proposed selecting clauses by action and invalidating prior reads on change.
The replay supplied the assignment mode in advance. It tested only selection and restoration.

For settled Unit assignments, revised deferred intake, backlog, Adaptive selection, session exceptions and templates.
Scout and Git also deferred parts of shared-code guidance, classification, UX and reconciliation.
The measured input includes instructions to reload the original on uncertainty.
Host, Planning and Development kept every instruction.

| Role | Combined common input | Saved | Fixed text included, current to combined |
|---|---:|---:|---:|
| Host | 2,739 | 95 | 5,459 → 5,364 |
| Planning worker | 2,739 | 95 | 3,827 → 3,732 |
| Development worker | 2,739 | 95 | 5,015 → 4,920 |
| Implementer | 2,391 | 443 | 3,661 → 3,218 |
| Code reviewer | 2,391 | 443 | 5,573 → 5,130 |
| Scout | 2,087 | 747 | 4,207 → 3,460 |
| Git Operator | 2,087 | 747 | 4,734 → 3,987 |

Combined saved 13.43% of common input and 8.21% of the measured subtotal (32,476 to 29,811).
A separate Adaptive formatting control fell from 1,272 to 1,253 tokens. Role selection was tested only for SDD.

## Coverage and recovery

The rubric fixed 95 overlapping role and passage pairs before dispatch.
Read `measurements/role-coverage.csv` against one-based inclusive lines in
`packages/devkit-development/src/devkit_spec/bundles/development/bundle/context/sdd.md` at the trial revision.
Each check looks for ordered contiguous text after whitespace normalization.
The full constitution and fixed role instructions remained in scope.

M missed lines 59–67 for Reviewer, 59–60, 64–65 and 90–93 for Scout, and 51–58 and 90–93 for Git.
The gaps included active contracts, authority, decision changes and limits on planned or partial behavior.
Combined retained all 95 pairs. Both pinned sources were independently changed to check fallback.
All seven roles restored both inputs for nine supplied modes, giving 63 passing cases.
The modes covered unknown work, exceptions, sessions, reopened design, context loss, reassignment,
source changes, Adaptive routing and authority changes.

An early fallback saves zero. If a late discovery adds one extra full read, subtract 2,834 times its probability
from the saving per routine start. Ignore reloads that both arms need.
The break-even rates are 443/2,834 (15.63%) for Implementer and Reviewer and 747/2,834 (26.36%) for Scout and Git.
The replay did not measure those probabilities, detection of unannounced exceptions, routing overhead or task quality.

## Knowledge lookup

At the same revision, seven English queries used `uv run devkit docs search "<query>" --kind knowledge --limit 3`.
See `measurements/role-queries.csv` for intended pages and observed ranks.
The investigator knew the topics. Six intended pages ranked first.
`KN-lossless-agent-output` ranked second behind `KN-delivery-truncation`.
The seven opened pages cost 2,729 tokens excluding searches and source checks.
The investigator verified 14 cited headings across six Materials. Research costs sit outside the role subtotals.

A fresh Scout received a question about shortening parallel implementer instructions without missing exceptions
or overstating savings. It received no target IDs. See `measurements/role-scout.csv` for selected hits from
three searches with `--kind knowledge --limit 8 --explain`. The Scout followed the evidence into Materials.
`KN-parallel-reader-context` informed per-reader accounting. `KN-indirect-acceptance-clauses` motivated
the indirect checks that rejected M. `KN-delivery-truncation` informed the separate output comparisons.
This single assigned lookup leaves spontaneous retrieval by other roles unmeasured.
