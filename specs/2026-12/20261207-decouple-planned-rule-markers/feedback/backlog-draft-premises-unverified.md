---
id: FB-backlog-draft-premises-unverified
title: Backlog drafts and milestone exit items can rest on head-pinned claims nobody measured
scope: repo
kind: suggestion
category: spec-ambiguity
target: packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/backlog.md.jinja
origin: agent
severity: workaround
recurring: false
status: promoted
created_at: 2026-12-07
---

# [FB-backlog-draft-premises-unverified] Backlog drafts and milestone exit items can rest on head-pinned claims nobody measured

## 2. Suggestion / Change Request (suggestion, change-request)

- **Current Procedure**: Backlog writes and decomposes drafts and milestone exit conditions with counts and claims
  about the code (line counts, step counts, what a tool does) and no evidence or count method. Only Planning's first
  step rechecks head-pinned evidence, after the milestone exit already names what must be retired.
- **Proposed Procedure**: When a Backlog draft or milestone states a count or a claim about what existing code or
  guidance does, cite the file and line or the count method, or mark it "unverified"; a decomposition carries the
  parent's evidence pointer to each child.
- **Expected Benefit**: Milestone exit items that retire a tool or procedure rest on a checked cause, so Planning does
  not have to ask the user to amend an exit condition the premise invalidated.
- **Cost & Risk**: A short citation per claim while drafting; no tool change.
- **Attempted**: Hypothesis. Observed once in this Planning run.

## Diagnostic Details

- **Reproduction**: Planning step 0 recheck of `SPEC-decouple-planned-rule-markers` against its milestone.
- **Expected / Actual**: Expected the draft's premises to hold at the Planning head; four did not (see Evidence).
- **Versions**: Planning head of `plan-decouple-planned-rule-markers` (base 6862c59bb).
- **Conditions**: A draft decomposed from a larger draft into a six-proposal milestone.
- **Workarounds Attempted**: Planning corrected the premises and put the two affected exit items to the user as
  questions.
- **Related Assets**: the Living Spec status simplification milestone, `SPEC-decouple-planned-rule-markers`
  (historical Git `4cd1d314181b9f6827f165cbe196ee51d827a100:docs/proposals/PROP-decouple-planned-rule-markers/envelopes/scout-01.yaml`, historical Git `4cd1d314181b9f6827f165cbe196ee51d827a100:docs/proposals/PROP-decouple-planned-rule-markers/envelopes/scout-02.yaml`).

## Evidence

```text
Draft: "A 1,482-LOC merge conflict settler" -> settle-conflicts measures 516 source + 427 test lines (943).
Draft: settle-conflicts exists to bind planned markers to work IDs -> it settles every handoff PROP-to-SPEC
  ID-only conflict (sibling depends_on and citations included); planned markers are one case.
Draft: "A 9-step unmerged rejection procedure ... introduced to keep shared-capability edits off the base" ->
  six base-commit steps plus PR/remote/worktree cleanup; only one legacy clause names capability files.
Draft: drift-reconciliation skips planned rules -> it reads [planned: <ID>] as accepted direction.
Milestone exit lists retiring settle-conflicts and the rejection procedure on these premises.
```

- **Disposition**: PROP-execution-size-xl-screening (Source feedback): Backlog drafts, milestone exit items and decomposer children cite the source of head-pinned counts or claims, or mark them unverified; Planning's first-turn recheck stays the proof.
