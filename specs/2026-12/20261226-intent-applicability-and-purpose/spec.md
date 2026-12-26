---
id: SPEC-intent-applicability-and-purpose
title: Find applicable Intent and trace broader purposes
summary: Explain each applicable choice and its sources separately from the wider purposes it serves.
status: in-progress
created: 2026-12-26
decomposed_from: PROP-steering-and-intent-hierarchy
related_capabilities: [CAP-DOCS-document-model, CAP-DOCS-document-lookup, CAP-DOCS-namespaces]
related_usecases: [UC-find-the-right-documents]
workflow: sdd-spec-feature
---

# [SPEC-intent-applicability-and-purpose] Find applicable Intent and trace broader purposes

## 1. Problem Statement & Motivation

**Purpose.** A planner can find every applicable trade-off, explain why it applies and follow it to wider goals. A link to a goal grants no additional authority.

### 1. Background & Hypothesis

Today a planner with a feature can follow `Applies`. A planner with a file can find its documented
entrypoints. Neither operation explains that two independent Intent records cover the same file, or
which wider goals either serves. A directory move should change neither answer.

## 2. User Stories

- **US-1**. As a planner following `UC-find-the-right-documents`, I want to compare a feature's declared choices
  with the records covering a change, even before the affected source and test exist.
- **US-2**. As an Intent author, I want to explain the wider goals of a decision without making the consumer adopt them.

## 3. Non-Goals

**Scope Excluded**. Steering placement, reading triggers and migration of scoped values belong to `SPEC-project-steering-reading`.
This work can proceed independently. Exclude inferred adoption, automated interpretation of natural
language, a persistent choice index, a graph schema change and changes to literal entrypoint lookup.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Find the overlap and account for each match

Given project, shop and cart Intent, with cart also adopted by the shop feature,
When an adaptive planner requests the source twice and its test with `--mode adaptive`,
Then the three Priority passages have six path reasons and one adoption reason in shop/adaptive.

Given the cart fixture in the spike, query as an adaptive planner with the source, test and repeated
source. Expect the three records, each selected passage once in `shop/adaptive`, all six distinct
path reasons per corresponding passage set and the additional adoption reason for cart.
Check stock, books, a project pattern crossing packages, two modes, an out-of-situation actor and
a missing file. With a shop `**` pattern, check a package proposal, its supporting files and a
spec whose anchor declares shop. Check global controls for month-level feedback and an unknown
namespace. Show the exclusion in the planner's worked answer even when the metadata matches.
Read `ADR-purpose-grouped-docs` §4 and `DESIGN-choice-identity`. Preserve separate applications
and bases at the cost of tracking every reason. Internal matching and storage remain open.

### [AC-02] Find choices without a filename

Given the shop feature, a shared passage and an independent subject,
When a planner queries by owner, subject or namespace with and without a mode,
Then only the explained form adds reasons and purposes, with exact prose only under `--text`.
Invalid mode, path or path and seed combinations exit 2 with `ARGUMENT_INVALID` before lookup.

Run the three no-file selectors in §5 with and without `--mode`. Show an adoption without patterns,
a subject-only discovery, a shared Steering passage and package and area Steering. Check the old
JSON and text fixtures, reverse consumers, notices and next commands. Confirm a literal file still
resolves and a glob still fails under `docs list --file` with `DOCS_ENTRYPOINTS_PATH_INVALID`.
Read `ADR-steering-documents` §4 with `ADR-purpose-grouped-docs` §4 and `ADR-grouped-docs-only` §4.
Keep existing grouped homes and background limits. Accept separate queries and leave their order open.

### [AC-03] Preserve commitments and package limits

Given two shop features and a local refinement of an exact project passage,
When a planner asks for either feature with a matching path,
Then only the feature adopting that passage in this mode qualifies the refinement.
Unverified sources yield `DOCS_CHOICES_INCOMPLETE`, exit 0 or exit 1 under `--strict`.

