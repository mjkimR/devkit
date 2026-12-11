---
id: FB-scope-collect-omits-scheduling-decision
title: devkit spec scope collect leaves the sequential/parallel decision to SKILL.md prose
scope: repo
kind: suggestion
category: missing-capability
target: devkit spec scope collect
origin: agent
severity: noise
recurring: false
status: dismissed
created_at: 2026-12-11
---

# [FB-scope-collect-omits-scheduling-decision] devkit spec scope collect leaves the sequential/parallel decision to SKILL.md prose

## 2. Suggestion / Change Request (suggestion, change-request)

- **Current Procedure**: spec-orchestrate SKILL.md tells the Host to read `devkit spec scope collect` by horizon and apply a multi-clause rule (current overlap serializes, future-only overlap does not serialize Planning but does before handoff, observed-only handoff paths excluded, partial coverage never proves independence).
- **Proposed Procedure**: Have `scope collect` output the per-pair decision (sequential or parallel, per activity) with the evidence that decided it, and shrink the Units prose to reading that output.
- **Expected Benefit**: Less prose in an always-read skill; the decision is computed the same way each run.
- **Cost & Risk**: The command gains a policy output that must stay in step with the rule; partial coverage still needs Host judgment.
- **Attempted**: Hypothesis.

## Diagnostic Details

- **Reproduction**: Read spec-orchestrate SKILL.md lines 17-20.
- **Expected / Actual**: Expected the command to answer the scheduling question; actual it returns evidence the Host interprets by prose.
- **Versions**: revision 6c0ba69e7 (main).
- **Conditions**: In-repository spec/catalog bundle sources at the revision; observed by an independent skill-polish critique.
- **Workarounds Attempted**: Not attempted.
- **Related Assets**: skills/spec-orchestrate/SKILL.md; devkit spec scope collect.

## Evidence

```text
SKILL.md:17: "Read `devkit spec scope collect` by horizon: units whose `horizon=current` evidence overlaps run sequentially, others in parallel"
SKILL.md:18-20: observed-only exclusion, future-evidence rule, partial-coverage rule
```
- **Disposition**: dismissed (user): a scheduling decision contradicts the evidence-only `devkit spec scope collect` contract (ADR-collect-only-scope-observation); reopen on an observed mis-scheduling.
