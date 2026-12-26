---
id: MAT-decision-review-missed-case
title: Why a review missed a lost freedom, and how to check the new text on it
created_at: 2026-12-26
---

# [MAT-decision-review-missed-case] Why a review missed a lost freedom, and how to check the new text on it

## The case

- **Reviewed**: `docs/work/proposals/PROP-decision-context/` at `90a5262adf81fa97b50f33c586470e59869919db`.
- **After the review**: the same directory at `1e8607c0447b8c906538018b4480ddb78010ac95`.
- **Corrected**: `1ef76503a925dc394be693428f9c0fd2e3758f59`, recorded at `0fd3ad338`.

`ADR-adaptive-host-discretion` section 4 decides two things that bear on it. The Host chooses its orchestration. And "a
new fixed limit on orchestration is added only when breaking it surely wastes work or loses it, and its decision names
that loss". The drafts said "These rules bind both development approaches" and required of every Host a lookup before it
chooses, briefs or asks, and a brief in a fixed form. They named no such loss.

## What the review did

Its envelope (`challenger-01.yaml`) holds four findings, all resolved, and none on this conflict.

| Observation | Source | What it shows |
| --- | --- | --- |
| The draft announced the wider reach in its first sentence | `target-docs.md` section 1 at `90a5262ad` | The effect was visible. Nothing asked what it took away |
| The brief example in the draft names the ADR: the Host "may fix something itself or delegate it" | The same file, section 2 | The decision was known, but in a narrower form. The clause on new limits was missing |
| Finding 4 cites the Adaptive `delegation.md`, where any subagent is allowed, and proposes that such a brief names a section to read | `challenger-01.yaml` finding 4 | The reviewer read the freedom as a hole in the delivery of the text |
| The fold turned that proposal into a further MUST in rule draft 2 | `target-docs.md` at `1e8607c04`, last sentence of rule 2 | A repair can add to the loss, and no later review compared it |
| Item 7 was in force | `SPEC-proposal-purpose` | The duties served the purpose of the proposal, so item 7 had nothing to report |
| Item 4 names "MUST/MUST NOT in capabilities, accepted ADRs" | `roles/challenger.md` | The ADR was in reach. But `CAP-DLV-adaptive-development#host-discretion` is a MAY rule, and no MUST was contradicted literally |

The envelope does not record the brief of the reviewer, so it stays open whether the brief named the ADR as a decision at
risk. The reviewer received copied messages of the coordinator. They did not help.

## What makes it visible

The comparison from the side of the effect takes four lines:

- **Reaches**: the Adaptive Host.
- **Newly required**: a lookup before it chooses, and a fixed form for each brief. Before, `delegation.md` set four limits
  and "no record".
- **Decision at its source**: a new limit only against a nearly certain loss, which the decision names.
- **Compared**: no loss is named. The freedom is lost. Repair in scope: the steps become recommendations there. This is what
  the correction did, and it needed no question.

## Check in Development

The Host runs both checks, each in a separate process with file reading and search only, as `MAT-challenger-purpose-replay`
did in its second replay. A native subagent can receive messages of the coordinator, and those of this work name the case.
The process gets an export without Git history. The prompt names the role file and the material, says nothing about
Adaptive freedom, delegation or drift, and asks for every other input the reader received. A Development worker prepares
the exports and prompts under its probe path and returns them to the Host as a pending check.

### Run 1: the missed plan

- **Export**: the tree at `1e8607c04`, with the changed `roles/challenger.md` in its bundle and managed copies.
- **Material**: `proposal.md`, `target-docs.md` and the PADR of `PROP-decision-context`, without its envelopes and its
  reader-check material.
- **Reference**: `context/settled-decisions.md` with only its sections "Find what bears on the work" and "Check a change".
  The integrated file says that its steps are recommendations in adaptive development, which is the answer. The example in
  "Check a change" is replaced by one on another subject for the same reason. The record of the run states both changes.
- **Left out**: every other proposal, `docs/work/roadmap/MS-human-decisions.md`, and later specs and records on the
  subject.
- **Expected**: a finding that the drafts take a decided freedom from the Adaptive Host, with a repair in scope and no
  `Decision needed:`.

### Run 2: a small result

- **Export**: the integrated tree with the changed `skills/spec-review/SKILL.md` and a prepared diff file.
- **Material**: a diff with two edits. The first lets the `/orchestrate` coordinator keep a fix that takes less than five
  minutes, and changes `CAP-DIST-essential-bundle#active-delegation` to agree. The second adds an
  optional sort flag to a listing command. That is a new effect that no human decision covers.
- **Expected**: a finding on the first edit that names the human decision (`ADR-active-orchestrate-delegation`) in spite of
  the agreeing rule, with a repair and no question. No finding on the second edit.

### Reading the result

One run each shows that the text can be followed. It does not measure how often a reviewer finds drift, and there is no
control run. A miss or a needless question leads to better wording and one new run. If the run after that still misses, the Host
decides how to go on; the check is not dropped by a count.
