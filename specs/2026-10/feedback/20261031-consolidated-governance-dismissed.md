---
id: FB-consolidated-governance-dismissed
title: Governance feedback, dismissed
summary: Repository rules, architectural constraints, CLI contract ownership and path matching.
target: docs/behavior/capabilities/governance/
status: dismissed
created_at: 2026-10-31
aliases:
  - FB-compacted-governance-dismissed
  - FB-adr-before-build-misses-the-reconcile-commit
  - FB-cli-contract-has-no-owning-capability
  - FB-duplicated-path-pattern-matcher
---

# [FB-consolidated-governance-dismissed] Governance feedback, dismissed

## FB-adr-before-build-misses-the-reconcile-commit

- **Symptom**: An ADR written before the build cannot be a reconcile target once the commit gate checks each commit
- **Response**: fe9f270
- **Reason**: already resolved; `RULE-reconcile-contract` reads the staged diff together with the branch's earlier commits since its merge base, and its guide and `spec/references/completion.md` state it.

## FB-cli-contract-has-no-owning-capability

- **Symptom**: RULE-cli-contract has no owning capability for its behavior rules
- **Response**: Dismissed. Keep the CLI contract rule guide and the existing `target-docs.md` procedure.
- **Reason**: No defect or review gap attributable to missing rule IDs was demonstrated.

## FB-duplicated-path-pattern-matcher

- **Symptom**: The path pattern dialect of devkit rules is reimplemented in devkit-adaptive
- **Response**: Dismissed. Keep the two path matchers separate for now.
- **Reason**: No divergence was observed. Moving the code requires deciding how to handle an unmatched opening bracket. Revisit on divergence or a third copy.
