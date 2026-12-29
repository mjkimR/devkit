---
id: SPEC-development-context-routing
title: Verify development context routing with TLA+
summary: Check whether SDD and Adaptive workflows supply the right guidance before each action. Detect missing, stale or unnecessarily mandatory reads and drift from shipped instructions.
status: in-progress
created: 2026-12-28
related_capabilities: [CAP-HARN-agent-guidance, CAP-DLV-adaptive-development, CAP-DOCS-invariant-models]
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-development-context-routing] Verify development context routing with TLA+

## 1. Problem Statement & Motivation

**Purpose.** Verify that each development path gives agents the context they need when they need it.
Checking only the initial choice between SDD and Adaptive would miss failures later in the work.
Maintainers also need to catch unnecessary mandatory reads before shipping guidance changes.

### 1. Background & Hypothesis

A repair can reopen a design. An agent that loaded the right approach guide can still frame options
too early or reuse outdated Steering. The same read can also carry different weight across approaches.

Examples under `packages/devkit-development/src/devkit_spec/bundles/development/bundle/context/`:

- `sdd.md:21-24` requires Steering before framing reopened designs and allows early Scout evidence.
  `adaptive-dev.md:13-17` distinguishes setting direction from implementing a settled design.
- `project-steering.md:3-17` distinguishes a fresh designer from reuse after a revision check.
- For code that adds a function, `sdd.md:66-67` requires the shared-code read.
  `adaptive-dev.md:11` recommends it.

Hypothesis: comparing independently specified obligations with reachable workflow steps will expose
timing and scope errors even when every referenced document exists.

## 2. User Stories

- **US-1**: As a maintainer, I want a trace for each wrong dependency or action so I can repair the delivery path.
- **US-2**: As a guidance author, I want to see which cases a passage change affects before updating the model.

## 3. Non-Goals

**Scope Excluded**. Changing development policy, adding runtime gates, interpreting arbitrary prose automatically or
proving that an agent understood and followed the instructions. No workflow, CLI, dependency,
permission, public schema or agent-facing guidance change.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Find gaps in the expected reads

- Given the bounded inputs and reviewed source inventory,
- When one row disappears, conflicts or has no source,
- Then each of the three fixtures reports the affected key.

For both approaches, compare every declared tuple and every shipped entry with the inventory.
Report uncovered or conflicting rows with sources. Delete a row, overlap two contradictory rows and
add a previously unlisted file in fixtures. Each change must be detected. Keep contextual predicates
such as deciding direction and whether an instruction applies as explicit inputs.
Read `global/intent/deterministic-checks` Priority and `ADR-devkit-deterministic-checks` §4.
Maintainers pay for mapping review, with no fixed budget. Test representation remains open.
Contextual differences go to review and recommendations never become a runtime gate.

### [AC-02] Require the right actor's evidence before the action

- Given a selected task and a sequence of actors and entries,
- When a required step is omitted, delayed or borrowed, or task evidence changes,
- Then each fault produces its own named counterexample.

Exercise direct entry without a skill, selected skills and playbooks, delegated and nested work, transfer,
loss and resume under a changed default. Test both selectors and inherited defaults. A missing,
mismatched or ambiguous task cannot authorize the action. A fresh actor must load common and selected
guidance independently. Verify SDD document instructions and relevant background before authoring,
and Adaptive entry documents and matching extension routes before product work.
Read `CAP-HARN-agent-guidance#context-first`, `CAP-HARN-agent-guidance#sdd-continuation`,
`context/adaptive-dev.md` and the Adaptive entry skill's Procedure.
Group equivalent roles only with matching triggers and exceptions. Keep the cost of a fresh context.
Show separate traces for a missing read, a late read, borrowed evidence and a wrong continuation.

In one Adaptive context, start with an action for which a route does not match. Change the kind of
work to a usability study. Re-evaluate routes and follow the matching document or skill before planning
the study. Omitting the recheck must fail. The earlier action needs no such dependency.
Read the Adaptive skill's `references/extensions.md` steps 1–3.

