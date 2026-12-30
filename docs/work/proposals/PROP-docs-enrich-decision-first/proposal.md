---
id: PROP-docs-enrich-decision-first
title: Make kit-docs-enrich present decision-first triage
summary: Let kit-docs-enrich narrow scope by kind or area before scanning, separate straightforward factual fixes from open human decisions, and keep full audit evidence on demand.
status: reviewing
created_at: 2026-12-30
target_area: behavior/capabilities/distribution/
priority: high
size: S
planning_effort: medium
dev_effort: low
boundaries:
  owns:
    - bundles/devkit-essential/
    - docs/behavior/capabilities/distribution/CAP-DIST-essential-bundle.md
  excludes:
    - packages/devkit-docs/
    - docs/direction/decisions/
    - specs/2026-12/20261230-essential-kit-docs-enrich/
task_kind: feature
workflow: sdd-proposal
---

# [PROP-docs-enrich-decision-first] Make kit-docs-enrich present decision-first triage

**Purpose.** Maintainers invoking `/kit-docs-enrich` should be able to target only the documentation axis they care about (such as Intent, Knowledge, or recent drift) and act on the result in seconds: confirm a concise batch of straightforward documentation fixes and answer only the one or two questions that genuinely require human judgment. Today the skill neither narrows scans cleanly by document kind nor separates mechanical fixes from open decisions, so a broad invocation triggers wide exploration and dumps a multi-part audit form that forces the user to read dozens of repetitive fields before deciding anything. A revision that adds a mandatory upfront questionnaire on already-focused requests, merely shortens prose while still mixing mechanical corrections with open trade-offs, or edits files silently without permission would miss the point. Assumed: full evidence traces, exact line citations, and drafted passages remain available in conversation on demand rather than being discarded.

## 1. Background & Hypothesis

`kit-docs-enrich` (`bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/kit-docs-enrich/SKILL.md:72-80`) and `CAP-DIST-essential-bundle#useful-changes` (lines 449–450) currently require Section 4 to present up to five numbered groups where every option spells out seven fields—gap type, reader question, why the lookup falls short, consequence, exact evidence and location, smallest edit location, and proposed wording—followed by separate lists of unchecked leads and conflicts and an unguided prompt to pick numbers.

In real use on an active devkit repository (`ai-workspace`, invoked with a broad Intent-focused prompt), two coupled friction points surfaced:

1. **Unscoped wide exploration (`SKILL.md` §1.1)**: Section 1.1 allows narrowing by area, path, or question, but does not treat document kinds (`intent`, `knowledge`, `drift`) as separate read scopes or confirm scope when a prompt is bare or broad. Yet each axis reads a largely disjoint set of files—Intent checks `direction/intents/`, decisions, background, and `devkit docs choices`; Knowledge checks materials, search/terms, and guides; drift traces affected contracts against code and tests. Scanning across all axes on a broad prompt multiplies both latency and review noise.
2. **Audit-form output dump (`SKILL.md` §4)**: Although structured lookups and an independent `reviewer` pass found high-value gaps (an outdated architecture rule contradicting `pyproject.toml`, a glossary collision, a misrouted capability owner, one fully sourced missing Intent, minor link omissions, and **one** genuine policy conflict requiring owner judgment), rendering all five groups through Section 4's seven-field template produced a 1,000+ word report that buried the single human decision inside mechanical corrections and prompted the user to push back on the skill itself. When the exact same findings were restated as two lines—one batch of straightforward fixes plus one concrete question—the user answered immediately and all changes landed cleanly.

This friction conflicts with existing project direction:

- `global/intent/human-interaction`: *"Ask less of people while preserving their ability to understand and redirect the work. Keep the current direction easy to inspect on demand."*
- `global/intent/documentation-drift`: avoid asking people to re-decide settled rules or factual corrections while still asking when intent conflicts or remains unclear.
- `CAP-DIST-essential-bundle#reply-content` and `#ordinary-layout`: lead with the result or uncertainty, cut repetition without reducing verification, and end with only the pending user decision.
- Sibling `kit-decision-brief` (`bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/kit-decision-brief/SKILL.md:10-12`): *"Spend their attention only where their judgment changes the outcome."*

