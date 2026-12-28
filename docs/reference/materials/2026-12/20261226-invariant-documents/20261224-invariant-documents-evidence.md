---
id: MAT-invariant-documents-evidence
title: Evidence for invariant documents
summary: "Where the request ownership rules are stated, a sample of capability rules by nature, and what two state-space trials found and missed."
created_at: 2026-12-24
---

# [MAT-invariant-documents-evidence] Evidence for invariant documents

All counts, paths and results are from commit `c1514f28d`.

## 1. Rules of one subject in several owners

Who owns a backlog request, and how it changes hands, is one subject. Its rules are stated in these places:

| Place | What it states |
| --- | --- |
| `CAP-DLV-proposal-handoff#adaptive-transfer` | The transfer and the retirement of the proposal land in one change |
| `CAP-DLV-proposal-handoff#return-to-queue` | A return links one fresh successor |
| `CAP-DLV-proposal-handoff#retry-identity` | A retry reuses a match on original ID, revision, project and task |
| `CAP-DLV-delivery-workflows#neutral-pickup` | Pickup resolves one fresh task before binding |
| `CAP-DLV-proposal-planning#backlog-changes-only-a-draft-not-in-planning` | A change needs a published unclaimed source |
| `CAP-DLV-backlog-and-milestones#retirement-safety` | The last valid owner stays until every fact has a destination |
| `CAP-DOCS-document-lookup#former-request-lookup` | A retired request is found through its pickup origin |
| `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/shared-backlog.md:57-90` | Competing claims, publication and interruption, mixed with the procedure |
| `DESIGN-proposal-handoff` | The write order of the evidence and the anchor |

A separate comparison covered proposal acceptance and handoff, the specification workflow stages and the ownership of
synchronized files. It found restatements and no contradiction.

## 2. Capability rules

`uv run devkit docs evidence` reports 1125 capability rules, of which 805 have a counted test link. A link proves that
a test names the rule. It does not show that the rules agree with each other.

One agent classified 63 rules by nature: 7 at even intervals from the sorted IDs of each of 9 areas. The areas have
unequal sizes, so the counts are no estimate for the repository.

| Nature | Rules |
| --- | --- |
| Relations and structure | 20 |
| Input, output and format | 14 |
| Condition combinations and precedence | 11 |
| State, order and recovery | 10 |
| Judgment | 4 |
| Numbers and limits | 2 |
| Laws of a pure function | 2 |

Eight assignments were ambiguous.

## 3. Trial: request ownership

A breadth-first search in standard-library Python explored a model written from the rule text. No TLA+ tool ran.

| Model | States | Result |
| --- | --- | --- |
| Two tasks, one session each | 1,590 | All properties hold |
| Three tasks, three requests | 371,020 (7.1 s) | All properties hold |
| Three deliberately broken variants | 1,302 to 1,904 | Each fails a property |
| A second session of the same task | 29,318 | Two tasks act as owner of one request |

The last trace runs as follows. Task A publishes its claim, and a second session of A resumes it. The first session
returns the request, and task B takes the successor. The second session of A keeps working. The rule text does not say
whether a second session may run or how it learns of a return. The trace was not reproduced against the code.

Writing the model left six questions that the rule text does not answer, among them which leftover file a retry removes
first and whether the evidence must be durable before the anchor changes.

A separate trial ran the real command and killed the process between its two writes. In that checkout the same task
then gets `SPEC_PROPOSAL_INVALID` on every retry, and the printed fix names `proposal.md` instead of the leftover
`materials/pickup.yaml`. A fresh worktree adopts normally. The rule model cannot show this defect, because the code and
not the rule is wrong. Reading `packages/devkit-development/src/devkit_spec/features/proposals/services/adoption.py:117-136`
found it.

## 4. Trial: wave state

A script ran the state derivation of the `spec-orchestrate` skill's `references/recovery.md` over all 43,669 sequences
of up to two entries for each of three waves.

- The derived states match the text in every sequence.
- Completion requires only a current `green` entry of the final wave. After waves 1, 2 and 3 are `green` and wave 2 is
  held again, the final wave still reads `green`. None of the 35 journals in `specs/` contains this sequence.
- The text does not say whether a prerequisite means the direct one or every earlier wave.

Plain enumeration was enough for this subject.

## 5. Reading of the trials

- Both trials found gaps in the rule text, and much of that came from writing the rules down exactly.
- A model checks the rules against each other. Tests check the code against the rules. Neither replaces the other.
- The models and their expected results were written by the same agents that read the rules, so shared misreadings
  remain possible.

## 6. Cost of a document kind

Kinds are a closed list: `packages/devkit-docs/src/devkit_docs/features/documents/models/kinds.py:26-45` defines them and
`validate` rejects a table that differs. A bundle or a project cannot add one. Commit `97518c2ae` added the design,
domain and operations kinds together in 56 files with 1118 insertions.

Rule IDs and test links accept only capabilities:
`packages/devkit-docs/src/devkit_docs/features/governance/usecases/capability_rule_ids.py:69` and
`packages/devkit-docs/src/devkit_docs/features/evidence/usecases/report.py:183-198`.
