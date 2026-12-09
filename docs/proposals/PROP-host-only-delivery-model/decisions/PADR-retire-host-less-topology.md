---
id: PADR-retire-host-less-topology
title: Retire the Host-less pipeline topology
summary: 'For devkit SDD delivery, we retire the cloud-pr mode, the Cloud Agent role and Host-less runner guidance so every delivery has a Host, to keep one actor model and stop maintaining restated topology text, accepting that a future pipeline must start a Host inside its cloud task.'
proposal: PROP-host-only-delivery-model
supersedes: [ADR-orchestration-workers, ADR-proposal-acceptance]
status: draft
created_at: 2026-12-09
---

# [PADR-retire-host-less-topology] Retire the Host-less pipeline topology

## 1. Context & Problem Statement

devkit delivery names three modes: `direct`, `local-orchestrated` and `cloud-pr`. In `cloud-pr` there is no Host:
a Cloud Agent follows the guidance headless while an external runner dispatches stages and owns gates. Every current
delivery has a Host: a local session, a remote session on the owner's machine or a provider-hosted cloud session that
behaves like a local one. devkit no longer supports autohub's headless runs, the only Host-less consumer. Rendering for a cloud session goes
with `PADR-remove-execution-render-dimension`. The
Host-less text remains in about 92 lines across about 47 files, and the same facts (cloud approval, no Hub
invocation, worker cannot close, the Cloud Agent as an actor) are restated three to eight times; unrelated changes
kept rewriting these passages. `ARCH-04-1-ecosystem-boundaries` also asserts autohub behavior that is false.

## 2. Decision Drivers

- Structural coherence: one actor model (a Host with workers) and one statement of each delivery fact.
- Recurring cost: unrelated edits keep rewriting restated topology sentences.
- Reversibility: a later pipeline stays possible without restoring the removed text.
- Immediate cost: about 45 to 60 documents, guidance and catalog files, with no runtime behavior change.

## 3. Considered Options

- Keep the three modes and correct only the false autohub rows: cheapest now; keeps every restated Host-less
  statement and its rewrite cost, and describes an actor no supported consumer runs.
- Move Host-less text to one switched appendix: keeps a second guidance variant for no consumer.
- Retire `cloud-pr`, the Cloud Agent role and runner text; a future pipeline is a Host in the cloud task (selected).

## 4. Decision Outcome

Chosen: retire the Host-less topology, because it is the only option that leaves one actor model and removes the
restated statements and their rewrite cost; reversibility rests on the invariants below, not on the retired text.

- devkit SDD delivery has two modes, `direct` and `local-orchestrated`, and both have a Host. →
  `ARCH-04-delivery-strategy` and `ARCH-04-2-delivery-policy` §1 (MUST)
- The Cloud Agent role and the external runner as a delivery actor are retired. The Host (executor) declares
  `lint-ci-clean` and `merged` with `--given` and integrates each unit through the integration procedure; a workflow
  check of `class: runner` is declared, never evaluated. → `CAP-DLV-delivery-workflows` §2 Non-Goals and
  `CAP-DLV-workflow-definitions`
- An unattended playbook run stops at the decision round with nothing applied; the boundary belongs to no topology.
  → `CAP-DLV-performance-pass` §3 (MUST)
- A future pipeline starts a main agent acting as Host in the cloud task; no Host-less guidance variant is kept.
- Delivery keeps these invariants so that a Host in the cloud can resume a run: every run resumes from committed
  records alone; questions go through one named user channel and guidance never assumes the asker waits; gates are
  decided by policy and `auto` needs no human; workers are one-shot and topology-agnostic; envelope and run-file
  status stays machine-readable.

Supersedes in part `ADR-orchestration-workers`: the decision drivers "One contract for local worktrees and pull-request-based (cloud) workers" and "so `cloud-pr`, where the run's container disappears, keeps the same trail".

Supersedes in part `ADR-proposal-acceptance`: "autohub records the user's UI acceptance the same way" in Acceptance authority and "or Cloud Agent" in Handoff guard.

## 5. Consequences

- Positive: one actor model in architecture, capabilities and guidance; the restated Host-less sentences go; the
  managed spec workflow loses about 45 to 60 words per read.
- Negative: autohub's dispatch prompt must make its agent act as Host (autohub-side, outside devkit).
- Risk: the invariants are an intent no test guards; a later change that breaks one makes a cloud Host costlier.
- Follow-up: a pipeline need restarts as its own proposal that starts a Host in the cloud task.

## 6. Confirmation

Review only: Development audits the reworded guidance once against the first two invariants and records the result
in its final change report; `devkit rules check` and `devkit docs list --strict` pass on the changed documents.
