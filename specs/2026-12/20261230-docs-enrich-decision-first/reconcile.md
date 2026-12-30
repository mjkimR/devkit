---
reconcile_id: REC-docs-enrich-decision-first
status: resolved
targets:
  - file: docs/behavior/capabilities/distribution/CAP-DIST-essential-bundle.md
    resolution: modified
formal_docs:
  design: "none: The reply lives only in conversation. The skill adds no stored format or separate mechanism."
  domain: "none: The candidate checks retain the existing meanings of Intent, Knowledge and edit authority."
  operations: "none: README invocation examples change without altering installation, recovery or incident routing."
---

# Reconciliation of `SPEC-docs-enrich-decision-first`

## Delivered contract

At `6baa8c6bc`, `CAP-DIST-essential-bundle` owns all five delivered drafts from
`PROP-docs-enrich-decision-first-target`. The two replacement rules retain their original IDs.
Each of the five rules links the skill and its contract checks in
`bundles/devkit-essential/tests/integration/bundles/essential/test_explicit_skills.py`.
No planned markers, promoted decisions, invariant models or source feedback require changes.

| Rule | Evidence in the shipped skill |
| --- | --- |
| `CAP-DIST-essential-bundle#documentation-review-entry` | Step 1 uses the supplied constraints and only necessary evidence. A broad pass samples one reader path. |
| `CAP-DIST-essential-bundle#unclear-review-focus` | Step 1 limits preliminary checks and waits once for a choice. |
| `CAP-DIST-essential-bundle#useful-changes` | Steps 2 and 4 separate supported fixes, defects, holds and human choices. The five-group limit preserves a pending decision. |
| `CAP-DIST-essential-bundle#review-detail` | Step 4 retains the trace and draft for a requested item under disclosure limits. |
| `CAP-DIST-essential-bundle#empty-documentation-review` | Step 4 stops with checked scope, outcome and material limits. |

## Walkthrough against the text

The baseline at `47c64342` required seven details per option and chose an unspecified focus for the reader.
At `6baa8c6bc`, the default fix carries two details, the change and destination, under a stable number.
An unclear request costs one exchange. This comparison measures instructions only. No live invocation or timing was measured.

- AC-01. In an import review, a stale default and a sourced recurring exception belong together.
  A code violation leaves the contract in place. Only conflicting owner instructions need a question.
  An inaccessible source alone holds the edit.
- AC-02. With five independent fixes and one lower-ranked question, show four fixes and the question.
  Note the remaining fix. “Details for 2” reveals just that trace, source lines, risk and draft.
- AC-03. For an extra retry, compare longer waits for manual users with scheduled-only recovery.
  Recommend scheduled retries when evidence supports only those jobs. A settled default needs no policy question.
- AC-04. Plain invocation, “apply all”, “apply except 2”, “only 2” and a policy answer select respectively
  neither fix, both, first, second and neither. A prior link grant covers only matching repairs.
  Step 5 holds edits after evidence changes, preserves concurrent work and repeats the reader lookup.
- AC-05. Steps 1–3 retain the conditional structured lookup guide, original human attribution, existing-answer
  check and independent challenge with disclosed local fallback. Without tooling, use supplied evidence.
  An empty review still mentions inaccessible material.
- AC-06. Both invocation forms start directly for a kind, drift, area, path, question, combination or deliberate
  broad pass. A bare or vague request gets one recommendation based on a changed entry or public reader path.
  A Knowledge focus plus general editing permission produces no unsolicited candidates or Knowledge edits.

## Ownership

The interface examples in `bundles/devkit-essential/README.md` agree with the skill's five steps.
`CAP-DOCS-documentation-ownership` and `CAP-DOCS-docs-bundle#knowledge-cue` retain their authority.
The opt-in skill stays in the content-only wheel under `ARCH-05-2-components`.
Selection under `ARCH-07-deployment` is unchanged. Sync produced no tracked files.
`UC-run-a-maintenance-sweep` covers a separate entry. No screen, migration or deferred work follows.

Entrypoint derivation confirmed the declared skill. The README and test candidates provide examples and evidence only.
After correcting the indentation and punctuation of the five rule entrypoints, `devkit docs show`
reported each as linked with the skill as its rule-level source.
