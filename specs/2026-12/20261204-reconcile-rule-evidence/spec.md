---
id: SPEC-reconcile-rule-evidence
title: Item-level reconcile check for planned-to-implemented rules
summary: Adds an item-level reconcile check that a rule moving from planned to implemented has at least one collected contract marker test, alongside the existing prose rewrite and diff evidence.
status: completed
created: 2026-12-04
depends_on:
  - SPEC-planned-rule-markers
decomposed_from: PROP-capability-contract-status
related_capabilities:
  - CAP-DLV-delivery-workflows
  - CAP-DLV-drift-reconciliation
  - CAP-DOCS-contract-evidence
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-reconcile-rule-evidence] Item-level reconcile check for planned-to-implemented rules

## 1. Problem Statement & Motivation

Handed off from proposal PROP-reconcile-rule-evidence on 2026-12-04, decomposed from the draft
~~PROP-capability-contract-status~~ into the capability contract status milestone.

Reconcile checks Living Spec changes as prose rewrites with diff evidence. Since `SPEC-planned-rule-markers`,
accepted direction is written in capability bodies as rules marked `[planned: <ID>]`, and `spec-sync` removes the
marker of each rule the work delivers. Nothing then shows that the delivered rule's behavior has a test: a rule can
lose its marker without evidence, and its computed status silently becomes `unverified`.

The evidence already exists on the base: `devkit docs evidence <capability ID>... --uncovered`
(`CAP-DOCS-contract-evidence`) lists, from one pytest collection and without reading results, the rules with no
counted `contract` marker test. This spec makes reconcile, its independent reviewer and the manual drift review use
it rule by rule. Rule status stays computed (`implemented` with a collected `contract` test, `unverified` without,
`planned` with the marker); test results are never fetched or stored, because the base is trusted green through the
CI and integration gates.

Premises checked against the base `82e5d88a4`: the `spec-sync` "Planned rules" sub-bullet, the `--uncovered`
option, the codes `EVIDENCE_PLUGIN_DISABLED`, `EVIDENCE_COLLECTION_UNAVAILABLE` and `EVIDENCE_COLLECTION_FAILED`,
and `CAP-DLV-delivery-workflows` rule 15 all exist as the proposal assumed.

### Planning decisions (user, carried)

- **Placement**: the check is a step of the reconcile procedure (`spec-sync`) the implementer runs at every effort,
  mirrored as a `reconcile-reviewer` finding; `RULE-reconcile-contract` is unchanged, since a rule would run a pytest
  collection inside the commit gate and need a new `devkit_spec` to `devkit_docs.features.evidence` feature edge.
- **Reuse**: delivered rules are the ones `spec-sync` already lists with `devkit docs refs SPEC-<slug> --direction in`
  and whose marker it removes; their evidence comes from the landed `devkit docs evidence ... --uncovered`.
- **Severity**: a delivered rule with no collected `contract` test and no stated reason is a `P2` `reconcile-check`
  finding, waivable with a reason through the existing review loop. A rule may stay untested when `reconcile.md`
  says why; its computed status is then `unverified`, which stays visible.
- **Unavailable collection**: on any of the three collection codes the check is skipped and named in the
  `reconcile-check` summary; it never blocks reconcile.

### Exact texts

