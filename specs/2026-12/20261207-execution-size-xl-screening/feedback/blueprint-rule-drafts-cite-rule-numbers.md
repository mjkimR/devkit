---
id: FB-blueprint-rule-drafts-cite-rule-numbers
title: Blueprint rule drafts cite capability rules by number, which shifts when sibling specs land first
scope: repo
kind: suggestion
category: instruction-conflict
target: packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/planning.md
origin: agent
severity: noise
recurring: false
status: resolved
created_at: 2026-12-07
---

# [FB-blueprint-rule-drafts-cite-rule-numbers] Blueprint rule drafts cite capability rules by number, which shifts when sibling specs land first

## 2. Suggestion / Change Request (suggestion, change-request)

- **Current Procedure**: A Planning blueprint (`target-docs.md`) drafts new rules and cites other rules as "rule 3" or "rule 11" (its own list numbering or the capability's current numbering), and adds a sequencing note asking Development to renumber `rule N` citations when a sibling spec appends a rule first.
- **Proposed Procedure**: The Planning guidance for rule drafts asks for citations by rule ID (`<CAP ID>#<slug>`, a planned slug for a new rule), as `capability-writing` already requires for rules ("Cite a rule as `<CAP ID>#<slug>` in a code span, never by its number").
- **Expected Benefit**: No renumbering step at landing, and a mis-targeted citation is easier to spot by name: here the blueprint's "rule 11" (exception stage) was the wrong route for a changed goal or scope; the correct rule is "No Development direction gate" (rule 7), which a slug citation would have made visible in Planning review.
- **Cost & Risk**: One sentence in the Planning reference; low risk.
- **Attempted**: In this spec the landed rules cite slugs across documents and the deviation is recorded in `reconcile.md`.

## Diagnostic Details

- **Reproduction**: Read `target-docs.md` of this unit (rule drafts "rule 3", "rule 11", sequencing note).
- **Expected / Actual**: Expected slug citations per `capability-writing`; actual numeric citations needing renumbering.
- **Versions**: worktree base f0d466f16.
- **Conditions**: Two specs appending rules to `CAP-DLV-delivery-workflows` §3 in sequence.
- **Workarounds Attempted**: Converted citations to slugs at landing; succeeded.
- **Related Assets**: `.devkit/managed/docs/instructions/capability-writing.md` (Rule IDs), `CAP-DLV-delivery-workflows#an-estimate-never-gates-development`.

## Evidence

```text
target-docs.md: "orchestrator MUST continue without a hold (`CAP-DLV-proposal-planning` rule 3) ... still follows the rule 11 exception route."
target-docs.md: "Development renumbers it and any `rule N` citation of it at landing."
capability-writing.md: "Cite a rule as `<CAP ID>#<slug>` in a code span, never by its number."
```

- **Disposition**: session dev-feedback-guidance-fixes (spec Planning reference, step 3): rule drafts cite another rule by its rule ID, a draft by the slug of its bold name, never by its number; verified by `devkit sync` projection and the bundle guidance tests.
