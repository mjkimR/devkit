---
id: SPEC-code-sweep-checklists
title: Expand code-sweep checklists for list-detail separation and sweep findings
summary: Extend seven code-sweep checklists to distinguish list and detail costs and catch test and documentation failures supported by prior sweeps.
status: planned
created: 2026-12-12
related_capabilities: []
related_usecases: []
workflow: sdd-spec-feature
---
<!-- devkit:skeleton -->

# [SPEC-code-sweep-checklists] Expand code-sweep checklists for list-detail separation and sweep findings

## 1. Problem Statement & Motivation

Handed off from proposal PROP-code-sweep-checklists on 2026-12-12.
- **Preserved Materials**: `docs/materials/2026-12/20261212-code-sweep-checklists`

### 1. Background & Hypothesis

A list of jobs carries the full log for each job. The operator chooses one by status, then reads its log.
The performance checklist asks about fetching fewer fields, the CLI checklist about output bytes and the MCP
checklist about both oversized replies and fragmented tools. None asks whether the task needs one log or all
of them. That distinction changes the recommendation. An export that needs every log would gain a round trip
per job from the same split.

`MAT-code-sweep-checklist-evidence` shows how historical sweeps caught tests that still passed after their protection disappeared and edits that broke
a consumer of documentation. The hypothesis is that short, evidence-based prompts in the selected area can
distinguish these cases without making an agent load another reference. Historical examples establish useful
review cases. They establish neither a miss rate nor a speedup.

## 2. User Stories

- **US-1**: As a developer/agent, I want to implement Expand code-sweep checklists for list-detail separation and sweep findings so that system capabilities are extended.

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

| Question | Planning decision |
| --- | --- |
| Q1. When should review suggest separate detail retrieval? | When the selection task demonstrably leaves heavy per-item content unused and a caller can retrieve the chosen detail without fetching every item again. Distinguish private projection from changed public output. |
| Q2. Which prior findings transfer? | Include a prompt only where a reviewer can identify the failure, its cost and a plausible counterexample in the selected roots. Use the verified dispositions in the evidence material. |
| Q3. What must change to fit? | Extend seven existing area references in place and add focused regression checks. The byte trial fits in each file. The router, eight-area inventory and Living Spec guarantees stay intact. |

### 3. Proposed Design & Impact

#### Planning decisions

Each selected reference stands alone. Use the existing evidence, priority and decision rules. A pattern alone
does not justify a finding. Preserve the surviving clauses of `ADR-maintenance-sweep` and the caller's control
over application under `ADR-essential-delegation-package`.

| Reference | Question to add to the existing checklist | Evidence and limit |
| --- | --- | --- |
| `performance.md` | Does a query, endpoint or serializer fetch or construct bodies, blobs or deep trees for every row when the list consumer needs a summary? | Trace fields through the actual caller. Prefer internal projection where output stays identical. Count extra requests across the task, including N+1. Apply the existing measurement protocol before claiming savings. |
| `mcp-surface.md` | Is detail optional after selection, or must a caller chain a get for every item just to filter? | Compare the response and caller with any concise `response_format`, filter or bulk path. Optional keyed detail is legitimate. A forced chain is still fragmentation. Keep the response finding separate from tool necessity. |
| `cli-surface.md` | Does default list output include bodies a caller skips? | Name bytes per run, actual fields used, a stable selector and a detail command or flag where feasible. Preserve full exports and check scripts using the default. Keep High commands in the count only. A verified output issue on any retained command gets its own row in the existing table, rated as output (no removal rating). Leave the command rating and removal funnel intact. |
| `tests.md` | Does the test exercise the binding or condition it claims to check? What setup or coverage cost does its placement impose? | Trace the imported binding to the lookup site. Show a failing case the assertion accepts, including empty `all()`, an unconditional fallback or an inverted or broad guard. Check automatic setup and repeated builds or subprocesses by timing and invocation count. Trace inherited process or VCS settings to leaked state. Use the repository's tier selection and actual contract owner to demonstrate skipped coverage, duplication or excess cost. Preserve deliberate boundary tests and native required checks. |
| `docs-drift.md` | Can a reader follow an incorrect instruction even when a link or command resolves? | Check help, public docstrings, remediation hints and visible link labels against their target or behavior. Trace a documented status through producer and consumer, showing the missing or mislabeled case. Require conflicting current claims and code evidence. Leave pure implementation mismatches outside docs drift. |
| `docs-compress.md` | Is transition prose or a pointer-only section redundant? | Preserve live compatibility promises, unique facts, warnings and navigational value. Check dependencies before classifying a cut. |
| `docs-split.md` | Would a proposed move break an external reference to the original structure? | Check dependencies before proposing a cut. Retain the existing veto for stronger keep signals, including a split that creates stubs. |

