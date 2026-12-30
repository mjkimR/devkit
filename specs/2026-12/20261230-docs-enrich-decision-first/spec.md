---
id: SPEC-docs-enrich-decision-first
title: Make kit-docs-enrich present decision-first triage
summary: Let kit-docs-enrich narrow scope by kind or area before scanning, separate straightforward factual fixes from open human decisions, and keep full audit evidence on demand.
status: planned
created: 2026-12-30
related_capabilities: []
related_usecases: []
workflow: sdd-spec-feature
---
<!-- devkit:skeleton -->

# [SPEC-docs-enrich-decision-first] Make kit-docs-enrich present decision-first triage

## 1. Problem Statement & Motivation

Handed off from proposal PROP-docs-enrich-decision-first on 2026-12-30.
- **Preserved Materials**: `docs/reference/materials/2026-12/20261230-docs-enrich-decision-first`
- Target Docs Blueprint: `PROP-docs-enrich-decision-first-target` (Living Spec targets for this plan and reconcile.md)

**Purpose.** Maintainers invoking `/kit-docs-enrich` should be able to target only the documentation axis they care about (such as Intent, Knowledge, or recent drift) and act on the result in seconds: confirm a concise batch of straightforward documentation fixes and answer only the one or two questions that genuinely require human judgment. Today the skill neither narrows scans cleanly by document kind nor separates mechanical fixes from open decisions, so a broad invocation triggers wide exploration and dumps a multi-part audit form that forces the user to read dozens of repetitive fields before deciding anything. A revision that adds a mandatory upfront questionnaire on already-focused requests, merely shortens prose while still mixing mechanical corrections with open trade-offs, or edits files silently without permission would miss the point. Assumed: full evidence traces, exact line citations, and drafted passages remain available in conversation on demand rather than being discarded.

### 1. Background & Hypothesis

At `47c64342`, `kit-docs-enrich/SKILL.md` lines 20–22 already restrict an unfocused review to one consequential path.
The skill chooses it without checking which kind of guidance matters to the maintainer.
Lines 79–85 require seven details per option and then invite selection by number.
`CAP-DIST-essential-bundle#useful-changes` requires the question, risk, source, destination and wording for each group.
The seven-field format comes from the skill.

In the reported Intent review, a maintainer needed to distinguish several factual fixes from one policy conflict.
The full audit obscured that choice. A short batch and a concrete question made the next action clear.
The hypothesis is that choosing scope up front when needed and exposing evidence on request will reduce unrelated reading
while retaining the same verification. The checks below concern observable guidance, with no timing claim.

## 2. User Stories

- **US-1**: As a developer/agent, I want to implement Make kit-docs-enrich present decision-first triage so that system capabilities are extended.

## 3. Non-Goals

1. **Scope Excluded** — Changing `devkit docs` CLI commands, frontmatter schemas, `intent-writing` attribution rules, or `knowledge-writing` authority rules.
2. **Scope Excluded** — Enabling automatic file writes on a plain `/kit-docs-enrich` invocation without user authorization.
3. **Scope Excluded** — Weakening or skipping Steps 1–3 or Step 5 (structured lookup, Intent source verification, independent `reviewer` challenge, evidence refresh, or post-edit repeat reader lookup).
4. **Scope Excluded** — Redesigning sibling skills (`kit-decision-brief`, `kit-review-triage`, `kit-code-sweep`, `kit-knowledge`).

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Separate straightforward fixes from human decisions

Given a drift review with stale guidance, a fully sourced recurring choice worth recording, a code defect and an unresolved policy conflict,
the maintainer sees the two documentation changes together, the code defect separately and only the conflict as a question.
Preserve the contract when the implementation is wrong. A missing source stays a hold unless a person must settle intent.
Read `global/intent/documentation-drift` Priority and Ask first, `ADR-reconcile-settled-intent` §4 and
`CAP-DIST-essential-bundle#human-choices`. Pay the verification cost even when a factual correction looks obvious.

### [AC-02] Concise default output with evidence on demand

With five independent verified fixes and a lower-ranked policy question, show at most five ranked groups in total.
Check that the maintainer sees the question, the scope, the counts and notice of any omitted fix.
Give one short change and target per numbered fix or tight cluster.
Omit empty categories. On “details for 2”, return that item's reader question, lookup trace, consequence, source lines
and exact draft without repeating the whole review. Never treat a detail request as approval.
Read `global/intent/human-interaction` Priority and Left open and `ADR-direct-user-replies` §4.
Keep evidence available in conversation even when omitted from the first reply. Layout and wording stay flexible.

### [AC-03] Decision-ready prompts for open questions

For an unresolved exception, show the maintainer a direct question, a recommendation when evidence supports one
and only materially different options with the cases they cover. Include the important consequence of each choice.
Keep any missing check and its impact visible. With only verified fixes, ask for no policy judgment.
Read `CAP-DOCS-documentation-ownership#reasons-to-ask` and `ADR-intent-sources` §4.
Agents retain discretion over reversible wording within scope.

### [AC-04] Preserved edit authority and granular override

Compare the same two numbered fixes and one open question under plain invocation, “apply all”, “apply except 2”,
“only 2” and an answer to the question alone. The authorized batch subsets are respectively none, both, first, second and none.
No selection of the batch settles the question or authorizes an undisplayed change.
A grant to repair links in one guide at invocation covers only matching repairs after checks.
Hold an edit whose refreshed basis no longer supports the grant. Preserve concurrent work.
After authorized edits, repeat the reader lookup with different wording and the same mode and filters.
Report changes, holds, checks and lookup results.
Read `CAP-DIST-essential-bundle#edit-authority`, `CAP-DIST-essential-bundle#evidence-refresh` and
`CAP-DIST-essential-bundle#reader-verification`. Existing project approvals and their cost still apply.

