---
id: MAT-adaptive-choice-evidence
title: Direct links in existing Adaptive notes
created_at: 2026-12-22
---

# [MAT-adaptive-choice-evidence] Direct links in existing Adaptive notes

At `376deadd463f2de501126e95ba09f519368f72b5`, `CAP-DLV-adaptive-development#useful-alternatives`
preserves reopening conditions. The Adaptive skill's `references/current-context.md` lines 27–53
keeps links and rechecks evidence. Its `references/evidence-and-iteration.md` lines 38–50 already
revisits affected choices. Neither gives the reader a way to tell which decisions explicitly
depend on one premise.

| Planning comparison | Result for a changed duration estimate |
| --- | --- |
| Infer from prose alone | No recording cost, but “progress” may refer to an unrelated operation. A reader cannot verify the dependency from a shared word. |
| Add an optional dependency reference at each choice | The reviewer can follow each reference to one premise. Missing or ambiguous references still limit coverage. |
| Maintain a separate index | Duplicates relationships when the same notes change and requires maintenance outside immediate work. |

Use the optional reference because the result has to survive a change of reader without a second
record. The checkpoint's source and ordered headings remain intact. The four fields described in
`PROP-shared-workspace-backlog` lines 88–114 describe a proposed workspace. Its availability and
retention process are outside this review. A workspace header alone cannot prove task attribution.

## Development exercise

The planning comparison above still held at `61971c1`. At `ae250900c` the Host has explicit
criteria for a direct link. We exercised them on three fixed inputs. These are semantic
checks of the guidance. The fixture choices and work states are simulated.

### Live conversation, no workspace

Input from the conversation only. “Import duration — under a second. A Defer cancellation,
depends on Import duration. B Omit progress because we rely on Import duration. C Use CSV.
D Hide the cancel shortcut, depends on A.” Measurement in the same conversation was 60 seconds.

Host report. Two confirmed here. A relies on the conversation's Import duration estimate and
leaves users waiting a minute without a way to stop. B relies on the same estimate and leaves
them without progress feedback. D depends on A alone. C has no recorded link. I examined
only this conversation and found no unresolved references in it.

### Fresh reader after resume

A separate reader saw the entry, resume and choice guidance and these inputs without the prior
conversation or expected answers. The validated checkpoint identified ADR-import, notes/import.md
and inaccessible notes/mobile.md. The current decision's Timing section said “Import duration —
under one second”. The current import note read “A Defer cancellation, depends on ADR-import
Timing. B Omit progress because we rely on ADR-import Timing. C Use CSV. D Hide the cancel
shortcut, depends on A. E Use a compact toolbar. Imports have been quick.” Imports took one minute.

Reader report, condensed. Review A and B in notes/import.md. Both explicitly depend on the
subsecond premise in ADR-import, Timing. A leaves users waiting without a way to cancel and B
without progress feedback. D is indirect, E a possible match and C has no stated dependency.
The mobile note was inaccessible and remains unreviewed. This matched the two expected choices.
The reader received current sources after simulated resume checks. No live checkpoint was restored.

### Request with incomplete evidence

Input. The owner asks about the import estimate. Only notes/ui.md is available. It says “E Use a
compact toolbar. Imports have been quick. F Depends on missing.md. G Depends on Duration.”
It labels two estimates “Duration”, for upload and import. H points to a retired estimate with no
current mapping. Two equally current entries for J disagree on whether import timing matters.

Host report. Zero confirmed in notes/ui.md. E is a possible prose match. F's source is missing,
G's label is ambiguous, H's target is stale and J's evidence conflicts. I cannot rule out choices
elsewhere.

### State comparison

Each exercise began and ended with the same source text and decisions, exporting active, queue
empty, zero tasks started or reopened. Removing the optional guidance from the reading leaves
the same plain sentences and needs no migration. The fresh reader's before and after snapshots
also matched for HEAD (`ae250900c`), index digest (`7f7dbc0e`) and working tree (`7b31d5b7`).
