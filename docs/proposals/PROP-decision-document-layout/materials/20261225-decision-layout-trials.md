---
id: MAT-decision-layout-trials
title: Reading decisions by subject and by kind
summary: "Two folder layouts yield the same passage reads for delegation, shared writing and a package addition. Physical browsing differs when a reader knows the subject but has no query tool."
created_at: 2026-12-25
---

# [MAT-decision-layout-trials] Reading decisions by subject and by kind

## Inputs

At `68dcde875140bc309de72988cfdc38b6372ea3b5`, `MS-human-decisions` distinguishes Adaptive
and explicit orchestration. The two source files contain 5,792 and 3,570 whitespace-separated
words. I counted these inclusive lines, retaining list numbers, Markdown and test references.

| Key | Exact source | Lines | Words |
| --- | --- | --- | ---: |
| A | `CAP-DLV-adaptive-development#host-discretion` | 113–115 | 47 |
| W | `CAP-DLV-adaptive-development#one-writer-per-file` | 116–117 | 35 |
| O | `CAP-DIST-essential-bundle#active-delegation` | 226–234 | 95 |
| U | `CAP-DIST-essential-bundle#unit-size` | 235–238 | 52 |

For the trial only, move W intact to an invariant document about concurrent writing.
Use the same illustrative choices and links in both trees. S, I and P below are sample passages,
one file each. They imply no adopted value, Intent format or new authority.

| Key | Passage |
| --- | --- |
| S | Preserve the freedom promised to each coordinator. |
| I | Keep the coordinator available for decisions during explicit orchestration. |
| P | Show the mobile reviewer the estimated duration before dispatch. |

No `docs/packages/` directory exists at this revision. Model registered packages mobile and web.
Compare physical homes under `docs/` (global) and `docs/packages/mobile/` (mobile).
The two identical filenames below are in separate roots.

| Passage | By kind | By subject |
| --- | --- | --- |
| S, global | `direction/steering/delegation.md` | `direction/delivery/delegation/steering.md` |
| I, global | `direction/intents/delivery/delegation.md` | `direction/delivery/delegation/intent.md` |
| P, mobile | `direction/steering/delegation.md` | `direction/delivery/delegation/steering.md` |
| W, global | `invariants/delivery/INV-writing.md` | `invariants/delivery/INV-writing.md` |

A stays under `capabilities/delivery/`. O and U stay together under `capabilities/distribution/`.
Both layouts keep `background/{glossary.md,glossary.yaml,ux-objects.md}` separate.
A cross-cutting value about cost can live at `direction/shared/cost/steering.md` in the
subject layout or `direction/steering/cost.md` in the kind layout.

## In-memory trial and replay

Set the answer key from the intended scopes before following links. Use the marked source passages only.
Adaptive follows delegation (S, A) and concurrent writing (W). Explicit orchestration follows delegation
(S, I, O, U). Mobile adopts explicit orchestration and adds P. Web has no addition.
For the third consumer, add a second Adaptive client with one adoption link.
Move the explicit feature to a new area called collaboration. Keep the subject homes fixed.
The table counts distinct source files consulted and the words delivered to a reader,
excluding identical routing metadata. These are passage budgets, not measurements of a working CLI,
model tokens or user search time.

| Entry | Expected and reached passages in each tree | Files / words by kind | Files / words by subject |
| --- | --- | ---: | ---: |
| Adaptive feature or delivery area before move, including writing | S A W | 3 / 89 | 3 / 89 |
| Writing invariant or writing subject | W | 1 / 35 | 1 / 35 |
| Explicit feature or distribution area before move | S I O U | 3 / 163 | 3 / 163 |
| Global delegation subject, grouped by applicability | S A I O U | 4 / 210 | 4 / 210 |
| Mobile adoption | S I O U P | 4 / 172 | 4 / 172 |
| Web adoption | S I O U | 3 / 163 | 3 / 163 |
| Third consumer | S A W | 3 / 89 | 3 / 89 |
| Collaboration area after move | S I O U | 3 / 163 | 3 / 163 |
| Distribution area after move | empty | 0 / 0 | 0 / 0 |

Reproduce by taking `len(" ".join(source.splitlines()[start-1:end]).split())` per rule,
and `len(passage.split())` for S, I and P. I ran an in-memory comparison of two path maps against the nine expected passage sets.
For each row, follow only the stated adoptions,
union the passage keys, count unique host files and sum each key once. In the live capability
arrangement W shares A's file, reducing the two Adaptive rows to two files with unchanged words.
At both roots and in both trees the exercise gave zero missed owners, wrong scopes or copied
statements. S remains once even across two consumers. A move changes the area result and leaves
the feature result intact. A new adopter inherits no other package's additions.

The projected query makes reading cost equal. Without the query, a reader in delivery/delegation who
wants both direction files visits one containing directory by subject and two by kind.
A reader who wants all project values has the reverse preference as subjects multiply.
These are directory counts for this example. Neither layout establishes authority.

## Counterexamples and limits

- A traversal of citations alone fails. `uv run devkit docs refs CAP-DIST-essential-bundle#unit-size`
  returns zero outgoing references. Incoming refs to `CAP-DLV-adaptive-development#host-discretion`
  returned nine documents, including two superseded ADRs among the first four. These counts precede
  this material. `ADR-adaptive-host-discretion` lines 38–42 have precise traces, but a reference
  cannot say whether the next clause is protected.
- Give U a missing target, then duplicate S within one scope. Both variants must flag incomplete
  coverage at the offending link. Grouping by filename alone would silently merge P with S.
  A citation of W in an unrelated example must contribute no adoption.
- Reader checks for Development include a local addition linked to a global choice, a sibling
  discretionary clause in the same rule, retirement, partial supersession, a moved passage and an
  unrelated package. The fixture classifications are inputs to the trial. The selection of real
  protected clauses needs owner evidence and human review where that evidence is absent.
