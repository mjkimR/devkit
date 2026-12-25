---
id: MAT-authority-cases
title: Who can change a recovery decision
summary: "Worked cases compare owner references with explicit limits on changes to behavior and discretion, under current capability ownership and a proposed transfer."
created_at: 2026-12-25
---

# [MAT-authority-cases] Who can change a recovery decision

## Method and evidence

At `68dcde875140bc309de72988cfdc38b6372ea3b5`, compare the effect of each change against
the governing choice. Read the same case first with a capability owner and again with the
whole subject moved. These are worked judgments for independent readers to reproduce.
They do not measure reader agreement or execute a model.

- `CAP-DLV-adaptive-development` under Product notes and resume establishes the current
  distinction between a pause and a return. `ADR-shared-request-ownership` requires one
  validated publication. The Adaptive resume procedure (`current-context.md`, Resume)
  calls `shared-backlog`. Its Pause, return or finish section requires a checkpoint
  match before a paused workspace becomes active. The first two rows apply today
  except where the trial adds an explicit qualification.
- `PROP-invariant-documents` was accepted with no matching Development branch at inspection.
  `PADR-invariant-documents` and `PADR-invariant-models` describe complete subject transfer
  and the model as evidence. `MAT-request-ownership-rules` under Continuing or retrying
  and `PADR-request-ownership-cases` clauses 3, 5, 7 and 8 supply the trial cases.
  Apply their additional conditions only in the trial, under either owner.

| Change or evidence | Expected judgment | What would change the answer |
| --- | --- | --- |
| Resume a paused workspace for its owning task | Match project, original task, source, assignments and checkpoint. A conflicting checkpoint blocks resumption in both readings. The trial explicitly qualifies the checkpoint check with “if one survives” and requires a published resume before work. | A verified match permits resumption. Choosing how to compare equivalent evidence is delegated. |
| Another session tries to resume after published return | Preserve the ended attempt. Pick up the successor as a fresh task. | A faster recovery preference cannot reopen it. A pause would be a different case. |
| Records dispute the end, but a validated successor exists | A successor holds the remaining scope. Keeping its predecessor open would give two owners, so the predecessor ended. This consequence follows even if the predecessor record is stale. | Without decisive evidence, keep the disputed records intact and refer the dispute to the user. Determining the end does not authorize repairs. |
| Remove confirmation on a return ordered from another task | Clause 5 preserves one confirmation showing the owner. Single ownership alone would also permit silent transfer. The person selected the safeguard, so an agent cannot derive its removal. | A human revision to that safeguard would change the governing choice. Passing a model alone cannot. |

## Project limits and package latency

Assume the project owner delegates local reversible caching up to 50 MiB in existing
memory, with no new charge. A package may choose a smaller budget and favor speed within
it. The figures are illustrative.

- A 20 MiB cache that can be disabled immediately fits a 30 MiB package limit. A glossary
  definition of "fast" does not change either limit.
- A 40 MiB cache fits the project but exceeds this package's limit. The package decision
  controls that narrower choice. A package promise to cover a storage subscription does
  not lift the project limit.
- A recurring storage charge creates exposure even if the cache can be disabled. Name the
  payer, amount, renewal and cancellation terms. Keep the free option while seeking any
  required decision. A single recovery could use a nonrenewing allocation if the project
  owner explicitly authorizes that recovery, payer and maximum charge. Record the expiry
  and teardown with that task. The spent amount cannot be undone. A second recovery
  still has the original limit.

## Protected discretion

`ADR-adaptive-host-discretion` lets the Host handle a small fix directly or delegate.
Choosing delegation twice is allowed. Approving both plans still leaves direct work
available. Requiring delegation for the next small fix would remove that freedom.
In contrast, `ADR-active-orchestrate-delegation` governs explicit orchestration with
subagents available. A general exemption for small fixes would weaken that commitment.
No direction follows from the fact that both concern delegation.

## Planning comparison

| Option considered by Planning | Result and cost |
| --- | --- |
| Minimal change, keep owner links and examples alone | Finds the pause rule. A link to the whole decision covers both clauses 5 and 8, whose bases differ. It leaves the human choice and inference to reconstruct on each change. |
| Add a short explanation at the owner only where needed | A reader can follow the relevant clause or premise and see the applicable limit. A move carries the explanation. One review of meaning remains necessary. |
| Assign authority by document or keep a separate classification table | A single value fails the two clauses. A separate editable table repeats the same decision and can drift on transfer. |

The second option meets the scope and preservation goals without a required label.
A clause reference already giving the answer needs no extra words.