Read `ADR-intent-records` §4 and `ADR-human-decision-authority` §4. In a package feature, try a valid
refinement, one relying on a sibling adoption and one relying on a path or parent alone.
Only the first succeeds. Keep the project passage visible with a diagnostic on each invalid refinement.
Review a worked case within delegated discretion and one where a narrow match removes a protected freedom.
Reject the unsupported restriction and keep the protected freedom without asking again.
Separately, give two applicable governing decisions incompatible requirements and no precedence.
Require the planner to identify both sources and refer only that unresolved effect to the responsible
person, with the affected parties, limits, costs and options for reversal.
Check a missing basis, an unsupported association and a partial replacement. Preserve human discretion
at the cost of reading originals. The planner can choose reversible means within the grant.

### [AC-04] Trace a purpose without changing selection

Given a seven-record diamond and chain with distinct owners,
When the planner requests the cart passage in a page of one,
Then the page reports all seven purpose edges and zero additional consumers.

Read `ADR-document-graph-projection` §4 and `CAP-DOCS-document-model#intent-record-form`.
With and without GraphQLite, compare the seven-node fixture across pages, then inject the faulty
links from the spike. Across link-only edits, require the same owner, fragment, selected text,
application, status and consumer set, even for a parent in another mode. Insert a purpose before
Priority and check the shifted offset. Move the file across areas and check the refreshed path
and stable owner. Deduplicate physical passages only within one lookup. Check an ordinary citation
and an edit to the selected prose.
Expect complete valid ancestry or specific diagnostics with usable rows. Keep graph schema unchanged.
Accept validation on read and leave the traversal implementation open.

### [AC-05] Keep the discovery process in the caller's hands

Given an SDD planner looking for a missing source,
When the planner reads the discovery example,
Then it offers the combined path query and preserves direct Scout discovery and original-source checks.

Review the guidance against `ADR-direct-scout-discovery` §4, `ADR-decision-context` §4 and
`ADR-adaptive-host-discretion` §4. In SDD the Host or current worker can ask Scouts directly with an
open question and verifies the originals before a substantive brief. Test a missing link by following
entry, owner, subject and citations before paging through metadata as a last resort. Reject keyword
or embedding fallback and intermediary discovery. Adaptive keeps the method optional. Accept the
extra reads when evidence has gaps. No fixed search order across independent effects is needed.

## 5. Controls and worked examples

### 2. Technical Spike Questions

- Can explicit adoption cover every file? Only if consumers maintain every link, including future
  features. Keep adoption for named features and allow the author to declare coverage once.
- Can a bounded graph query supply all the evidence? A two-parent join fits. A five-edge chain does
  not. The graph also lacks Intent identities. Use the existing choice reader for both answers.
- Can a file settle the Situation? No. The reader can check declarations, modes and source identities.
  The planner verifies actor, effect and exceptions against the governing passages.

The controls and alternatives are in [the spike](../../../docs/decisions/materials/2026-12/20261226-intent-applicability-and-purpose/20261226-intent-applicability-and-purpose-controls.md).
See also [the independent alternatives](../../../docs/decisions/materials/2026-12/20261226-intent-applicability-and-purpose/20261226-intent-applicability-and-purpose-moonshot.md).

### 3. Proposed Design & Impact

#### Planning decisions

Extend `devkit docs choices` in place. A concrete `--mode` requests an explanation for that mode.
Allow repeated literal `--path` inputs with it. Preserve every existing invocation without either flag.
Without files, use existing selectors to discover sources and adoptions. With files, union path matches
with the optional feature's valid choices. Neither route fabricates an adoption.

An author can add these fields to one existing record. Each declaration must follow the decision
in `Basis`. Leave an unsupported association out. Keep the required sections, including `Examples`.

```markdown
---
paths:
  - "packages/shop/src/cart/**"
  - "packages/shop/tests/cart/**"
---

## Purpose

Advances: global/intent/accessible-checkout
Advances: shop/intent/clear-prices
```

