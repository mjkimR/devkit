---
id: SPEC-code-sweep-coverage-protocol
title: Add mktemp scratchpad, checklist coverage tracking, and run protocol reference to code-sweep
summary: Extract code-sweep's protocol into a dedicated reference and add an mktemp -d scratchpad plan, section-level coverage tracking, cross-module digests with central probes, and a pre-decision gate to cut omissions on large sweeps without bloat.
status: planned
created: 2026-12-12
related_capabilities: []
related_usecases: []
workflow: sdd-spec-feature
---
<!-- devkit:skeleton -->

# [SPEC-code-sweep-coverage-protocol] Add mktemp scratchpad, checklist coverage tracking, and run protocol reference to code-sweep

## 1. Problem Statement & Motivation

Handed off from proposal PROP-code-sweep-coverage-protocol on 2026-12-12.
- **Preserved Materials**: `docs/materials/2026-12/20261212-code-sweep-coverage-protocol`
- Target Docs Blueprint: `PROP-code-sweep-coverage-protocol-target` (Living Spec targets for this plan and reconcile.md)

### 1. Background & Hypothesis

A sweep can produce a decision for every finding while leaving whole checklist groups unexamined.
Finders list paths and the report names reviewed roots. Neither record accounts for checklist groups.
A comparison of planned work with actual evidence should expose omissions before the user decides.
This is a testable reporting improvement. It promises no increase in recall.
See `MAT-code-sweep-coverage-evidence` for the baseline, comparison and limitations.

## 2. User Stories

- **US-1**: As a developer/agent, I want to implement Add mktemp scratchpad, checklist coverage tracking, and run protocol reference to code-sweep so that system capabilities are extended.

## 3. Non-Goals

1. **Scope Excluded**: <what this change will not do>

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] <scenario>
- **Given** <precondition>
- **When** <action>
- **Then** <expected result>

## 5. Carried Proposal Notes

Sections of the proposal that did not map to a spec section. Trim or promote them while drafting; they are not contracts.

### 2. Technical Spike Questions

1. Where do the router and shared execution reference divide responsibility?
2. How can temporary state survive a long run without changing the checkout or finder permissions?
3. How can a reader check coverage without a row for every bullet?
4. Which work must be accounted for before the single decision round?
5. What evidence can reveal issues that look valid within one batch?
6. When should cross-batch review occur relative to later areas?

### 3. Proposed Design & Impact

#### Planning decisions

**Q1. One required protocol.** Keep explicit invocation, constraints, intake questions, ordered eight-area
table, Find → Verify → Classify, finding format, priorities, repeat-run rules, the single decision round
and exit in `SKILL.md`. Link `references/run-protocol.md` once with a read condition before Start.
It owns scratch, planning, finder briefs and returns, reconciliation and report layout.
Read only the selected area references at their existing triggers, including tests before baseline collection.
Each file stays within 12,288 bytes. This removes the pressure to repeat shared steps in area references.

**Q2. Private state for one invocation.** After intake scope is known, the main agent checks that the
temporary parent resolves outside the repository and its Git metadata before running `mktemp -d` once
there. Check the result is an absolute private directory under that parent before use.
Reject paths inside the checkout even through symlinks. If unsafe, unavailable or denied, use the same plan
inline, disclose the fallback and mark anything unreconstructable as a gap. Never fall back to repository files.
Only the main agent writes `<scratch>/plan.md` and short batch notes, including sanitized probe summaries.
Use generated local keys for filenames. Keep secrets, raw logs and source copies out. Pass relevant summaries
inline to read-only finders on every host. They need no access to scratch. Record no scratch path in the report.
On exit or a handled stop, remove only this invocation's verified notes and empty directory if permitted.
Disclose residue without its path if cleanup fails. Never remove unknown contents or reuse a prior run's state.

**Q3. Derive groups from the loaded checklist.** For each area and batch, derive keys from the current
`##` headings, using their `###` children instead where present. Include parent text in the children's
checks. No heading registry or renumbering. A shared step such as a baseline may be evidenced once and
referenced by all applicable batches. Keep one compact row per group with read paths or a probe reference,
and one of `checked N` (verified finding keys), `clean` (checked, none), `N/A (reason)` (inapplicable)
or `gap (reason)` (incomplete, including a missing applicable check within the group).
A gap retains any confirmed keys. For a section requiring post-change proof, check that each applicable
finding names the required evidence. Mark its execution outside the sweep with a reason. Use N/A if
no change of that kind is proposed. A finder returns provisional group rows and candidate keys, evidence,
dropped reasons and read paths. The main agent finalizes rows after verification, counts distinct keys once and keeps dropped
and P3 totals separate. Keep P3 keys out of presented rows. Compress identical rows across batches only when their coverage remains recoverable.
No per-bullet form. Sampled paths leave the unsampled remainder a gap unless the agreed scope was that sample.

