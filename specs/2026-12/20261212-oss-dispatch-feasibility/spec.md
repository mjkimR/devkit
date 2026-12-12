---
id: SPEC-oss-dispatch-feasibility
title: Evaluate open-source runners for agent dispatch
summary: Test whether upstream tools can handle delegated development and parallel UI critique with less devkit maintenance. Recommend a path for each use case based on observed behavior and remaining risks.
status: planned
created: 2026-12-12
related_capabilities: []
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-oss-dispatch-feasibility] Evaluate open-source runners for agent dispatch

## 1. Problem Statement & Motivation

An Antigravity lead delegates development to one Codex session (`SPEC-dispatch-package`, lines 24–29,
and `CAP-DLV-codex-dispatch`, lines 18–34). Subagent model levels select host settings during projection
(`CAP-DIST-agent-projections`, lines 221–246). Choosing several external reviewers for one task is a separate
runtime decision.

An upstream runner could absorb provider CLI changes and collect independent critiques while devkit retains
role instructions, workspace ownership, approvals and verification. The maintenance benefit depends on how
much local setup, recovery and compatibility work remains. Development and critique can have different answers.

## 2. User Stories

- **US-1** As a lead, I need evidence of session continuity, approval handling and workspace protection
  before delegating a development task through an upstream runner.
- **US-2** As a designer, I need to know whether three separate reviewers saw the same screen at once.
- **US-3** As a maintainer, I need to know which model choices I can save and which checks I must repeat.

## 3. Non-Goals

**Scope Excluded**: Building adapters, introducing a configuration schema, changing global settings, shipping
a skill, requiring an external daemon, replacing native SDD roles or changing the dispatch package, release
contents or supported contracts.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Development control and candidate

- **Given** the matched task and versions from the trial protocol below
- **When** a maintainer compares MCO and native dispatch
- **Then** the report covers all 20 rules in §3 of `CAP-DLV-codex-dispatch` and the first five trials below.
  Each result names its evidence or blocker, retest condition for missing proof, enforcement owner and Host work.

### [AC-02] Parallel critique

- **Given** one synthetic image and a shared rubric
- **When** three reviewers are requested together and again with one unavailable
- **Then** the report scores the full and degraded cases against every parallel UI check below.
  Missing live evidence includes the blocked step and retest condition.

### [AC-03] Model assignment and maintenance

- **Given** the two routes and a separate reviewer role
- **When** a maintainer adds that role and changes its model
- **Then** the report scores configuration separately, accounts for setup and recurring work and gives
  one evidence-based recommendation per use case under the decision rule below.

## 5. Trial protocol and privacy

Development delivers one comparison report under `docs/materials/`. Use the MCO CLI first. Try upstream
configuration, an official skill or MCP where it addresses a named gap. Test another runner from
`MAT-oss-dispatch-candidates` only when an observed gap motivates it. Record why it addresses the gap.
A candidate that clears one check still needs the full evidence for the use case it would serve.

Use disposable local repositories with synthetic instructions, tasks and screenshots. Confine setup and
adversarial probes to authorized fixtures, including a disposable sibling outside the writer's assigned roots.
Keep credentials, repository content, personal paths, provider identifiers for individual sessions and raw
transcripts out of the report. Use stable labels for sessions and sanitized invocation templates. Run live
trials only within the available permissions for setup, provider calls and costs. If permissions, isolation or
an account are missing, record the blocked step and retest condition. Do not weaken controls to obtain a result.

### Evidence required in the report

For each route, pin runner and provider CLI versions, configuration, platform, fixture recipe, invocation,
expected result, observed result and evidence source. Match the native development control to the same task,
model, effort and environment. Follow `ADR-global-tool-dispatch-invocation` for the native skill and record its
installed version. Distinguish a blocked control from a tested difference.

| Trial | What demonstrates success |
| --- | --- |
| Model and session | Capture provider runtime records for each lead, worker and reviewer. Match requested roles and model IDs to actual models, including alias resolution. Interrupt Astra after a verified edit. Restart the runner and resume with the same provider thread ID, model, effort, granted roots and prior context. A replayed prompt or echoed model argument cannot establish continuity or identity. |
| Lead and approvals | Under synthetic repository instructions, compare the request and options with the verbatim relay. Confirm no action before the user's decision and only the permitted action afterward. Check refusal, no lead edits, no push or publication, and the reported checkout and commit against Git. |
| Workspace and recovery | While one writer holds the workspace, require refusal of a second writer before launch. Test an out-of-scope write against the disposable sibling. Force a timeout and termination, observe child exit before lock release and verify a later writer can start. Check HEAD, index, tracked and untracked edits against fingerprints before and after interruption, including partial work. |
| Session lock | Hold a read-only resume in one disposable checkout. From another checkout, require refusal of the same session before launch and allow a different session to start. After release, verify the original session can resume. |
| Status and retention | Inject distinct synthetic markers in prompt, command, output and final message. Inspect both displayed and stored status for leaks. Check raw event storage by default and permissions when enabled. Identify any separate provider history and who can read it. |
| Parallel UI critique | Use three fresh read-only reviewer sessions separate from the lead. Match each input to the same image digest and rubric. Require each to locate a randomized pixel-only detail whose answer is absent from text, metadata and filenames. Record provider execution intervals on a common clock with latest start before earliest finish. Withhold peer output through completion and verify no workspace changes. Preserve all three attributed reviews and disagreements. Repeat with one unavailable and require explicit missing status beside the other two results. |
| Role configuration | Add a role, then switch only its reviewer model. Compare configuration and fresh runtime records before and after, including the unchanged development model. Distinguish saved role assignments from per-call flags. List setup, recurring actions, services, owners and checks after a provider upgrade. Mark any untested upgrade assumptions. |

Map the native safeguards in `CAP-DLV-codex-dispatch` to report evidence, including preflight rejection,
error reporting and host compatibility. Separate the plugin's interface from the protection each rule provides.
For each protection, identify the enforcing component, any remaining Host action and the observed result.
Instructions alone cannot demonstrate enforcement. Use the comparison in `MAT-oss-dispatch-trial-design`
to distinguish local checks from claims that require a live provider.

## 6. Decision rule

Finish the report when each trial has reproducible evidence or a specific blocker and retest condition. Mark
a demonstrated violation or model substitution as failed. Mark a blocked trial or missing proof as inconclusive.
Only observed success for every required check qualifies the route for that use case. Keep the affected path
unchanged on failure or uncertainty. Score role configuration separately and account for any manual work in
each recommendation.

Compare passing routes by recurring local work per dispatch and provider upgrade, separating one-time setup.
Prefer upstream defaults where costs tie. Identify any brief optional guidance the Host would still need.
Show what moves upstream and what stays with devkit for each use case. If only critique passes, retain native
development dispatch. Adoption, reduction or retirement of `devkit-dispatch` requires a separate decision.