1. `spec-sync` step 1, nested under the "Planned rules" sub-bullet: "Run `devkit docs evidence <capability ID>...
   --uncovered` over the capabilities holding a delivered rule. If it lists a delivered rule, add a `contract` marker
   test naming that rule, or state in the `reconcile.md` body why the rule has none. If the command reports
   `EVIDENCE_PLUGIN_DISABLED`, `EVIDENCE_COLLECTION_UNAVAILABLE` or `EVIDENCE_COLLECTION_FAILED`, name the skipped
   check in the `reconcile-check` summary."
2. `reconcile-reviewer` Procedure step 2, a list item after the reimplementability items: "P2: a rule whose
   `[planned: <ID>]` marker the diff removes that `devkit docs evidence <capability ID>... --uncovered` lists and
   whose missing test the `reconcile.md` body does not explain. If the command reports `EVIDENCE_PLUGIN_DISABLED`,
   `EVIDENCE_COLLECTION_UNAVAILABLE` or `EVIDENCE_COLLECTION_FAILED`, name the skipped check in `summary` instead."
3. `drift-reconciliation` playbook §2, after the first paragraph: "In a devkit-spec repository, review each selected
   capability rule by rule and cite each mismatch by its rule ID: `devkit docs evidence <capability ID>...` lists
   each rule's collected `contract` tests. Read a rule marked `[planned: <ID>]` as accepted direction, not drift.
   Record a rule with no collected test as a coverage gap, not a mismatch."

## 2. User Stories

- **US-1**: As an implementing agent, I want reconcile to tell me when a rule I deliver has no collected `contract`
  test, so that I add the test or state why the rule has none.
- **US-2**: As a `reconcile-reviewer`, I want a defined finding for a delivered rule without evidence, so that the
  gap is reported at a known severity instead of passing unnoticed.
- **US-3**: As a developer running drift reconciliation, I want to review capabilities rule by rule with their
  collected tests, so that planned direction is not reported as drift and untested rules show as coverage gaps.

## 3. Non-Goals

1. **Scope Excluded**: a change to `RULE-reconcile-contract`, any source in `devkit-spec` or `devkit-docs`, a new
   code, notice or blocking check, or a new feature edge in `.devkit/architecture.toml`.
2. **Scope Excluded**: hand-maintained status documents or fields, and stored status reports, test results or
   per-rule verification SHAs.
3. **Scope Excluded**: running tests or reading test results during reconcile; checks of planned rules whose work
   has not started; usecase-derived status display in the viewer.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] spec-sync runs the item-level evidence check on delivered rules

- **Given** the `spec` bundle's `spec-sync` skill source
- **When** a reader opens step 1's "Planned rules" sub-bullet
- **Then** it holds one nested item whose text is exact text 1, apart from line wrapping

### [AC-02] reconcile-reviewer reports an unexplained delivered rule without evidence as P2

- **Given** the `reconcile-reviewer` role source
- **When** a reader opens Procedure step 2
- **Then** the item after the reimplementability items is exact text 2, apart from line wrapping

### [AC-03] drift reconciliation reviews rule by rule

- **Given** the `maintenance` bundle's `drift-reconciliation` playbook
- **When** a reader opens §2 "Collect evidence"
- **Then** the paragraph right after the first is exact text 3, apart from line wrapping

### [AC-04] The Living Spec states the delivered contract

- **Given** the change's Living Spec reflection
- **When** `CAP-DLV-delivery-workflows` rule 15 and `CAP-DLV-drift-reconciliation` section 3 rules 2 and 3 are read
- **Then** rule 15 names the implementer's `spec-sync` check, the reviewer's `P2` finding and its skip on the three
  collection codes, and rules 2 and 3 state the per-rule review, planned rules as direction and an untested rule as a
  coverage gap
- **And** `uv run devkit rules check --ci --base 82e5d88a4` exits `0`

### [AC-05] The changed assets stay clean and synced

- **Given** the three changed bundle assets
- **When** `uv run devkit rules check --phase hygiene` and `uv run devkit sync --check` run
- **Then** hygiene reports no `RULE-agent-asset-wording` warning for them, the added bundle text cites no repository
  document ID other than placeholders, `sync --check` exits `0` and `git diff --check` reports nothing

## 5. Assumptions

1. The exact texts are applied verbatim; only Markdown line wrapping follows the surrounding file.
2. `UC-reconcile-living-spec-drift` is unaffected: its steps 3 and 3a already require evidence per finding and
   coverage gaps with reasons; reading rule by rule refines `CAP-DLV-drift-reconciliation` only.
3. The existing reconcile-reviewer guidance test counted every `P` item of Procedure step 2, so it is scoped to the
   nested reimplementability items, and a `contract` test of rule 15 checks the AC-01 and AC-02 texts. The playbook
   text of AC-03 is checked by exact search.