On resuming an affected SDD Unit reproduction edit, reuse verified discovery while scope, sources and
effects hold. Still read the original governing clause in force before editing the test. Omitting that read
must fail. Witness an unrelated typo without this dependency. Read
`CAP-HARN-agent-guidance#original-before-edit` and `CAP-HARN-agent-guidance#reuse-of-discovery`.

### [AC-03] Read Steering at the design trigger

- Given a design trigger or its settled counterpart,
- When a designer reuses changed or incomplete inputs,
- Then the checker rejects stale evidence and witnesses independent work during a hold.

Check every SDD Planning turn and the first framing of any new or reopened design, including repair.
For an Adaptive delegated outcome check before defining success, framing choices or choosing the first
experiment. Exercise a settled action without the full read and a routine action that reopens design.
Cover early Scout evidence and the brief-only designer's exclusion from repository inputs.
Read `ADR-project-steering-reading` §4, `CAP-HARN-agent-guidance#sdd-design-reading`,
`CAP-DLV-adaptive-development#adaptive-design-input` and `CAP-DLV-adaptive-development#specific-action-design`.
Pay the full read per fresh designer. Keep orchestration open outside these triggers.

Test each fresh designer against every active direct regular Markdown topic, including README and free prose.
Before reuse, compare inventory and revisions. Exercise addition, edit, removal, retirement, empty or absent
collection, uncertain freshness and loss. Check reassessment without erasing protected commitments.
Report blocked input, including unsafe links, and hold only the affected choice. Witness independent progress.
Read `CAP-HARN-agent-guidance#project-reading-scope`, `CAP-HARN-agent-guidance#reading-reuse`,
`CAP-HARN-agent-guidance#fresh-reading` and `CAP-HARN-agent-guidance#incomplete-reading`.

### [AC-04] Distinguish recommendations from prerequisites

- Given the same change under both approaches,
- When a Host recommendation becomes binding or the designer reads a prohibited input,
- Then the checker distinguishes the two named violations.

For a function addition, show SDD reading shared-code before planning or writing, and the Adaptive Host
proceeding with and without the recommendation. Check selected planner and implementer instructions on
helper changes separately. Treat a binding assignment as local to that assignment.
Read `CAP-DLV-adaptive-development#reuse-decisions`, `CAP-HARN-agent-guidance#recommended-in-adaptive-development`
and `global/intent/agent-autonomy` Priority and Left open. Preserve independent checks, truthful reporting
and freedom of method despite less uniform runs. A mutation making the Host's recommendation mandatory
must fail. An explicit prohibition must fail at the forbidden read itself.

For an uncertain method check the reference-first read before starting or delegating an optional experiment.
Witness a clear method without research, a local-only question and a required test despite sufficient evidence.
Read `CAP-HARN-agent-guidance#reference-first` and `global/intent/adaptive-evidence` Priority and Left open.
Keep the cost of assessing applicable evidence and the choice of source.

### [AC-05] Demonstrate reachability, failure and progress

- Given the project pin and complete manifest,
- When the author runs the checker,
- Then exit 0 records every declared outcome including the temporal failure.

Run the full manifest through `devkit docs model check`. Demonstrate both branches of each modeled
condition by reachable witnesses, including required, voluntary and omitted reads. Check that eligible work
eventually proceeds under stable available inputs, finite disruptions and weak fairness of each continuously
enabled read and action. Include a stalled variant that fails the temporal property.
For each fault in AC-02 through AC-04 require its named violation and a reproducible path to its source.
Parsing errors, timeouts and unrelated failures are never counterexamples.
Read `ADR-invariant-models` §4 and `CAP-DOCS-invariant-models#expected-result`.
Model authors bear Java and rerun costs. Partition sizes may change with measured evidence if interaction
coverage survives. Publish final state counts and timings separately from the trial.

### [AC-06] Detect a shipped change with expectations fixed

- Given an installation from workspace wheels,
- When the test changes one delivery span or one governing clause separately,
- Then both fixtures name the affected cases and keep their opposite inputs fixed.