**Hypothesis.** Combining conditional scope narrowing in Step 1 (start immediately within one axis when specified; ask once in one line on bare or broad prompts) with a decision-first two-bucket triage in Step 4—while keeping Steps 2–3 and 5 equally rigorous—will cut both exploration noise and user reading load sharply without increasing unwanted edits or reducing documentation quality.

## 2. Technical Spike Questions

- **Q1 (Conditional scope narrowing on bare/broad prompts)**: Which inputs count as explicit focus (start immediately without asking—e.g., `intent`, `knowledge`, `drift`, a path, or a concrete reader question) versus bare/broad prompts that trigger a one-line axis check before scanning, and how should a `knowledge`-axis run in `kit-docs-enrich` stay clearly bounded relative to on-request curation in `kit-knowledge`?
- **Q2 (Classification boundary)**: What crisp, testable rules separate **Straightforward updates** (factual drift against code or a decision in force, broken/misrouted owner links, unambiguous missing index entries, or recording a fully attributed human decision already settled for later cases) from **Decisions needed** (conflicting or unattributed Intent, new policy exceptions/bounds, introducing a new documentation layer such as a repository's first Knowledge entry, or choosing among viable trade-offs)?
- **Q3 (Default read-only gate vs. explicit edit authorization in the prompt)**: Should plain `/kit-docs-enrich` stay strictly read-only and offer a one-line batch confirmation (`"Apply the N straightforward updates"`), while also clarifying how an explicit edit instruction in the same prompt authorizes applying the straightforward batch and stopping only for open decisions—without violating `CAP-DIST-essential-bundle#edit-authority`?
- **Q4 (Minimum visible surface vs. on-demand audit evidence)**: Which details must appear in the default Step 4 reply (e.g., 1-line outcome + target file per straightforward item; concrete question + recommendation + discriminating options per open decision) versus staying on demand when the user asks for details, and how should `CAP-DIST-essential-bundle#documentation-review-entry` and `#useful-changes` be updated to codify this without prescribing a rigid template?

## 3. Proposed Design & Impact

Keep the skill's explicit invocation, read-only default, structured lookup (`references/devkit.md`), Intent attribution discipline, independent `reviewer` challenge, and post-edit repeat reader lookup intact. Refine **Step 1 (`Trace`)** for conditional scope narrowing and redesign **Step 4 (`Present`)** around decision-first triage:

### Step 1 — Conditional scope narrowing

1. **Explicit axis or focus supplied** (e.g., `/kit-docs-enrich intent`, `/kit-docs-enrich knowledge`, `/kit-docs-enrich failed imports`, or a file/module path): start immediately with no upfront question and confine discovery strictly to that axis's sources (Intent stays on decisions/intents/background/choices; Knowledge stays on materials/guides/knowledge lookup; drift/path traces affected contracts and code).
2. **Bare or broad invocation** (no axis/path/question, or a broad multi-axis phrasing): after at most a quick status check, ask **one short line** before deep scanning—offering crisp axes such as `(1) Intent`, `(2) Knowledge`, `(3) Recent change drift`, `(4) Broad high-signal pass`—with one concrete recommendation grounded in current repository state (such as recent commits or sparse Intent/Knowledge coverage).

### Step 4 — Decision-first presentation

1. **Lead with a one-line summary**: state the checked scope, how many straightforward updates are ready as a batch, and how many items actually need the user's decision.
2. **Bucket 1 — Straightforward updates (recommended batch)**: list verified, non-controversial fixes concisely (one short line per item or tight cluster: what changes and where), recommended as a single confirmable batch. Do not expand each item into a seven-field audit card. The user can confirm the batch in one phrase (`"apply all"`, `"apply except #3"`) or ask to inspect details/wording before applying.
3. **Bucket 2 — Decisions needed from you**: surface only genuine human judgment calls (typically 0–2 items: unresolved Intent conflicts, missing attribution where a human choice is needed, or real trade-offs). State the question, a brief recommendation, and only the options that differ materially so the user can answer in one line.
4. **Compact footer for exceptions only**: include a short one-line note only when a separate code defect, significant unchecked lead, or scope limit affects the user's decision; omit boilerplate when nothing material is blocked.
5. **Audit evidence on demand**: keep the verified reader question, lookup trace, source lines, and exact drafted wording ready from Steps 1–3 so any follow-up (`"show details for #2"`, `"show exact wording"`) answers immediately without re-running the audit.
6. **Zero-gap quiet exit**: if neither bucket has items that justify upkeep, report that in one or two sentences within the checked scope and stop.

| Aspect | Current (`SKILL.md` §1 & §4) | Proposed |
| --- | --- | --- |
| Scope selection (§1) | Narrows by area/path/question only; bare or broad prompts scan immediately without kind boundaries | Explicit axis/path/question starts immediately within that axis's sources; bare or broad prompts confirm axis in one line with a recommendation before scanning |
| Default grouping (§4) | Up to 5 numbered groups of mixed mechanical fixes and judgment calls | Two buckets: **Straightforward batch** vs. **Decisions needed** (still capped at 5 actionable items/groups by default) |
| Per-item fields (§4) | 7 mandatory fields printed inline for every option | 1 concise line per straightforward item; crisp question + recommendation for each open decision; full trace on demand |
| Action prompt (§4) | Unguided `"invite selection by number"` | Concrete recommended batch + direct question(s) for open decisions, while preserving individual selection/exclusion |
| Holds & code defects | Separate multi-bullet section printed every time | Short footer line only when relevant to the user's decision or separate follow-up |

## Non-Goals

1. **Scope Excluded** — Changing `devkit docs` CLI commands, frontmatter schemas, `intent-writing` attribution rules, or `knowledge-writing` authority rules.
2. **Scope Excluded** — Enabling automatic file writes on a plain `/kit-docs-enrich` invocation without user authorization.
3. **Scope Excluded** — Weakening or skipping Steps 1–3 or Step 5 (structured lookup, Intent source verification, independent `reviewer` challenge, evidence refresh, or post-edit repeat reader lookup).
4. **Scope Excluded** — Redesigning sibling skills (`kit-decision-brief`, `kit-review-triage`, `kit-code-sweep`, `kit-knowledge`).

## Acceptance Criteria

### [AC-01] Separate straightforward fixes from human decisions
Given a documentation review that finds both verified factual/drift fixes and at least one unresolved human trade-off or Intent conflict, `kit-docs-enrich` presents straightforward updates as a concise recommended batch and separates genuine human decisions into their own short section.

### [AC-02] Concise default output with evidence on demand
In the default Step 4 reply, straightforward items are summarized briefly (change + target location) without printing a seven-field audit template per item, while the verified reader question, lookup evidence, and exact wording remain available on demand and are still verified internally during Steps 1–3.

### [AC-03] Decision-ready prompts for open questions
For each item requiring human judgment, the skill states the concrete question, a recommendation (when warranted), and only discriminating options so the user can respond in a single short message without reading an audit appendix.

### [AC-04] Preserved edit authority and granular override
Plain invocation writes zero files. The user can approve the recommended batch as a whole, exclude or select individual items, or answer only the open decision(s), and Step 5 still rechecks sources and repeats the reader lookup after authorized edits.

### [AC-05] Preserved rigor and quiet zero-result exit
Steps 1–3 (structured lookup, Intent attribution checks, independent `reviewer` challenge) and quiet termination when nothing justifies upkeep remain unchanged, and `kit-docs-enrich` continues to work cleanly in repositories without `.devkit/`.

### [AC-06] Kind-scoped execution and one-line scope check on broad prompts
Given an explicit axis or target (such as `intent`, `knowledge`, `drift`, or a path/question), `kit-docs-enrich` starts immediately without an extra scope prompt and inspects only the sources needed for that axis. Given a bare or broad invocation without a clear axis, it asks once in one line—with a grounded recommendation—before deep scanning.

## 4. Lifecycle & Retirement Criteria

- Preliminary decisions: `uv run devkit spec proposal padr docs-enrich-decision-first "<title>" --summary "<Y-statement>"` if Planning identifies a reusable design trade-off (such as Q3's explicit-authorization boundary).
- Acceptance: `uv run devkit spec proposal accept-plan docs-enrich-decision-first --by user --mode accept_only` after Planning, or `uv run devkit spec proposal accept docs-enrich-decision-first --by user --direct --note "<reason>"` on the base if direct acceptance is chosen; hand off with `uv run devkit spec proposal handoff docs-enrich-decision-first`.
- Rejection: delete this bundle on the base commit and record an ADR only if the rejection establishes a lasting constraint.
