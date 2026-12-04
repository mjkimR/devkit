---
id: PROP-planned-rule-markers
title: In-text planned and partial rule markers with relaxed living-spec guidance
summary: Adds visible planned and partial markers on capability rule titles with a non-blocking hygiene notice, and relaxes current-state-only guidance so accepted direction is written in the real contract.
status: accepted                     # draft | reviewing | accepted | rejected
created_at: 2026-12-03
target_area: capabilities/documents/
priority: high                        # critical | high | medium | low
size: M                               # S | M | L | XL (XL: would need two or more specs or task kinds; decompose before Planning)
planning_effort: medium               # low | medium | high (hint for Planning)
dev_effort: medium                    # low | medium | high (hint for Development)
milestone: MS-capability-contract-status
depends_on: [SPEC-capability-rule-ids, SPEC-unmerged-proposal-rejection]
boundaries:
  owns:
    - packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/
    - packages/devkit-spec/src/devkit_spec/features/proposals/
    - packages/devkit-spec/src/devkit_spec/features/governance/
    - packages/devkit-spec/src/devkit_spec/features/worker/
    - packages/devkit-spec/src/devkit_spec/base/errors.py
    - packages/devkit-spec/pyproject.toml
    - packages/devkit-docs/src/devkit_docs/features/documents/
    - packages/devkit-docs/src/devkit_docs/features/governance/
    - docs/capabilities/
    - docs/usecases/governance/UC-keep-the-living-spec-consistent.md
    - packages/devkit-docs/tests/
    - packages/devkit-spec/tests/
  excludes:
    - docs/decisions/
    - specs/
task_kind: feature                    # feature | bugfix: the spec follows sdd-spec-<task_kind>
decomposed_from: PROP-capability-contract-status
workflow: sdd-proposal
---

# [PROP-planned-rule-markers] In-text planned and partial rule markers with relaxed living-spec guidance

## 1. Background & Hypothesis

This proposal is decomposed from the draft ~~PROP-capability-contract-status~~ (size XL, last present at 18da2c8dd). That draft found that
capability documents must describe current behavior only (`living-spec-writing`; spec constitution §2 calls `docs/`
"the Living Spec: the current capabilities"), so accepted direction lives in separate prose such as a proposal's or
spec's `target-docs.md`. An agent reading a capability cannot see what is accepted but not yet built, and links between
a rule, its decisions, its code and its verifying tests are loose and document-level. The Living Spec then held 59 CAP
documents (about 14k lines) with 654 bold-named numbered rules, only 33 of which cite their enforcing check.

Because capability documents must describe current behavior only, accepted direction lives in `target-docs.md`
prose outside the contract. Some CAP documents already carry ad-hoc planned or follow-up wording against the current
rule (for example `CAP-COLL-shared-artifacts` and `CAP-HARN-agent-guidance`), which shows the need without a convention
for it.

Hypothesis (inherited): when each capability rule has a stable ID, evidence tests point at that ID, status is computed
from those tests and from a visible in-text marker, and accepted direction is written in place with that marker,
agents read one contract for both current behavior and the direction to stay compatible with, and evidence gaps become
measurable instead of anecdotal.

## 2. Technical Spike Questions

- **Q4**: Exact syntax of the planned marker (`[planned: PROP-…|SPEC-…]`) and the `partial` marker on a rule title, and how `RULE-*` checks parse them without false matches in examples.

## 3. Proposed Design & Impact

Decided direction inherited from the parent (user), numbered as in the parent:

5. Planned direction is written directly in CAP bodies with a visible in-text marker on the rule title, for example
   `[planned: PROP-…|SPEC-…]`, so a raw file read cannot mistake it for current behavior. By convention the base
   branch carries only direction from an accepted proposal or an open spec; a proposal under review writes it in its
   own worktree. A planned rule with no work reference, or one referencing a terminal work item, yields a hygiene
   notice (for example `PLANNED_WITHOUT_WORK`) and never blocks.