A parent names the whole record because one record owns one trade-off. The selected passage
points to that record. Give the planner every edge behind the explanation, including both routes
to a common purpose. A reader can follow the owner key for details without loading parent bodies.
An ordinary mention remains prose. See `ADR-intent-coverage-and-purpose`.

#### From discovery to application

1. Before filenames are known, start with `devkit docs choices --owner CAP-SHOP-cart --namespace shop --mode adaptive --text`.
   Compare with `--subject checkout` in the same namespace. A package-only inventory uses
   `--namespace shop --mode adaptive` when narrower evidence leaves a gap.
   A linkless record can appear by subject or package without becoming a feature adoption.
   Check matching Situation and Basis in area-free records too.
2. Once paths are known, add `--path packages/shop/src/cart/total.py` to the feature query.
   Include the test path in the same request. For work crossing roots select `--all-namespaces`.
   Run separate queries for each relevant mode, including special dispatch modes.
3. Compare the actor, entry and effect against each Situation. Read the original clause, exceptions,
   grants and partial replacements. Report which choices actually apply with their evidence.
   Identify rejected candidates and why. If two priorities conflict, show both sources, the effect,
   costs and reversal options. Preserve protected outcomes and continue independent work.
   Refer only an unresolved effect to the responsible person. A successful query grants no authority.

### 4. Delivery checks

Keep Development at medium effort. The declarations and query are opt-in. No persisted data conversion
or release is required. Retire this direction into the implemented contracts after the controls pass,
the planner can explain the cart example from the original decisions and no prior invocation changes.

## 6. Worked verification

These are fixture decisions. The commands read metadata. The planner compares the customer,
entry, effect and exceptions with the original clauses.

### Checkout

In `test_checkout_explains_the_union_and_replays_the_page`, the adaptive feature alone finds cart.
Adding the source and test, with the source repeated, gives three Priority passages in shop/adaptive.
Each has two file reasons. Cart also has the direct feature adoption. The reverse consumer list
stays identical. The same file names need no files on disk.

The project decision ADR-base §4 protects keyboard access. ADR-shop §4 requires a visible total
before payment. ADR-cart §4 puts it above the payment button. Their Situations cover customer
checkout and exclude staff exports. Keep the total above the button and use reversible button
wording that preserves keyboard operation. The export actor gets none of these constraints even
if the file matches all three records. A purpose link to price clarity explains the placement.
It does not make every price preference a checkout requirement.

### Limits and conflicts

- Under the controls' project grant, ordering the total is local discretion. An otherwise identical
  local refinement that requires a pointer removes keyboard access. Reject that requirement even
  with a matching pattern and a `Within` line. Keep keyboard access without asking for it again.
- For a separate conflict control, fixture decisions A §4 and B §4 respectively require the total
  immediately before and immediately after the same button in focus order. Both cover these customers.
  Neither has precedence. Keep the current order while referring just this conflict to the checkout
  owner. Changing it affects keyboard users and the shop team, costs another focus-order review and
  regression run, and can be reversed by restoring the original markup. Continue unrelated copy edits.
- Omit an unsupported path or purpose. Where a basis cannot be checked, preserve existing commitments,
  repair the source and rerun. A replacement of a phone requirement changes no post-dispatch fee.
  The partial replacement fixture in `test_settled_decisions_lookup.py` verifies that distinction.

### Missing adoption

For the unlinked cancellation record, the source entry reaches the order feature. Its owner and
declared subject lead only to the form. Check cited rules and decisions, then relevant area and
area-free records. For a remaining gap, page through decision summaries. Use complete metadata
only to finish that gap or verify absence. The standalone commands in the guidance tests find
the cancellation record without text search or an embedding model. An SDD worker may send an
open question directly to a Scout, but still verifies originals before a substantive brief.
In Adaptive the discovery method stays optional. The existing design reading triggers still apply.
