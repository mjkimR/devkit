---
id: PLAN-adaptive-staged-work
spec: SPEC-adaptive-staged-work
---

# Technical Plan: `SPEC-adaptive-staged-work` Staged large-work flow for adaptive development

## 1. Constitution & Invariant Review

- `ADR-adaptive-kernel-recast` forbids tracked per-change records and a shared ledger. The scratchpad is ignored and
  never committed, and the sequence pointer is one In flight entry rewritten in place and dropped at the end: neither
  is a record or ledger. No conflict.
- `ADR-adaptive-check-tiers` defines a batch as the tasks that land together at Host judgment and rejects pre-declared
  red. Each batch of a sequence is an ordinary batch through the unchanged tiers. No conflict.
- `CAP-DLV-adaptive-development#kernel-text-boundary`: the new reference names no domain bundle or tool; the existing
  test enforces it.
- `CAP-DLV-adaptive-kernel`: unchanged; `devkit adaptive context check` validates headings and the `Source:` line
  only, and the pointer adds no heading.
- The decision is already accepted as `ADR-adaptive-batch-sequence`; no further ADR is needed. Its draft citations
  are repaired to rule IDs at `living-spec-draft` (reference repair only).

## 2. Architecture Overview & Impact

- Target Area: `capabilities/delivery/`
- Target Docs Blueprint: `PROP-adaptive-staged-work-target` (Living Spec targets for this plan and reconcile.md)

Impacted component: the `adaptive-dev` kernel bundle of `devkit-adaptive`
(`packages/devkit-adaptive/src/devkit_adaptive/bundles/adaptive_dev/bundle/`), text assets only. No Python source, no
dependency and no feature edge changes. `ARCH-07-deployment` already covers "the entry skill with its references", a
category the new reference joins; `ARCH-04-2-delivery-policy` and `ARCH-05-2-components` are unaffected (searched
`docs/architecture/` for batch, current context, In flight, stage and transient terms; no normative line defines
batches, current context or transient ownership).

## 3. Component & Interface Design

| File (under the bundle root) | Change | ACs |
| --- | --- | --- |
| `skills/adaptive-dev/references/batch-sequence.md` | New. Sections: When to sequence (two signals, one batch default); Decompose (dependency-ordered batches, success outcomes, sequence base); Per batch (plan before dispatch, `plan --tier batch --base <batch base>`, unchanged batch tier and green landing); Carry forward (settled interfaces, open issues, revise the plan; open issues that outlive the batch go to "Open questions and limitations"); Last batch (reviewer checks each success outcome, diff from sequence base for orientation, unmet outcome handling); Sequence pointer (In flight entry fields, in-place rewrite, drop and restore, resume from Git); Scratchpad (path, `mktemp -d`, `git check-ignore --no-index`, `git ls-files`, contents, no commit, no automatic deletion, non-authority). Under 12288 bytes, no document IDs. | AC-02 to AC-06 |
| `skills/adaptive-dev/SKILL.md` | One procedure step: read `references/batch-sequence.md` when the goal looks too large for one batch and when resuming a sequence. | AC-01 |
| `skills/adaptive-dev/references/tiers.md` | One added sentence after the batch definition: a batch may be one batch of a sequence, whose last batch's reviewer pass also uses the sequence base (`batch-sequence.md`). Existing lines unchanged. | AC-04 |
| `skills/adaptive-dev/references/current-context.md` | One added Form item (sequence pointer in `In flight`) and one added Resume item (confirm the recorded batch's landing from Git; the scratchpad is no resume source). Existing items unchanged. | AC-05 |
| `templates/current-context.md` | One added sentence in the `In flight` prompt for the sequence pointer; no new H2. | AC-05 |

Tests in `packages/devkit-adaptive/tests/integration/bundles/`:

- `test_adaptive_dev.py`: the exact reference set gains `references/batch-sequence.md` (AC-01).
- `test_adaptive_dev_kernel.py`: new tests pinning the reference's blocks with `assert_rule` and
  `@pytest.mark.contract` markers for the six new rules of `CAP-DLV-adaptive-development` (AC-02 to AC-06), the
  `tiers.md` pointer (AC-04) and the current-context and template pointer lines (AC-05). Existing tests are not
  edited.

Rule slugs (from the `target-docs.md` drafts): `batch-sequence`, `sequence-handoff`, `whole-sequence-review`,
`sequence-pointer`, `host-scratchpad`, `scratchpad-non-authority`. Deviation: the six rules are written in Task 1.1
with the tests, not at `living-spec-draft`, so that the tests' `contract` markers resolve
(`DOCS_RULE_UNRESOLVED` otherwise); the rest of the Living Spec reflection stays at `living-spec-draft`.

Review-01 refinements inside the settled decisions: the pointer is restored by any failure checkpoint or pause taken
before the last landing succeeds (the last batch's update runs before landing, at batch tier step 4, so a step 5
failure or an interruption would otherwise leave no pointer); an outliving open issue is written in its batch's own
pre-landing current-context update; the ignore check runs before any scratchpad directory is created; the trigger
states both signals as weighed by the Host. Rules 40, 41 and 43 restate these refinements.

## 4. Storage & State Management

- Persisted state: none new. The sequence pointer is free text in the existing `In flight` section of
  `.devkit/adaptive-dev.md` (owner `CAP-DLV-adaptive-development#current-context-record`).
- The scratchpad `.devkit/transient/adaptive/run-XXXXXX/` is untracked, free-form and read by no command; it has no
  format owner by design.

## 5. Error Handling & Edge Cases

- Ignore not confirmed (`git check-ignore --no-index` prints nothing or `git ls-files` lists a tracked file): the Host
  writes no scratchpad and keeps notes in its own context; it never edits ignore rules to make room.
- Context lost mid-sequence: the pointer names the batch the record describes; Git confirms whether it landed; the
  Host replans the remaining batches when the pointer and Git disagree.
- Failed landing of the last batch: its update had dropped the pointer, so the failure checkpoint restores it.
- An unmet success outcome in the last batch: bounded repair under green landing, or user direction when it needs a
  goal change (`CAP-DLV-adaptive-development#changed-direction`).

## 6. Verification & Test Plan

- `unset VIRTUAL_ENV; uv run pytest packages/devkit-adaptive/tests/integration/bundles -q` (AC-01 to AC-07).
- `uv run devkit rules check --phase hygiene <changed bundle assets>` for `RULE-agent-asset-wording`.
- `rg -n '\b(ADR|PADR|CAP|UC|UX|ARCH|SPEC|PROP|MS|MAT|FB)-[A-Za-z0-9]' <bundle dir>`: no real IDs.
- `uv run devkit sync --check` exits `0` (adaptive-dev is not selected in this repository, so no projection is
  expected to change).
- `git diff --stat 3fc38fedd -- packages/devkit-adaptive/src/devkit_adaptive/features/` is empty (AC-07).
- Lint and type checks: `just lint` (or the setup document's commands); `just test-affected --base 3fc38fedd`
  without suppressing its full fallback.
- `uv run devkit rules check` on the unit directory and the changed Living Spec documents.
