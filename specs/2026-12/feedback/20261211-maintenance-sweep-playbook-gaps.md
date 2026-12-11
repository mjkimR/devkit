---
id: FB-maintenance-sweep-playbook-gaps
title: The maintenance sweep playbook leaves several run decisions unstated
scope: repo
kind: suggestion
category: other
target: packages/devkit-catalog/src/devkit_catalog/maintenance/bundle/playbooks/sweep/
origin: agent
severity: noise
recurring: false
status: resolved
created_at: 2026-12-11
---

# [FB-maintenance-sweep-playbook-gaps] The maintenance sweep playbook leaves several run decisions unstated

Nature: a set of related gaps in one playbook, recorded together for one revision pass.

## 2. Suggestion / Change Request (suggestion, change-request)

- **Current Procedure**: The sweep playbook (SKILL.md and references/*.md) runs intake, finders, classification and a decision round across areas.
- **Proposed Procedure**: (1) Record a correctness defect found en route as a P1 "behavior change or fix" finding. (2) On a repeat run, drop previously kept candidates unless their evidence changed, and re-present a Defer whose restart condition holds. (3) An unattended run skips the decision round and reports every finding as pending. (4) Give refactor confidence tiers a consequence (what each tier allows). (5) In cli-surface, run a replacement command only when it is side-effect free; otherwise read its handler and record not_run. (6) Word the removed-command check as "the tool's usage-error exit code" instead of exit code 2 (the wording a test asserts must follow). (7) Define a run ID format and write the intake at step 1.3. (8) Fan out to finders only above a stated scope size.
- **Expected Benefit**: Fewer guesses per run, safer cli-surface checks, repeat runs that do not re-present settled candidates, portable exit-code wording.
- **Cost & Risk**: Each item is a small text change; (6) changes test-asserted wording; (3) and (8) set new defaults a maintainer should confirm.
- **Attempted**: Hypothesis from a critique; not tested in a run.

## Diagnostic Details

- **Reproduction**: Read the playbook files named below.
- **Expected / Actual**: Expected the decisions above to be stated; actual they are absent or implicit.
- **Versions**: revision 6c0ba69e7 (main).
- **Conditions**: In-repository spec/catalog bundle sources at the revision; observed by an independent skill-polish critique.
- **Workarounds Attempted**: Not attempted.
- **Related Assets**: playbooks/sweep/SKILL.md (intake line 40, finders lines 63-76, repeat run line 96), references/cli-surface.md (lines 38, 58), references/refactor.md (line 24).

## Evidence

```text
SKILL.md:12: "... so an unattended run stops at the decision round"
SKILL.md:63-65: area batches with read-only finders (no size threshold stated)
cli-surface.md:38: "Replacement claims: help or docs name a replacement; run it, a claim is no evidence."
cli-surface.md:58: "Each removed command path fails with a usage error (exit code 2)."
refactor.md:24: "Record each candidate with a confidence tier:"
```

- **Partial disposition** (the item stays `open`): session (maintenance `sweep` playbook `SKILL.md`, `references/refactor.md`, `references/cli-surface.md`): ideas (1), (4) and (5) fixed: a correctness defect found on the way is a `P1` finding with the proposed disposition "Behavior change or fix", tiers 100 and 90 state when a candidate becomes a finding, and a replacement command runs only when it has no side effects, otherwise it is recorded as `not_run`; verified by `test_sweep_playbook.py` and `just test-affected`. Ideas (3) and (7) dismissed: (3) is already covered by the unattended-run rule in `SKILL.md`, (7) is low value. Ideas (2), (6) and (8) remain pending the user's decision.
- **Disposition**: session (maintenance `sweep` playbook `SKILL.md`): idea (2) fixed: a repeat run reads the previous report's decisions, presents a `Keep` finding again only when its evidence changed, presents a pending finding again and rechecks a finding routed as a change against its evidence; verified by `test_sweep_playbook.py` and `just test-affected`. Ideas (6) and (8) dismissed (user): (6) exit code 2 is the Click and argparse usage-error convention and the wording is test-pinned; (8) a fan-out threshold cuts against the parallel-by-default preference. With (1), (4) and (5) fixed and (3) and (7) dismissed earlier, all eight ideas are disposed.