In a clean consumer installed from workspace wheels, resolve common and approach contexts, instructions,
skill references, role assets and selected playbooks through their actual projections and receipt.
Check both approaches. Change one mapped trigger in a distribution fixture while leaving both the expected
table and the target file available. Require a diagnostic identifying the changed passage and affected case.
Independently remove a referenced target and exercise an unclassified passage. Re-encode the changed
delivery step alone and demonstrate the expected model failure. A harmless reflow must preserve meaning
after review. Read `ADR-devkit-deterministic-checks` §4 and `CAP-HARN-agent-guidance#context-first`.
Pay for a real installation. Keep fixture organization local and reuse existing wheel support.

In a separate fixture change only a cited governing clause. Keep the expected table and delivered
guidance fixed. The same reviewed-span comparison must identify the affected expectations for review.
Leave the meaning of the change to the reviewer.

## 5. Design constraints and trial

Keep the following bounds and comparison independent of runtime consumption.

### 2. Technical Spike Questions

**How much can a test establish?** Tests can compare the shipped inventory, resolved links, order and
strength of explicitly mapped clauses, and the behavior of a bounded model against a separate table.
A reviewer must still decide what a changed passage means and whether a task reopens a design.

**Which bounds preserve the interaction?** A Host and one successor, two actions, one loss and one
revision change suffice for a transfer across a repair. In the [trial](../../../docs/reference/materials/2026-12/20261228-development-context-routing/20261228-development-context-routing-trial.md)
TLC exhausted 464 states and found a failure in four states when the successor could borrow the Host's read.
Keep this combined case even when checking cheaper cases separately.

### 3. Proposed Design & Impact

#### Planning decisions

Use the existing invariant checker for a new result, whether a simulated development action has
adequate guidance. Keep the obligations with their current owners. The checker compares a workflow
with those obligations without changing the workflow. The [comparison](../../../docs/reference/materials/2026-12/20261228-development-context-routing/20261228-development-context-routing-trial.md)
explains why the independent check and the installed consumer both matter.

1. Derive expected reads from contracts and decisions. Enumerate a finite domain of approach, role,
   entry, phase, action, task facts and document. Declare impossible combinations with reasons.
   Require one effective classification per applicable tuple, with a source and any exception.
   Distinguish required, recommended, optional and explicitly prohibited reads. Missing classifications
   and incompatible overlaps fail. Never infer prohibition from silence. Hold ambiguous cases for review.
2. Separately trace the actual steps from the development constitution, pointer, contexts, skills and
   references, playbooks, workflows, role files, subagents and Adaptive overlays. Include the docs and
   essential handoffs they invoke. Use stable case keys to join these steps to the expected table.
   Only identifiers and input domains are shared. Never derive step guards or reachability from expectations.
   Keep covered transitions, static checks and judgments visible for every entry, with reasons for exclusions.
3. In TLA+, track selected task and approach separately from the changing default. Index evidence by
   agent and context. Preserve reads only across valid reuse. Record the pre-action evidence, actual
   dependencies and any forbidden read when they occur. Compare those observations with the expected
   table. Check for excess dependencies even when a voluntary read happens to satisfy one.
4. In bundle tests, connect each modeled delivery step to the reviewed source and its rendered counterpart.
   Reuse the bundle reader and real wheel consumer. A source inventory independent of the case list
   detects added, removed and renamed assets. Cover entire guidance files with reviewed spans, including
   previously unrelated text, so a new trigger outside a known span cannot disappear.
   Test source identity, projection, relative links and availability independently of TLC.
   A changed span invalidates that mapping and reports the file, affected cases and comparison to repeat.
   It establishes stale evidence only. Review meaning before refreshing a fingerprint or changing a model.

### 4. Lifecycle & Retirement Criteria

Deliver the model, manifest, complete run record, source coverage inventory and installed checks together.
Publish counts, bounds, assumptions, missing evidence, unmodeled judgments and counterexample paths.
Use the existing model command and project checks. A model pass covers only its declared inputs.

At Development start and after any base refresh, compare the current shipped inventory and governing
passages again. Include later Knowledge guidance wherever it changes discovery, handoff or an instruction
body. Recheck affected classifications, transitions and examples, then rerun installed and model checks
on the combined tree. If that guidance lands later, the same checks identify mappings for its author
to refresh. Never pre-adopt draft wording. A removed obligation needs a cited reason to retire its cases
or the location of equivalent coverage.