6. Agent guidance: a planned rule is a constraint to design toward and stay compatible with, not work to do unless
   the current task is the referenced PROP or SPEC.
9. The "current behavior only" constraint in `living-spec-writing` and the constitution §2 wording are relaxed
   accordingly, and `target-docs.md` shrinks to what the CAP bodies cannot carry.

Scope:

- Define the planned and partial marker syntax and parsing that ignores examples.
- Add a non-blocking `PLANNED_WITHOUT_WORK` notice for a planned rule with no work reference or a terminal one.
- Relax `living-spec-writing` and the constitution §2 wording (spec bundle `AGENTS.md.jinja`).
- Guidance: planned rules are compatibility constraints, implemented only when the current task is the referenced PROP
  or SPEC.
- Shrink `target-docs.md` scaffolding and guidance to what CAP bodies cannot carry.
- Replace ad-hoc planned or follow-up wording (for example in `CAP-COLL-shared-artifacts` and `CAP-HARN-agent-guidance`)
  with markers.

Sequencing: Depends on `SPEC-capability-rule-ids` and `SPEC-unmerged-proposal-rejection`. Must precede
`PROP-rule-status-lookup`. Its Development integrates only after `SPEC-unmerged-proposal-rejection` lands, so the
rejection procedure no longer merges a rejected Planning branch and no rejected direction reaches the base as planned
rules.

Non-Goals:

- Hand-maintained status documents or status fields.
- Storing generated status reports, test results or per-rule verification SHAs.
- Blocking checks for planned rules without work.
- Usecase-derived status display in the viewer (deferred by the user; a later proposal may add it).
- Computing rule status from markers or tests (`PROP-rule-status-lookup`).

Transition cost is not a constraint (user).

### Planning decisions

Q4 is settled by `PADR-rule-markers`; where direction lives and who writes it by `PADR-planned-direction-placement`.
The exact Living Spec and guidance changes are in `PROP-planned-rule-markers-target`.

- **Q4, syntax**: `N. **Name**: [planned: <ID>] <rule text>`, the marker right after the bold name and its colon
  (also read without the colon); a bracket followed by `:` is a link label the document model masks, so it is never
  a marker. `[partial]` takes no argument and means a lasting limit stated in the rule, so remaining
  work is a separate planned rule. One marker per rule; the marker never changes the rule slug.
- **Q4, examples**: markers are read only at that position on rule item lines of capability documents, so fences,
  indented code, comments, prose, nested and unnamed items and other document kinds never match. A
  `[planned`/`[partial` bracket at the position that does not parse is still a marker, with no valid work, so it
  surfaces instead of reading as current behavior.
- **Q4, references**: a `planned` marker names exactly one `PROP-` or `SPEC-` ID; the ID is a parsed body reference
  flagged `marker: planned`, so handoff rewrites it to the spec ID and `devkit docs refs <ID> --direction in` lists
  the planned rules. `RULE-document-reference` never reports a marker reference, so nothing blocks; its fix still
  rewrites alias and handed-off targets in markers. A planned rule cites only documents that exist on its branch.
- **Q4, notices**: devkit-spec's `devkit.hygiene` extension `spec-planned-rules` (whole-workspace
  `devkit rules check -p hygiene` only) returns `NOTICE` advisories `SPEC_PLANNED_WITHOUT_WORK` (no valid PROP/SPEC
  ID), `SPEC_PLANNED_WORK_ENDED` (rejected proposal, completed spec, or nothing resolves; a missing `PROP-<slug>`
  follows to `SPEC-<slug>`) and `SPEC_PARTIAL_MALFORMED`. Status comes from the document index; draft, reviewing
  and accepted proposals and unfinished specs raise nothing. A hygiene extension rather than a `RULE-*` rule because
  rule violations carry no code of their own.
