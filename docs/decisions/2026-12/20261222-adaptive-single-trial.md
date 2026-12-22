---
id: ADR-adaptive-single-trial
title: Let the Host evaluate a single adaptive trial
summary: "For one candidate against a verified baseline, we assign comparison to the Host to avoid a redundant reviewer handoff, accepting that independent review occurs at the batch boundary."
status: accepted
created_at: 2026-12-22
proposal: SPEC-adaptive-single-trial
---

# [ADR-adaptive-single-trial] Let the Host evaluate a single adaptive trial

## 1. Context & Problem Statement

The ordinary experiment in `ADR-adaptive-trial-evidence` compares a change with the best verified
result. The independent comparison in `ADR-adaptive-trial-selection` protects a choice among
competing approaches. Counting only the finalists obscures which decision the Host is making.

## 2. Decision Drivers

- Avoid an extra handoff for a single comparison.
- Preserve independent evidence when competing implementations are shortlisted.

## 3. Considered Options

- Reproduce every trial independently. This repeats verification even for one bounded change.
- Base review on the choice being made (selected). The Host must remember how a finalist arose.

## 4. Decision Outcome

- The Host compares one change directly against the verified result. → `CAP-DLV-adaptive-development#candidate-selection` (MUST).
- Competing approaches still need independent reproduction after elimination. → `CAP-DLV-adaptive-development#independent-comparison` (MUST).
- Independent review still covers the combined tree. → `CAP-DLV-adaptive-development#batch-check-tier` (MUST).

## 5. Consequences

The Host can make a biased single comparison. Keep comparable inputs and the eligible incumbent
when evidence is inconclusive. Preserve the competing origin of surviving results on resume.

## 6. Confirmation

Review the single trial and surviving finalist cases in `UC-advance-an-idea` against the
selection and convergence guidance. The adaptive bundle integration tests check those instructions.
