---
id: MAT-decision-layout-trials
title: Reading decisions by subject and by kind
summary: "Two folder layouts yield the same passage reads for delegation, shared writing and a package addition. Physical browsing differs when a reader knows the subject but has no query tool."
created_at: 2026-12-25
---

# [MAT-decision-layout-trials] Reading decisions by subject and by kind

## Inputs

At `68dcde875140bc309de72988cfdc38b6372ea3b5`, the human decisions plan distinguishes Adaptive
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

Use two independent inputs. The owner declares the subject and where the passage applies.
A feature declares the subjects it follows. These are fixture facts, independent of folder name.

| Owner passages | Subject | Applicability |
| --- | --- | --- |
| S | delegation | Every adopter |
| A | delegation | Adaptive only |
| I, O, U | delegation | Explicit orchestration only |
| W | writing | Every adopter |
| P | delegation | Mobile addition to explicit orchestration only |

Adaptive follows delegation and writing. Explicit orchestration follows delegation. Mobile and
web adopt the explicit feature. Add a third client of Adaptive with one adoption and move the
explicit feature from distribution to collaboration. Both subjects stay in delivery.

For a feature, take the subjects from its links and retain passages whose scope matches its
mode and package, including shared choices. For a subject include every mode within the selected
namespace. For an area take the union of its features and subjects it owns, grouping by mode.
The table counts distinct files and whitespace words in matching passages, excluding identical
routing metadata. These are passage budgets, not measurements of a working CLI or user search time.

Run each case in each layout with three arrangements. First keep all behavior in capabilities.
Then transfer W. Finally also transfer the complete fixture delegation rules A, O and U to a
single delegation invariant with their owner scopes intact. Both features then follow that
same invariant. This tests the accepted placement without assuming its implementation.
Both layouts gave the same results. Each file count cell follows the three arrangements in order.

| Entry | Expected and reached | Files by kind | Files by subject | Words |
| --- | --- | --- | --- | ---: |
| Adaptive feature | S A W | 2 / 3 / 3 | 2 / 3 / 3 | 89 |
| Delivery area before move | S A W I O U | 4 / 5 / 4 | 4 / 5 / 4 | 245 |
| Writing subject | W | 1 / 1 / 1 | 1 / 1 / 1 | 35 |
| Explicit feature | S I O U | 3 / 3 / 3 | 3 / 3 / 3 | 163 |
| Distribution area before move | S I O U | 3 / 3 / 3 | 3 / 3 / 3 | 163 |
| Global delegation subject | S A I O U | 4 / 4 / 3 | 4 / 4 / 3 | 210 |
| Mobile adoption | S I O U P | 4 / 4 / 4 | 4 / 4 / 4 | 172 |
| Web adoption | S I O U | 3 / 3 / 3 | 3 / 3 / 3 | 163 |
| Third consumer | S A W | 2 / 3 / 3 | 2 / 3 / 3 | 89 |
| Collaboration area after move | S I O U | 3 / 3 / 3 | 3 / 3 / 3 | 163 |
| Distribution area after move | empty | 0 / 0 / 0 | 0 / 0 / 0 | 0 |
| Delivery area after move | S A W I O U | 4 / 5 / 4 | 4 / 5 / 4 | 245 |

Reproduce by taking `len(" ".join(source.splitlines()[start-1:end]).split())` per rule
and `len(passage.split())` for S, I and P. Union the passage keys for each row, count
distinct owner files and sum each key once. In 72 in-memory comparisons there were no
missed owners or scope errors. No statement was copied. Removing I's scope gave 12 partial
results across both modes, three arrangements and two layouts. Both modes reported I as a
gap. Adaptive returned S A W and explicit returned S O U. Neither inherited the other mode.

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