### [AC-05] Preserved rigor and quiet zero-result exit

For a maintainer using devkit docs, verify the conditional lookup, original human attribution and checks of existing answers.
Challenge concrete edits with a fresh read-only reviewer where permitted and available.
Otherwise disclose that limit and perform the second pass locally.
Without devkit, use permitted existing entries or supplied evidence without setup.
When nothing merits upkeep, give the checked scope and result briefly and stop.
Retain material limitations even in this case.
Read `CAP-DIST-essential-bundle#reader-evidence`, `CAP-DIST-essential-bundle#proposal-challenge`
and `CAP-DIST-essential-bundle#self-contained-skills`. Keep the review effort and standalone fallback.

### [AC-06] Kind-scoped execution and one-line scope check on broad prompts

Only explicit invocation starts work. Compare both invocation forms with Intent, Knowledge, drift, an area, a path,
a concrete question and a deliberately selected broad pass. Each starts directly within scope.
For a bare request or vague “improve our docs”, expect one short recommendation and choice before deep discovery.
Check both a changed entry and a repository with no status signal. The chosen scope starts without a repeated question.
A Knowledge focus with general edit permission alone produces neither Knowledge edits nor unsolicited curation candidates.
Read `CAP-DOCS-docs-bundle#knowledge-cue` for this case.
Read `global/intent/essential-skill-invocation` Priority and Left open and `global/intent/docs-knowledge` Priority.
The extra exchange applies only when focus is unclear. Leave the menu and wording open.

## 5. Carried Proposal Notes

Sections of the proposal that did not map to a spec section. Trim or promote them while drafting; they are not contracts.

### 2. Technical Spike Questions

Planning resolved the four questions below against the current skill, project decisions and its companion lookup guide.
See `docs/reference/materials/2026-12/20261230-docs-enrich-decision-first/scope-and-triage.md` for source checks and alternatives.

### 3. Proposed Design & Impact

#### Planning decisions

**Q1. What starts a review?** After explicit invocation, use any clear focus immediately.
A kind such as Intent or Knowledge, a drift check, an area, a path or a reader's question all count.
Combine explicit constraints, such as Intent for failed imports. Honor a deliberate choice of several kinds or a broad pass.
When the request leaves the focus unclear, use at most a quick permitted status check.
Ask once in one line before deeper discovery and wait for the choice.
For example, “The import command changed, so I suggest drift. Check that, Intent, Knowledge or a broad pass?”
Without a local signal, recommend one public reader path as the smallest useful starting point and say why.
For a broad pass, sample one consequential path through relevant kinds. State coverage and omissions.

Keep discovery tied to the reader's question. For Intent, follow the decision in force and its original basis.
For Knowledge, check matching senses and supporting material. For drift, compare the affected contract, behavior and tests.
Follow necessary evidence across kinds without opening an unrelated review.
Respect explicit read limits and disclose missing checks. The existing structured lookup guide still applies where available.

**Q2. What requires a person?** A straightforward change has a verified reader problem, a supported correction
and a clear owner. Examples include a misdirected link, stale instructions or a missing record of a sourced recurring choice
whose scope and accepted cost the existing rule does not already convey.
If code violates the decision in force, preserve the contract and report the defect separately.
Missing sources alone warrant a hold with the missing check and its consequence.
Ask only when a consequential choice remains after verification, such as incompatible owner directions or a proposed exception.
A first Knowledge entry warrants a question only if it requires an unsettled commitment.

**Q3. What authorizes an edit?** Invocation, scope selection and a request for details leave the files untouched.
An explicit instruction such as “fix broken links in the import guide” can cover that work in the same prompt.
Apply only changes covered by the grant and project workflow after challenge and refresh.
Without that authority, offer the displayed straightforward batch and wait.
Allow selecting and excluding items by stable number, even within a cluster.
“Apply all” selects only the offered batch. An answer to a policy question leaves unrelated fixes unselected.
Respect any separate project duty to record a lasting answer.
Choosing Knowledge permits lookup. A general editing grant never enables curation.
Follow the project's curation rules, including restrictions on unsolicited candidates.
This skill enables no automatic curation and does not invoke a sibling skill.

**Q4. What does the maintainer see?** Lead with checked scope and counts of offered fixes and decisions.
Rank by recurrence, cost of error and evidence. Show at most five actionable groups in total by default.
Keep a pending decision visible even when fixes outrank it. Disclose any additional groups held back and offer details.
Separate short numbered changes with their destinations from questions needing judgment.
State what each materially different option changes and recommend one where the evidence supports it.
Keep significant limitations, conflicts and separate code defects visible in a brief note before the pending action.
Omit empty sections. Keep each reader question, lookup trace, gap, risk, exact sources and proposed wording
available by number in the conversation. Distinguish verified drafts from alternatives awaiting a decision.
Honor an explicit request for more detail. Preserve the quiet exit and the post-edit report.

The following example covers two eligible corrections and one unresolved question.

> Import guide checked. Two fixes ready and one decision open. Other commands unchecked.
>
> 1. Point the README import link to the recovery guide.
> 2. Change the import guide’s retry default from one retry to two.
>
> Apply both or name the numbers to exclude.
> Should the extra retry cover all imports or scheduled imports only?
> All imports would get three retries, which could keep manual users waiting longer.
> I recommend three for scheduled imports only, where we have evidence of recovery. Manual imports would keep two.

### 4. Lifecycle & Retirement Criteria

Keep both replacement rules in the blueprint until Development delivers them.
The current approval and handoff process applies. No PADR is needed for the existing edit grant.
Retire the proposal through the normal workflow once the accepted change transfers to Development.

