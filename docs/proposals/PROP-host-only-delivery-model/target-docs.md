---
id: PROP-host-only-delivery-model-target
title: Target Living Spec Structure for PROP-host-only-delivery-model
status: draft
proposal: PROP-host-only-delivery-model
created_at: 2026-12-09
targets:
  - file: docs/architecture/ARCH-04-1-ecosystem-boundaries.md
---

# [Blueprint] PROP-host-only-delivery-model: Target Living Spec Structure

Planning turn 1 lists only the target every go option (O2 to O4, `proposal.md` section 7) shares. The remaining
targets and rule drafts depend on the scope the user chooses in the turn 1 question round and are written when the
answers fold; `proposal.md` sections 4 and 7 name the candidates.

## 1. System Capabilities Plan (docs/capabilities/)

No capability rule changes under O2. Pending the scope answer.

## 2. Use Cases Plan (docs/usecases/)

No use case change under O2. Pending the scope answer.

## 3. Architecture & Decision Impact (docs/architecture/ & docs/decisions/)

`ARCH-04-1-ecosystem-boundaries` section 3 "Shared Data Contracts" (correctness repair, no decision change):

- Envelopes row, autohub role: replace "Parses PR head envelopes to render question and approval cards." with
  autohub's actual role: it does not read devkit envelopes; operator questions travel through its own
  `<!-- autohub-question -->` PR marker and MCP `ask` tool.
- Problem & Resolution row, autohub role: replace "Blocks merging when unresolvable problem envelopes exist." with
  "Not consumed; the operator and Hub control PR ready status and merging."
- Recheck the Human Interaction Requests and Extension Hooks rows against autohub's runbook
  (`docs/runbooks/sdd-runtime.md` in the autohub repository: Hub does not install or run devkit) and correct any
  other row claiming autohub runs or parses devkit output.

Source identity: autohub `modules/hub/app/features/project_management/pipeline_runs/` and
`docs/decisions/2026-11/20261113-repository-owned-sdd-execution.md` in the autohub repository (read in Planning turn 1,
`envelopes/scout-04.yaml`). Statement owner: `ARCH-04-1-ecosystem-boundaries`. Verification: the edited rows agree
with that autohub source; `devkit rules check` passes.

## 4. Development Conventions & Governance (docs/development/ & .devkit/)

Pending the scope answer.
