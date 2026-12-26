---
id: PLAN-decision-context
spec: SPEC-decision-context
---

# Technical Plan: `SPEC-decision-context` Act on settled decisions without asking again

## 1. Constitution & Invariant Review

- `ADR-decision-context` holds the decision. It supersedes clause 3 of `ADR-blueprint-held-direction` in part; the pointer
  line of that ADR already stands.
- `ADR-adaptive-host-discretion`: every step is a recommendation in adaptive development, so no fixed limit is added.
- `ADR-active-orchestrate-delegation`: the `/orchestrate` skill and the shared stance are not edited.
- `ARCH-04-2-delivery-policy` principle 4 forbids envelopes and reconcile files of a session. That stays; only its heading
  claims more than the rule says.

## 2. Architecture Overview & Impact

Guidance text only. No command, format, dependency, gate or code symbol is added, so no reuse decision applies.

| Component | Change | Scenario |
| --- | --- | --- |
| `context/settled-decisions.md` | New reference, the one owner of the method | AC-02, AC-04, AC-05, AC-07, AC-08 |
| `AGENTS.md` of the bundle | One bullet for whoever chooses, briefs or asks, one for a delegate | AC-01, AC-04 |
| `skills/adaptive-dev/references/delegation.md` | One recommendation after the Brief list | AC-04 |
| `skills/spec-delegate/` | Payload field `settled_decisions`; the note on copied messages in step 1 | AC-03, AC-08 |
| `skills/spec/references/{worker-records,proposal-rejection,depth-and-close}.md` | Answering from a decision, one recorder, keeping an answer when work is dropped | AC-07 |
| `context/sdd.md`, `workflows/sdd-session-feature.md` | The exception for a lasting answer | AC-06 |

`workflows/sdd-session-bugfix.md` refers to the feature workflow for its conditions and needs no edit.

Design decisions carried from Planning:

1. The delegate rule stands in the constitution and not in each role file, because every role file already loads it.
2. **Do not re-ask** is kept and widened from leaves to every delegate, so no second block appears.
3. No CLI change: the lookup commands exist, and what bears on an assignment is a judgment.
4. A question keeps its channel: the `worker` envelope for a worker, the role's own return for every other delegate.

Deviations from the drafted texts in `target-docs.md`:

1. The brief example names its sources as `ADR-<slug>` instead of two decisions of this repository, because a consuming
   project cannot resolve their IDs (`agent-asset-writing`, Self-Containment). Its subject, one shared text with a
   different decision per entry, and the headings of the reference stay.
2. The first constitution bullet says "before you decide how to do it" instead of "before you choose an approach", because
   that constitution uses "approach" for `sdd` and `adaptive-dev`.

Formal responsibilities: domain, design and operations are unaffected for the reasons in section 5 of `target-docs.md`.
Architecture changes only on `session` depth, in `ARCH-04-delivery-strategy` section 2.2 and `ARCH-04-2-delivery-policy`
principle 4.

## 3. Error Handling & Edge Cases

- An empty lookup is written into the brief as "none found" with the places searched, so it differs from an omission.
- Two features that share a file can have different choices; the lookup goes on by subject.
- `worker-records.md` had 552 bytes left below its limit of 12288. Shorten in place; raise no limit. `planning.md` stays.

## 4. Verification & Test Plan

- `packages/devkit-development/tests/integration/bundles/test_settled_decisions_guidance.py` checks the texts of AC-01 to
  AC-08, and `test_adaptive_dev.py` the deployment of the reference with the Adaptive kernel.
- Existing tests of the Adaptive kernel, `test_orchestrate_skill.py`, `test_wave_dispatch_guidance.py` and
  `test_workflows.py` pass unchanged.
- AC-02: run each `devkit docs` command of the reference in this repository.
- AC-05: `git diff --stat <base> -- bundles/` is empty.
- AC-06: write an ADR and an Intent record in a copy of the repository under `.devkit/transient/probe/` and run
  `devkit rules check --staged` and `--ci`, also beside a code change.
- AC-09: one reader (`reviewer` subagent), its other inputs listed. Results go into `reconcile.md`.
- Complete set: `just lint-check`, `just check`, `just test-affected` with its e2e tier, `devkit rules check --ci`,
  `devkit sync --check`, `devkit generated check`, `devkit workflow validate`, `git diff --check`.
