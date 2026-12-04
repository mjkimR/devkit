---
id: PROP-reconcile-rule-evidence
title: Item-level reconcile check for planned-to-implemented rules
summary: Adds an item-level reconcile check that a rule moving from planned to implemented has at least one collected contract marker test, alongside the existing prose rewrite and diff evidence.
status: accepted                     # draft | reviewing | accepted | rejected
created_at: 2026-12-03
target_area: capabilities/delivery/
priority: high                        # critical | high | medium | low
size: S                               # S | M | L | XL (XL: would need two or more specs or task kinds; decompose before Planning)
planning_effort: low                  # low | medium | high (hint for Planning)
dev_effort: low                       # low | medium | high (hint for Development)
milestone: MS-capability-contract-status
depends_on: [SPEC-planned-rule-markers]
boundaries:
  owns:
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-sync/SKILL.md
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/subagents/reconcile-reviewer.md
    - packages/devkit-catalog/src/devkit_catalog/maintenance/bundle/playbooks/drift-reconciliation.md
    - docs/capabilities/delivery/
  excludes:
    - docs/decisions/
    - specs/
task_kind: feature                    # feature | bugfix: the spec follows sdd-spec-<task_kind>
decomposed_from: PROP-capability-contract-status
workflow: sdd-proposal
---

# [PROP-reconcile-rule-evidence] Item-level reconcile check for planned-to-implemented rules

## 1. Background & Hypothesis

This proposal is decomposed from the draft ~~PROP-capability-contract-status~~ (size XL, last present at 18da2c8dd). That draft found that
capability documents must describe current behavior only (`living-spec-writing`; spec constitution §2 calls `docs/`
"the Living Spec: the current capabilities"), so accepted direction lives in separate prose such as a proposal's or
spec's `target-docs.md`. An agent reading a capability cannot see what is accepted but not yet built, and links between
a rule, its decisions, its code and its verifying tests are loose and document-level. The Living Spec then held 59 CAP
documents (about 14k lines) with 654 bold-named numbered rules, only 33 of which cite their enforcing check.

Reconcile checks Living Spec changes as prose rewrites with diff evidence. Once planned direction is written in CAP
bodies, a rule can lose its planned marker without any evidence that the behavior exists.

Hypothesis (inherited): when each capability rule has a stable ID, evidence tests point at that ID, status is computed
from those tests and from a visible in-text marker, and accepted direction is written in place with that marker,
agents read one contract for both current behavior and the direction to stay compatible with, and evidence gaps become
measurable instead of anecdotal.

## 2. Technical Spike Questions

- None inherited: the decided direction settles the check. Planning settled its placement in the reconcile procedure
  and the `reconcile-reviewer` instructions rather than in `RULE-reconcile-contract` (Planning decisions below).

## 3. Proposed Design & Impact

Decided direction inherited from the parent (user), numbered as in the parent:

9. Reconcile keeps its prose rewrite and diff evidence and adds an item-level check: a rule moving from planned to
   implemented has evidence.
3. Rule status is computed, never hand-written: `implemented` when the rule has at least one existing, collected
   `contract` marker test; `unverified` when no such test exists; `planned` when the in-text planned marker is
   present. Only `partial` (for example a platform-limited rule) gets a short explicit marker. Test results are never
   fetched or stored: the base branch is trusted green through the CI and integration gates (user amendment).

Scope:

- Keep the prose rewrite and diff evidence.
- A rule moving from planned to implemented must have at least one collected `contract` marker test at the task
  branch HEAD; no test results are read.
- Update the `reconcile-reviewer` instructions.
- Add the item-level view to the `drift-reconciliation` playbook.

Sequencing: Depends on `SPEC-planned-rule-markers`, which writes the planned marker and the `spec-sync` step that
removes it on delivery; this proposal extends that step. `PROP-rule-status-lookup` is not a prerequisite (Planning
decisions below).

Non-Goals:

- Hand-maintained status documents or status fields.
- Storing generated status reports, test results or per-rule verification SHAs.
- Blocking checks for planned rules without work.
- Usecase-derived status display in the viewer (deferred by the user; a later proposal may add it).
- Running or reading test results during reconcile.

Transition cost is not a constraint (user).

### Planning decisions

- **Placement**: the item-level check is a step of the reconcile procedure (`spec-sync`) that the implementer runs
  at every effort, mirrored as a `reconcile-reviewer` finding; it is not added to `RULE-reconcile-contract`. A rule
  would run a pytest collection inside the commit gate, read capability files at the snapshot base to find removed
  markers, and need a new `devkit_spec.features.governance` -> `devkit_docs.features.evidence` edge, for a check the
  user wants light and trust-based; the procedure reaches the same rules through the existing commands.
