---
id: PROP-capability-contract-status
title: Status-marked capability contracts with rule-level evidence
summary: Turn capability documents into status-marked target contracts whose numbered rules carry stable slug IDs, test-marker evidence and computed status, so agents can write accepted direction in the real contract and see what is built, unverified or planned.
status: draft                         # draft | reviewing | accepted | rejected
created_at: 2026-12-03
target_area: capabilities/documents/
priority: high                        # critical | high | medium | low
size: XL                              # S | M | L | XL (XL: would need two or more specs or task kinds; decompose before Planning)
planning_effort: medium               # low | medium | high (hint for Planning)
dev_effort: medium                    # low | medium | high (hint for Development)
boundaries:
  owns:
    - docs/capabilities/
    - packages/devkit-docs/src/devkit_docs/
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/
    - packages/devkit-spec/src/devkit_spec/features/governance/
    - packages/devkit-spec/src/devkit_spec/features/proposals/
    - packages/devkit-catalog/src/devkit_catalog/maintenance/bundle/playbooks/drift-reconciliation.md
    - pyproject.toml
    - packages/devkit-adaptive/tests/
    - packages/devkit-advisory/tests/
    - packages/devkit-catalog/tests/
    - packages/devkit-cli/tests/
    - packages/devkit-core/tests/
    - packages/devkit-dist/tests/
    - packages/devkit-docs/tests/
    - packages/devkit-mcp/tests/
    - packages/devkit-spec/tests/
    - packages/devkit-starter/tests/
    - packages/devkit-viewer/tests/
    - packages/devkit/tests/
    - tools/devkit-dev/tests/
  excludes:
    - docs/decisions/
    - specs/
task_kind: feature                    # feature | bugfix: the spec follows sdd-spec-<task_kind>
workflow: sdd-proposal
---

# [PROP-capability-contract-status] Status-marked capability contracts with rule-level evidence

## 1. Background & Hypothesis

Capability documents must describe current behavior only: the `living-spec-writing` instruction requires current-state
writing, and the spec constitution §2 calls `docs/` "the Living Spec: the current capabilities". Intended direction
lives in separate prose (a proposal's or spec's `target-docs.md`). As a result:

- An agent cannot write accepted direction in the real contract, so it cannot see what is accepted but not yet built
  when it reads a capability.
- Links between a capability rule, the decisions behind it, the code that implements it and the tests that verify it
  are loose and document-level.

Evidence from the current Living Spec:

- 59 CAP documents (about 14k lines) hold 654 bold-named numbered rules; only 33 cite their enforcing check.
- Code entrypoints are document-level; directory-level entrypoints churn 62–75 commits per 60 days, so they say little
  about which code serves which rule.
- Some CAP documents cite ADR IDs that do not exist, copied from CLI examples.
- `CAP-DLV-proposal-lifecycle` mixes three or more capabilities in one document.
- Some CAP documents already carry planned or follow-up wording against the current rule (for example
  `CAP-COLL-shared-artifacts` and `CAP-HARN-agent-guidance`), which shows the need without a convention for it.

Background: commit-anchored status audits that separate decision state from implementation state and treat
"unverified" as a first-class value informed this direction.

Hypothesis: when each capability rule has a stable ID, evidence tests point at that ID, status is computed from those
tests and from a visible in-text marker, and accepted direction is written in place with that marker, agents can read
one contract for both current behavior and the direction to stay compatible with, and the evidence gaps become
measurable instead of anecdotal.

## 2. Technical Spike Questions

- **Q1**: Slug derivation: how does a rule name map to `CAP-X#slug` (normalization, collision handling inside one
  document), and what happens to a slug when a rule is renamed (alias, `devkit rules fix` rewrite, or a check)?
- **Q2**: Where does the `contract` pytest marker live so every package's suite registers and validates it at collection
  (root `pyproject.toml`, a shared plugin in `devkit-core` or `devkit-docs`), without adding a forbidden import edge?
- **Q3**: How is "latest result" of an evidence test obtained for the lookup and the per-area report: a run at HEAD,
  a selective run of the linked tests, or a result file produced by the test run, given that reports are never stored?
- **Q4**: Exact syntax of the planned marker (`[planned: PROP-…|SPEC-…]`) and the `partial` marker on a rule title,
  and how `RULE-*` checks parse them without false matches in examples.
- **Q5**: Which feature owns rule-level lookup (`docs show CAP-X#slug`) and the per-area status report, and which
  `feature_dependencies` edges in `.devkit/architecture.toml` that requires.