- **Placement**: Planning writes added rules and replacing rules (new name, first sentence `Replaces **<name>**.`) as
  planned rules in the owner capability documents on `plan-<slug>`; removals, new or retired documents, non-rule
  sections, use cases, Screens, architecture and governance stay in `target-docs.md`, whose `targets` also list the
  capability files with planned rules and become the Planning write scope (`devkit spec worker inspect` derives it).
  `spec-sync` removes delivered markers and gives a delivered replacement the replaced rule's name, so rule IDs
  survive behavior changes.
- **Rejection** (q1, user): a rejected proposal's `plan-<slug>` branch is never merged, so its planned rules never
  reach the base; the rejection is recorded as an ADR stating the direction not taken and why, and the branch is
  deleted. The Host refined it, and the user accepted the refinements: an ADR only for a lasting rejection likely to come up again, useful research carried
  into that ADR or `docs/materials/` first, incoming edges handled by the existing prerequisite disposition and
  feedback retirement, and a draft with no Planning branch deleted as today. Changing the procedure touches rule 9 of
  `CAP-DLV-proposal-planning`, `CAP-DLV-proposal-authoring` (`SPEC_PROPOSAL_REJECTED_PENDING`),
  `CAP-DLV-delivery-workflows`, two use cases, about a dozen spec bundle files and the rejected-proposal hygiene code
  (`materials/rejection-procedure-follow-up.md`), applies to every proposal with or without planned rules, and is
  deliverable alone. The user chose to split it (challenger round 2): `SPEC-unmerged-proposal-rejection` owns it;
  this proposal changes no rejection text and depends on it for the order above. Its own paths that end a
  proposal without delivery do change: a Planning return for decomposition restores the capability files in
  `targets` to their merge-base content, and a supersede or abandon close deletes the proposal's planned rules
  (`PADR-planned-direction-placement` 4; challenger round 2).
- **Guidance**: exact new wording for the docs constitution, `living-spec-writing`, `capability-writing`, the
  capability template, the spec constitution §2, `planning.md`, the `planning-worker` contract, the Planning payload,
  `proposals-catalog.md`, `spec-sync` and the `target-docs.md` scaffold is in the blueprint §4-§5.
- **Ad-hoc wording**: four places describe unaccepted future direction (`CAP-COLL-shared-artifacts`,
  `CAP-COLL-work-scope-registry`, `CAP-HARN-agent-guidance`, `CAP-DIST-in-repo-bundles` §7); none is on a rule or
  names accepted work, so they become current-state limits or are deleted rather than converted to markers. No
  existing `partial` case was found; the first one is written when a delivered rule needs it.
- **Boundaries**: `owns` adds the documents parser and governance features of devkit-docs, devkit-spec's governance
  and worker features, its error module and `pyproject.toml` (entry point), and one use case. No
  `.devkit/architecture.toml` change: every new import follows an existing `feature_dependencies` edge.
- **Size**: one spec, one task kind, small code in four features and text in about fifteen files; `M` holds with the
  rejection procedure left to `SPEC-unmerged-proposal-rejection` (with it, about thirty files and a second code area: beyond `M`).
  `dev_effort` stays `medium`.

## 4. Lifecycle & Retirement Criteria

- Decomposed from ~~PROP-capability-contract-status~~ into `MS-capability-contract-status`; the parent draft is deleted in
  the decomposition commit.
- On acceptance: `devkit spec proposal accept planned-rule-markers --by user` (after Planning, or `--direct` for an eligible draft)
  and handoff with `devkit spec proposal handoff planned-rule-markers`; decisions become ADRs at handoff.
- On rejection: no worker runs and status: rejected is never written on the base. One base commit deletes this
  proposal and keeps what is still useful (the rejection ADR when the rejection is lasting, research, open feedback,
  the prerequisite disposition), with the user's decision and reason as a decision sentence in its message (no quote);
  then devkit worktree finish plan-planned-rule-markers --discard deletes the Planning branch unmerged.
