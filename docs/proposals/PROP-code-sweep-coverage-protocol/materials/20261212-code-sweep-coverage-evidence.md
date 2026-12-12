---
id: MAT-code-sweep-coverage-evidence
title: Code sweep coverage evidence and test cases
summary: "Source observations and counterexamples for distinguishing reviewed scope from decisions in code sweeps."
created_at: 2026-12-12
---

# [MAT-code-sweep-coverage-evidence] Code sweep coverage evidence and test cases

## Observations at 567d14f8c395868c6a85494da845d0b52c942098

Under `bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/code-sweep/`,
`SKILL.md:27,77–95,157–171` permits only a report, sends findings to cross-batch review, asks for read
paths and ties the end guidance to counts and decisions. `wc -c` gives 11,207 bytes, leaving 1,081 under
the 12,288-byte limit. The integration file `test_code_sweep.py:14,31–37,99` fixes both the reference set
and the single-write wording. The eight checklists have 40 level-two headings. Cleanup subdivides its
first heading into four level-three groups. Reading those headings dynamically accommodates checklist edits.
At this revision, the original proposal for `SPEC-code-sweep-checklists` was a draft. Only its Planning branch existed.

The sibling `polish-skill/SKILL.md:28–29,50–51` demonstrates `mktemp -d`.
`test_global_eligibility.py:21–37` and `test_explicit_skills.py:28–42,88–127` explain the global constraints.
The read-only contracts in `subagents/scout.md` and `subagents/reviewer.md` justify inline summaries.
They do not guarantee native path isolation on every host.

## Evidence and limits

- `SPEC-code-cleanup` (spec lines 16–24, 59–62) records about 100 findings, a revision recheck and separate
  viewer ownership. Recheck moved evidence while keeping deliberate exclusions visible.
- `SPEC-docs-drift-sweep` (spec lines 16–30 and findings lines 79–89) groups related findings including R2/K2
  among 69 verified findings. Its follow-up on adjacent drift records two unaudited cases. No cause was established.
- `SPEC-docs-compress-sweep` (plan lines 27–38, 62–66) combines disjoint file ownership with related test
  markers and reports copies outside the boundary. `FB-maintenance-sweep-playbook-gaps` records dismissal
  of a fixed fan-out threshold. The digest cap here limits message size only and is a design choice.
- An anonymized Host observation on December 11 reported zero pending decisions alongside unchecked groups,
  selected-path sampling, static-only performance review and a separate cross-module register. A December 12
  rerun at another revision found five additional items. The difference cannot be attributed to omissions,
  model choice or the protocol. No private names, source or logs were retained.
- In a separate Host-observed local pre-release report, six areas produced seven decisions (one P1,
  six P2) and zero pending findings. A 764-file syntax-tree scan coexisted with limited frontend sampling
  and no configured dead-code detector. Checking 116 IDs left the minimum uv version unverified.
  Keep counts of retained and dropped candidates distinct from the limits of each probe. This is a supplied
  example from a different revision, outside the baseline above.

## Comparison and Development exercises

Report-only group rows are a minimal change but leave the intake plan in conversation state. A temporary plan
also preserves expected work during a long run, at the cost of a safety check and cleanup. Storing a second
list of checklist groups would require every heading change to update two sources. The stated drivers favor
a shared reference and groups derived from the selected files.

Use synthetic inputs. Collect expected versus observed rows in Development without invoking a live sweep.

| Case | Expected observation |
| --- | --- |
| One area, one batch, all checks supported | No digest or cross-batch pass. An inapplicable step gives a reason. Zero findings allows a complete area. |
| Two modules, a shared root file and an omitted applicable group | Detect an unassigned or double-assigned root file. Mark an unfinished batch and omitted check as gaps even if another check found an issue. |
| All decisions made but only some paths read and performance inspected statically | Report zero pending, unsampled paths and a measurement gap. No area-wide assurance or measured cost claim. |
| Two locally clean batches disagree on a common default | Reviewer checks both locations. Main agent confirms both and cost. Intentional boilerplate yields no finding. Overflow without further inspection leaves a gap. |
| No safe temporary parent, missing reviewer, unanswered decisions | No temporary repository write. Inline plan, local comparison or explicit gap, pending findings and unattended outcome. |
| Dirty content A becomes B before presentation, then returns to A while deciding | Recheck B and record its version. At exit flag the finding as stale even though the checkout matches intake. |
| The same rechecked B remains B at exit | The finding remains current. Report the checkout change from A independently and preserve the edit. |
| A verified CLI removal candidate names a command still present | Check the attached requirements for a future usage error and working replacement. Mark execution outside the sweep because no change was applied. |
| Private notes, complete decisions and no concurrent edits | Check only the report changes repository status. No secrets or scratch paths appear in it. No prior temporary state is reused. |