- **Q6**: How does `CAP-DLV-proposal-lifecycle` split, and which inbound references need repointing
  (`devkit docs refs`)?
- **Q7**: Does derived usecase status (from linked system steps) appear anywhere in this work, for example the viewer,
  or is it deferred?

## 3. Proposed Design & Impact

Decided direction (user):

1. Capability documents become status-marked target contracts. Existing bold-named numbered rules get stable slug IDs,
   `CAP-X#slug`, derived from the rule name and never from sequence numbers; `devkit docs resolve` and
   `devkit docs refs` address them.
2. Evidence links live in tests through a pytest marker, for example `@pytest.mark.contract("CAP-X#slug")`, validated
   at collection: an unknown ID fails collection. A coverage report is generated from the markers.
3. Rule status is computed, never hand-written: `implemented` when the linked evidence tests pass, `unverified` when no
   evidence exists, `planned` when the in-text planned marker is present. Only `partial` (for example a
   platform-limited rule) gets a short explicit marker.
4. No last-verified SHA is stored per rule; staleness comes from test results and the existing `drift-reconciliation`
   playbook.
5. Planned direction is written directly in CAP bodies with a visible in-text marker on the rule title, for example
   `[planned: PROP-…|SPEC-…]`, so a raw file read cannot mistake it for current behavior. By convention the base
   branch carries only direction from an accepted proposal or an open spec; a proposal under review writes it in its
   own worktree. A planned rule with no work reference, or one referencing a terminal work item, yields a hygiene
   notice (for example `PLANNED_WITHOUT_WORK`) and never blocks.
6. Agent guidance: a planned rule is a constraint to design toward and stay compatible with, not work to do unless the
   current task is the referenced PROP or SPEC.
7. ADR links are extracted from in-rule citations and filtered by existence; there is no per-rule decisions field.
   Entrypoints stay document-level by default, are optional per rule, and are file-level only.
8. A lookup (for example `devkit docs show CAP-X#slug`) assembles the rule text, the extracted ADRs with their status,
   the evidence tests with their latest result, the entrypoints and the planned marker. A per-area status report is
   generated at HEAD as JSON, anchored to the commit and never stored.
9. Reconcile keeps its prose rewrite and diff evidence and adds an item-level check: a rule moving from planned to
   implemented has evidence. The "current behavior only" constraint in `living-spec-writing` and the constitution §2
   wording are relaxed accordingly, and `target-docs.md` shrinks to what the CAP bodies cannot carry. Usecase status
   may be derived from linked system steps for display only, never as a gate. The document-level capability `status`
   (`draft | active | deprecated`) keeps its lifecycle meaning, distinct from computed rule status.

Impact:

- Docs bundle: `capability-writing` and `living-spec-writing` instructions and the capability template; document
  model, resolve, refs and a rule-level lookup in `devkit-docs`; new or extended `RULE-*` checks for rule IDs, planned
  markers and ADR citation existence.
- Spec bundle: constitution §2 wording, `target-docs.md` scaffolding and guidance, the reconcile contract rule and the
  `reconcile-reviewer` instructions.
- Catalog: the `drift-reconciliation` playbook gains the item-level view.
- Tests across all packages gain `contract` markers during evidence backfill.
- `docs/capabilities/`: slug IDs on every numbered rule, the `CAP-DLV-proposal-lifecycle` split, and planned markers
  replacing ad-hoc planned or follow-up wording.

Non-Goals:

- Hand-maintained status documents or status fields.
- Storing generated status reports or per-rule verification SHAs.
- Blocking checks for planned rules without work.

Transition cost is not a constraint (user).

Candidate phases for decomposition (not binding):

- (a) Split `CAP-DLV-proposal-lifecycle`, assign slug IDs and extend `docs resolve`/`docs refs` to rule IDs.
- (b) The `contract` test marker, collection validation and the coverage report.
- (c) Computed status, the rule lookup assembly and the per-area report.
- (d) The planned marker, the writing-guidance and constitution change, hygiene notices and the reconcile item check.
- (e) Evidence backfill across CAP documents.

## 4. Lifecycle & Retirement Criteria

- `size: XL`: Backlog decomposes this draft through the `decomposer` before any child starts Planning.
- On decomposition, each child is created with `--decomposed-from PROP-capability-contract-status`, and this draft is
  deleted in the same commit.
- Retire when all children are completed or explicitly dropped by the user.