**Q4. Account for the intake before decisions.** Inventory in-scope files from the selected roots, operations,
contracts or revision range, including relevant dirty and untracked paths. Name exclusions and why they fall
outside scope. Assign each path once per area, including shared configuration, CI, fixtures and root documents
in a shared/root batch or an explicit main-agent slice. Reads may overlap. Save the inventory, batch assignments,
expected groups, central checks and required reviews before dispatch. Update `pending` to `done` or `gap`
as results arrive. Use the existing local fallback when a role is unavailable and disclose it.
No numeric threshold determines parallelism.

Immediately before the decision message, even with zero findings or no user present, reconcile the plan once.
Compare intake inventory with assignments and reads, require a supported result for every group and required
review, and resolve duplicates and outstanding batches. Complete missing work where possible, otherwise
record the affected scope and reason as a gap, including unfinished batches on a partial run.
Compare HEAD, dirty paths and the content of already dirty files with intake (local fingerprints where safe).
Recheck changed evidence or withhold affected candidates and mark gaps. If changes cannot be localized,
invalidate the affected scope conservatively. Record the version supporting each presented finding and
covered scope, including the revised location and content fingerprint for any rechecked evidence.
At exit compare evidence against those presentation versions, retaining intake for the separate checkout
comparison. Mark newly stale findings for revalidation, preserving decisions without claiming current coverage.
Never restore concurrent edits. Report unexpected status changes as an unmet completion check.

Show coverage gaps before asking for decisions. Keep the three decision outcomes and pending counts independent
of coverage. No answer to presented findings means `stopped at decision round` with pending findings.
With no presentable findings, write the report directly with zero pending and `decided` (no decisions needed).
A report may close a partial run. Claim an area complete only with all applicable checks covered, no stale evidence
and no pending decision. Remove the inference from zero P1 to no further sweep needed.

**Q5. Bounded leads, verified at source.** The main agent runs applicable safe shared discovery once per
distinct scope and revision before its first consumer. Reuse results across later areas with identical inputs.
Examples include co-change history, configured import and dead-code checks, environment key names against
configuration and docs, and installed link or CLI rules. Use the existing manual alternatives when available.
A blocked required check without equivalent evidence is a gap. Skip tools that write in the repository or
require unsafe resources. Keep tests and measurements serial with the main agent.
Discovery reuse never waives rerunning finder-reported verification, reachability or measurement commands.

For multi-batch areas, include up to eight short location-bearing lines per batch, even for no local findings.
Use a qualified identity, relevant behavior and `file:line` per line, or state why the batch has no signal.

| Area | Signal |
| --- | --- |
| Cleanup | Helper behavior, shared constants or environment keys |
| Docs drift | Documented defaults and command or configuration claims |
| Docs compress | Repeated prescriptions and their owners |
| CLI and MCP surfaces | Qualified names, inputs, defaults and shared backend |
| Tests | Fixture scope, setup cost and assertions serving the same behavior |

Group repeated signals and show truncation with omitted scope. Review omitted paths directly or report the
remaining comparison gap. The line cap limits the index, never the findings or evidence.
Performance and docs split still get cross-batch review with findings, coverage and relevant shared evidence.
Use the index only to locate candidates. The reviewer reads both sides before reporting any cross-module issue.
The main agent independently verifies both locations, rejects deliberate parallel structure without a demonstrated
cost, and applies existing evidence and disposition requirements.

**Q6. Review within each area.** After all batch returns or declared gaps and before Verify, run the read-only
reviewer once per multi-batch area over findings, coverage, digests and shared probe summaries.
If unavailable, the main agent performs that same review locally or records a gap.
Pass earlier removal candidates and relevant shared signals forward through the existing area order.
Handle a concrete cross-area lead during the later selected area's verification. No generic final review pass.

#### Development verification and boundaries

- In `test_code_sweep.py`, assert the exact eight area references plus one required protocol, explicit read
  conditions, the per-file size limit and no repository document IDs. Update wording checks for moved clauses
  and scratch while retaining verification, read-only finders, no application and the single decision round.
  Run the essential integration tests including explicit skill and global eligibility checks, plus repository checks.
- Exercise the scenarios in `MAT-code-sweep-coverage-evidence` against the written instructions. Record the
  actual plan, sanitized returns, reconciliation and report outcomes. Text assertions alone cannot show agent behavior.
- `SPEC-code-sweep-checklists` independently owns checklist content. Preserve its additions in either landing
  order and rerun the shared test file after combining changes. Only the promoted decision needs trace repair under `docs/decisions/`.
  No new area, feature edge, runtime, permanent
  index, workflow gate, subagent change, application step or cross-run recovery.

### 4. Lifecycle & Retirement Criteria

Planning proposes the rule drafts and `ADR-code-sweep-coverage` for direction review. Development effort stays
medium for a local skill contract and evidence tests. Acceptance and handoff are separate Host actions.
If the direction is declined, retain useful evidence through the proposal rejection procedure.

