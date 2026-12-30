---
id: SPEC-docs-enrich-decision-first
title: Make kit-docs-enrich present decision-first triage
summary: Let kit-docs-enrich narrow scope by kind or area before scanning, separate straightforward factual fixes from open human decisions, and keep full audit evidence on demand.
status: in-progress
created: 2026-12-30
related_capabilities: [CAP-DIST-essential-bundle]
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-docs-enrich-decision-first] Make kit-docs-enrich present decision-first triage

## 1. Problem Statement & Motivation

**Purpose.** Maintainers need to focus a review on the documentation they care about and see which changes
they can approve together. Ask only about unresolved decisions. Keep exact evidence and drafts available on demand.

The accepted design in `PROP-docs-enrich-decision-first-target` addresses the cost of reading seven details per
option before finding a policy conflict. The baseline recorded in
`docs/reference/materials/2026-12/20261230-docs-enrich-decision-first/scope-and-triage.md` still holds at
`27e4c92b`. Compare the instructions in the skill, without inferring response time or model performance.

## 2. User Stories

- **US-1** As a maintainer, I can review just Intent for failed imports without a preliminary questionnaire.
- **US-2** As a reviewer, I can inspect one draft, approve a subset and decide a policy exception independently.

## 3. Non-Goals

1. **Scope Excluded** — Changing `devkit docs` CLI commands, frontmatter schemas, `intent-writing` attribution rules, or `knowledge-writing` authority rules.
2. **Scope Excluded** — Enabling automatic file writes on a plain `/kit-docs-enrich` invocation without user authorization.
3. **Scope Excluded** — Weakening or skipping Steps 1–3 or Step 5 (structured lookup, Intent source verification, independent `reviewer` challenge, evidence refresh, or post-edit repeat reader lookup).
4. **Scope Excluded** — Redesigning sibling skills (`kit-decision-brief`, `kit-review-triage`, `kit-code-sweep`, `kit-knowledge`).

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Separate straightforward fixes from human decisions

Given a drift review with stale guidance, a fully sourced recurring choice worth recording, a code defect and an unresolved policy conflict,
When the maintainer invokes the review,
Then the maintainer sees the two documentation changes together, the code defect separately and only the conflict as a question.
Preserve the contract when the implementation is wrong. A missing source stays a hold unless a person must settle intent.
Read `global/intent/documentation-drift` Priority and Ask first, `ADR-reconcile-settled-intent` §4 and
`CAP-DIST-essential-bundle#human-choices`. Pay the verification cost even when a factual correction looks obvious.

### [AC-02] Concise default output with evidence on demand

Given five independent verified fixes and a lower-ranked policy question,
When the maintainer requests the default review,
Then show at most five ranked groups in total.
Check that When the maintainer invokes the review,
Then the maintainer sees the question, the scope, the counts and notice of any omitted fix.
Give one short change and target per numbered fix or tight cluster.
Omit empty categories. On “details for 2”, return that item's reader question, lookup trace, consequence, source lines
and exact draft without repeating the whole review. Never treat a detail request as approval.
Read `global/intent/human-interaction` Priority and Left open and `ADR-direct-user-replies` §4.
Keep evidence available in conversation even when omitted from the first reply. Layout and wording stay flexible.

### [AC-03] Decision-ready prompts for open questions

Given an unresolved exception,
When presenting it after verification,
Then show the maintainer a direct question, a recommendation when evidence supports one
and only materially different options with the cases they cover. Include the important consequence of each choice.
Keep any missing check and its impact visible. With only verified fixes, ask for no policy judgment.
Read `CAP-DOCS-documentation-ownership#reasons-to-ask` and `ADR-intent-sources` §4.
Agents retain discretion over reversible wording within scope.

### [AC-04] Preserved edit authority and granular override

Given two numbered fixes and one open question,
When comparing plain invocation, “apply all”, “apply except 2”,
“only 2” and an answer to the question alone. Then the authorized batch subsets are respectively none, both, first, second and none.
No selection of the batch settles the question or authorizes an undisplayed change.
A grant to repair links in one guide at invocation covers only matching repairs after checks.
Hold an edit whose refreshed basis no longer supports the grant. Preserve concurrent work.
After authorized edits, repeat the reader lookup with different wording and the same mode and filters.
Report changes, holds, checks and lookup results.
Read `CAP-DIST-essential-bundle#edit-authority`, `CAP-DIST-essential-bundle#evidence-refresh` and
`CAP-DIST-essential-bundle#reader-verification`. Existing project approvals and their cost still apply.

### [AC-05] Preserved rigor and quiet zero-result exit

Given a maintainer using devkit docs,
When the skill checks for missing guidance,
Then verify the conditional lookup, original human attribution and checks of existing answers.
Challenge concrete edits with a fresh read-only reviewer where permitted and available.
Otherwise disclose that limit and perform the second pass locally.
Without devkit, use permitted existing entries or supplied evidence without setup.
When nothing merits upkeep, give the checked scope and result briefly and stop.
Retain material limitations even in this case.
Read `CAP-DIST-essential-bundle#reader-evidence`, `CAP-DIST-essential-bundle#proposal-challenge`
and `CAP-DIST-essential-bundle#self-contained-skills`. Keep the review effort and standalone fallback.

### [AC-06] Kind-scoped execution and one-line scope check on broad prompts

Given that only explicit invocation starts work,
When using either invocation form with Intent, Knowledge, drift, an area, a path,
a concrete question and a deliberately selected broad pass,
Then start directly within scope, combining any constraints. Sample one consequential path for a broad pass.
Follow only necessary evidence across kinds. State checked and omitted scope.
For a bare request or vague “improve our docs”, expect one short recommendation and choice before deep discovery.
Use at most a quick permitted status check before asking. Recommend drift for a changed entry when relevant.
With no signal, recommend a public reader path and explain why. The chosen scope starts without a repeated question.
A Knowledge focus with general edit permission alone produces neither Knowledge edits nor unsolicited curation candidates.
Read `CAP-DOCS-docs-bundle#knowledge-cue` for this case.
Read `global/intent/essential-skill-invocation` Priority and Left open and `global/intent/docs-knowledge` Priority.
The extra exchange applies only when focus is unclear. Leave the menu and wording open.