For the three list checks, consider an existing concise mode before adding a surface. If every item needs its
body, retain bulk access. Preserve access controls, ordering, pagination and error behavior. A changed default,
schema or observable output is a contract change even with a fallback flag. Cite affected consumers or unknown
published usage. Propose defer where the area already requires it for migration, redesign or unmeasured speedups.
Separate observed payload cost from any performance claim.

For compression and splitting, search tests and contract markers for the affected wording, headings, counts
and paths with `rg` or an available equivalent. Inspect matches in context. Name any affected check and its
constraint in the proposal for that finding. Preserve it or raise the conflict in the existing decision round.
If evidence is unavailable, record the gap and withhold a preservation claim. A pin alone authorizes no test edit.
Keep historical `auto` and `ask` labels out of the skill.

#### Scope and owners

- The source references own these review prompts. No new area, cross-reference dependency, execution step,
  scratch space, coverage protocol or report field. Limit integration-test edits to `test_code_sweep.py`.
  Recheck that shared file against the Development head. No other proposal is a prerequisite.
- `CAP-DLV-maintenance-sweep#area-checklists` retains the cleanup and performance requirements.
  `CAP-DLV-maintenance-sweep#verified-findings`, `CAP-DLV-maintenance-sweep#native-test-checks`,
  `CAP-DLV-maintenance-sweep#docs-drift-without-spec` and `CAP-DLV-maintenance-sweep#cli-surface` already
  govern the evidence, native checks, portability and removal safeguards. No change to their obligations,
  to `UC-run-a-maintenance-sweep` steps 3–5 or to an accepted decision. No rule draft or PADR.
- **Design and domain.** The router's area table, finding format and decision records keep the same fields,
  meanings and lifecycle. No persisted structure or domain identity changes.
- **Operations and architecture.** The skill's exit and report still leave follow-up to the caller. There is no
  recovery path, packaging, command, deployment or feature edge change. The sweep references in
  `ARCH-04-delivery-strategy`, `ARCH-05-1-containers` and `ARCH-05-2-components` govern routing, ownership
  and stale planned direction. None prescribes these prompts. `ARCH-08-1-agent-output` still governs actual
  command output. Verify by comparing the changed paths and the existing router and contract checks.

#### Development verification

1. Read the authoring context and apply `agent-asset-writing`. Keep each reference usable in isolation in a
   repository without devkit. Extend the existing integration tests for the distinct list decisions, false-positive
   guards and pre-cut checks. Use short, local assertions on decision cues. Avoid pinning full paragraphs,
   section counts or example identifiers.
2. Exercise the contrasting cases in the evidence material by review, citing each resulting prompt and expected
   disposition. A keyword match alone cannot establish a correct judgment. Run
   `uv run pytest bundles/devkit-essential/tests/integration/bundles/essential/test_code_sweep.py`, including the
   eight-area, no-repository-ID and 12,288-byte checks, and the adjacent global eligibility and explicit skill
   tests. Run the required repository checks, including `uv run devkit rules check`.
3. Confirm no change to the router, decision protocol or live CLI, MCP and query implementations. Preserve
   `CAP-DLV-maintenance-sweep#exit-without-application` and `CAP-DLV-maintenance-sweep#compact-and-self-contained`.

### 4. Lifecycle & Retirement Criteria

After acceptance and a separate handoff, carry the decisions and evidence into `sdd-spec-feature`.
Retire the proposal through that handoff. If the direction is declined, the Host handles rejection and retention
of useful evidence.