- **Reuse**: delivered rules are the ones `spec-sync` already lists with `devkit docs refs SPEC-<slug> --direction in`
  and whose marker it removes (`SPEC-planned-rule-markers`, its marker parsing); their evidence comes from the landed
  `devkit docs evidence <capability ID>... --uncovered` (`CAP-DOCS-contract-evidence` 3.3, one pytest collection, no
  results read). Nothing is parsed or collected a second time.
- **Severity**: a delivered rule with no collected `contract` test and no stated reason is a `P2` `reconcile-check`
  finding, waivable with a reason through the existing review loop; no new code, notice or blocking check. A rule
  may stay without a test when `reconcile.md` says why (for example agent guidance text no test can observe); its
  computed status is then `unverified`, which stays visible.
- **Unavailable collection**: when `devkit docs evidence` reports `EVIDENCE_PLUGIN_DISABLED`,
  `EVIDENCE_COLLECTION_UNAVAILABLE` or `EVIDENCE_COLLECTION_FAILED`, the check is skipped and named in the
  `reconcile-check` summary; it never blocks reconcile.
- **Import edges**: none. No source in `devkit-spec` or `devkit-docs` changes, and `.devkit/architecture.toml` is
  unchanged.
- **Dependencies**: `PROP-rule-status-lookup` is dropped from `depends_on`: once a delivered rule's marker is removed,
  its computed status is exactly whether `devkit docs evidence` lists a counted test, so the check needs nothing the
  status lookup adds. Either order of integration works.
- **Exact text** (bundle text cites no repository document IDs):
  1. `spec-sync` `SKILL.md` step 1, the "Planned rules" sub-bullet `SPEC-planned-rule-markers` adds, a nested item:
     "Run `devkit docs evidence <capability ID>... --uncovered` over the capabilities holding a delivered rule. If it
     lists a delivered rule, add a `contract` marker test naming that rule, or state in the `reconcile.md` body why
     the rule has none. If the command reports `EVIDENCE_PLUGIN_DISABLED`, `EVIDENCE_COLLECTION_UNAVAILABLE` or
     `EVIDENCE_COLLECTION_FAILED`, name the skipped check in the `reconcile-check` summary."
  2. `reconcile-reviewer.md` Procedure step 2, a list item after the reimplementability items: "P2: a rule whose
     `[planned: <ID>]` marker the diff removes that `devkit docs evidence <capability ID>... --uncovered` lists and
     whose missing test the `reconcile.md` body does not explain. If the command reports `EVIDENCE_PLUGIN_DISABLED`,
     `EVIDENCE_COLLECTION_UNAVAILABLE` or `EVIDENCE_COLLECTION_FAILED`, name the skipped check in `summary`
     instead."
  3. `drift-reconciliation` playbook §2, after the first paragraph: "In a devkit-spec repository, review each
     selected capability rule by rule and cite each mismatch by its rule ID: `devkit docs evidence <capability
     ID>...` lists each rule's collected `contract` tests. Read a rule marked `[planned: <ID>]` as accepted
     direction, not drift. Record a rule with no collected test as a coverage gap, not a mismatch."
  4. Living Spec, written by Development's `spec-sync`: `CAP-DLV-delivery-workflows` rule 15 adds the P2 finding to
     the `reconcile-reviewer` list; `CAP-DLV-drift-reconciliation` §3 rules 2 and 3 add the per-rule review, planned
     rules as direction and an untested rule as a coverage gap. Design, domain and operations: unaffected, since no
     persisted format, domain term or operational route changes.
- **Size**: `S` holds: text in three bundle files and two capability documents, no code. `dev_effort` stays `low`.
  Verification: `uv run devkit rules check --phase hygiene` on the three assets reports no
  `RULE-agent-asset-wording` warning, the bundle ID scan of `agent-asset-writing` reports only placeholders, and
  `git diff --check` passes.

## 4. Lifecycle & Retirement Criteria

- Decomposed from ~~PROP-capability-contract-status~~ into `MS-capability-contract-status`; the parent draft is deleted in
  the decomposition commit.
- On acceptance: `devkit spec proposal accept reconcile-rule-evidence --by user` (after Planning, or `--direct` for an eligible draft)
  and handoff with `devkit spec proposal handoff reconcile-rule-evidence`; decisions become ADRs at handoff.
- On rejection: no worker runs and status: rejected is never written on the base. One base commit deletes this
  proposal and keeps what is still useful (the rejection ADR when the rejection is lasting, research, open feedback,
  the prerequisite disposition), with the user's decision and reason as a decision sentence in its message (no quote);
  then devkit worktree finish plan-reconcile-rule-evidence --discard deletes the Planning branch unmerged.
