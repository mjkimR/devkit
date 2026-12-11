---
id: SPEC-pilot-debrief
title: Pilot Debrief Catalog Skill
summary: Add an opt-in pilot-debrief catalog bundle with an explicit user-invoked skill for optional lightweight session observation and thorough post-run debriefing across development approaches.
status: in-progress
created: 2026-12-11
related_capabilities: [CAP-DLV-pilot-debrief]
related_usecases: [UC-debrief-an-agent-session]
workflow: sdd-spec-feature
---

# [SPEC-pilot-debrief] Pilot Debrief Catalog Skill

## 1. Problem Statement & Motivation

Handed off from proposal PROP-pilot-debrief on 2026-12-11.

- **Preserved Materials**: `docs/materials/2026-12/20261211-pilot-debrief`
- **Target Docs Blueprint**: `PROP-pilot-debrief-target` (Living Spec targets for this plan and `reconcile.md`)
- **Decision**: `ADR-pilot-debrief-conversation-first`

`spec-feedback` records one observation per file, tells the agent to fix ordinary defects instead of recording them,
and lets `FEEDBACK_POLICY` limit capture to requested-only
(`packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-feedback/SKILL.md`). In practice, autonomous
capture focuses on clear blockers, while subtler pilot signals (ambiguous instructions resolved by guess, silent
workarounds, skipped or mis-triggered skills, repeated user corrections and unnecessary exploration) are never
recorded or are lost after long sessions and context compaction.

Pilot runs and troubled-session debriefs are not limited to SDD projects: devkit-adaptive ships no feedback or
retrospective channel, and a catalog skill cannot assume devkit-spec is installed. `devkit-catalog` already hosts
opt-in, content-only bundles with `invocation = "user"` skills, projected user-only (`CAP-DIST-agent-projections`).

**Hypothesis**: an opt-in `pilot-debrief` bundle in `devkit-catalog` with one `invocation = "user"` skill
(`/pilot-debrief`) that supports an optional lightweight session-start observation mode and a structured post-run
debrief captures high-signal workflow friction with minimal added agent behavior and no always-loaded guidance.

## 2. User Stories

- **US-1**: As a developer running a pilot, I want to start a lightweight observation log at session start so that
  friction signals survive long sessions and compaction without changing tracked files.
- **US-2**: As a developer at the end of any troubled session, I want a structured debrief that groups friction by
  root cause with proposed dispositions so that I can decide what to record, fix or dismiss.
- **US-3**: As a developer under SDD, adaptive development or a plain repository, I want selected feedback routed to
  the channel my project has so that feedback keeps one owner and no lifecycle artifact is created.

## 3. Non-Goals

1. **Scope Excluded**: replacing routine `spec-feedback` capture or workflow `collect-feedback` envelopes; no edit
   under `packages/devkit-spec/` or `packages/devkit-docs/`.
2. **Scope Excluded**: Python CLI commands, hooks, subagents, local roles or auto-selected or always-loaded guidance.
3. **Scope Excluded**: modifying repository files, creating lifecycle artifacts (proposal, spec, decision record,
   envelope, approval) or committing debrief output without the user's explicit selection.
4. **Scope Excluded**: reading host session transcript files, even one the user names
   (`ADR-pilot-debrief-conversation-first`).
5. **Scope Excluded**: cross-session pattern mining, counterfactual replay and pre-registered predictions.
6. **Scope Excluded**: anticipating other planned edits to the same catalog files; overlaps are settled at
   integration.

## 4. Acceptance Criteria & Behavioral Contracts

Checks establish packaging and instruction text. They do not measure model obedience; the minimal-observation,
observation-entry and coverage instructions are review-only.

### [AC-01] Opt-in user-only deployment

- **Given** a project with the `pilot-debrief` bundle installed but unselected
- **When** sync runs, and then runs again after `pilot-debrief:core` is selected
- **Then** the first sync creates no `.devkit/managed/pilot-debrief`; the second deploys exactly `bundle.toml`,
  `skills/pilot-debrief/SKILL.md` and `skills/pilot-debrief/references/start-mode.md`, projects the skill with
  `disable-model-invocation: true` (Claude Code) and `policy.allow_implicit_invocation: false` (`.agents/skills`),
  registers no subagent file and adds no `AGENTS.md` line naming the bundle other than the distribution inventory.

### [AC-02] Registration

- **Given** the `devkit-catalog` package
- **When** its bundle tests and the repository smoke inventory run
- **Then** `pilot-debrief = "devkit_catalog.pilot_debrief"` is the entry point, the manifest version equals the
  package version, it declares `default_preset = "core"` and no `auto_select`, `pilot_debrief` is a
  `devkit_catalog` data root in `.devkit/architecture.toml`, and `tests/e2e/smoke.sh` asserts `pilot-debrief` in the
  catalog bundle set.

### [AC-03] Explicit-only entry and inline run

- **Given** the skill source
- **When** its text is read
- **Then** its body opens with the explicit-invocation guard, its description says to use it only on explicit
  invocation, and it states it runs inline without delegating to a subagent.

### [AC-04] Start mode log place and notice

- **Given** the skill invoked as `/pilot-debrief start [focus]`
- **When** start mode begins
- **Then** the instructions create a new collision-free run directory under `.devkit/transient/pilot-debrief/`,
  write `observations.md` there only after `git check-ignore` reports the path ignored and `git ls-files` reports no
  tracked file, keep the log in conversation otherwise, record the start and up to three focus areas in the log
  header, tell the user the log location, that log writes may ask for permission and the flag marker, add no
  questions, caution, narration or confirmation because of the observation, list the six entry triggers and batch
  entries at the end of a turn or the next natural pause.

### [AC-05] Debrief evidence and lenses

- **Given** the skill invoked without `start`
- **When** the debrief runs
- **Then** the instructions end start mode, locate the session's log (listing run directories and asking the user
  to pick one when more than one could belong to the session), audit the visible session history, the log, the
  working-tree diff and verification outcomes through the four lenses (adherence and misinterpretation, silent
  workarounds and blockers, user corrections, avoidable exploration and round trips), read no host transcript file
  and state the coverage limit when earlier turns were compacted, naming the last log entry when a log exists.

### [AC-06] Triage-first report

- **Given** debrief findings
- **When** the report is returned
- **Then** it is returned in conversation, groups findings by root cause, leads with the groups and one proposed
  disposition each (feedback item, fix candidate or dismissal), gives the evidence after them and names the log path
  when a log was used.

### [AC-07] Report authority and privacy

- **Given** a finished debrief
- **When** the user has not selected a disposition
- **Then** the instructions change no file other than the observation log, record no feedback, commit nothing,
  never stage, delete or move the log, show fix candidates without applying them (implementation starts only on a
  separate request through the project's workflow), create no proposal, spec, decision record, envelope or approval
  and cite evidence only by pointer and short paraphrase without secrets, credentials or personal data.

### [AC-08] Feedback routing

- **Given** the user selects a feedback disposition
- **When** the `spec-feedback` skill is projected and `devkit config show` reports approach `sdd`
- **Then** the instructions record it through that skill's procedure; otherwise they keep it in the report or write
  it to a destination the user explicitly names under that destination's existing format.

### [AC-09] Independent lifecycle

- **Given** `pilot-debrief` and `command-design` selected and a file under `.devkit/transient/pilot-debrief/`
- **When** `pilot-debrief` is removed and then reselected
- **Then** the projected skill is removed and restored, `command-design` stays deployed and the log file content is
  unchanged.

### [AC-10] Installed consumer without delivery packages

- **Given** built wheels of devkit-advisory, devkit-cli, devkit-core, devkit-dist and devkit-catalog without
  devkit-agt, devkit-docs or devkit-spec
- **When** a consumer runs `devkit add pilot-debrief`, removes and re-adds it
- **Then** the configured development approach is unchanged, the skill is projected user-only with its start-mode
  reference including the ignore check, a log under `.devkit/transient/pilot-debrief/` survives removal and
  `devkit sync --check` exits `0`.

### [AC-11] Living Spec and guides

- **Given** the landed change
- **When** `devkit rules check` runs
- **Then** `CAP-DLV-pilot-debrief` and `UC-debrief-an-agent-session` exist as `active` documents,
  `ARCH-05-2-components` places the bundle, the catalog README and `guides/install/bundle-recommendations.md` list it,
  and the check reports no violation.

## 5. Assumptions

1. The start-mode instructions live in `references/start-mode.md`, read only when the arguments begin with `start`,
   because only start runs need them; the debrief procedure stays in `SKILL.md`.
2. "`spec-feedback` is projected" is checked by the skill being available in the session or present under
   `.agents/skills/spec-feedback/` or `.claude/skills/spec-feedback/`; the approach is read from
   `devkit config show` (`configuration.development.approach`), and an unavailable command counts as not `sdd`.
3. The flag marker is the literal `!pd` at the start of a user message.
4. CAP-DLV-pilot-debrief and UC-debrief-an-agent-session cite `ADR-pilot-debrief-conversation-first`; the ADR's
   outcome traces drop their `(planned)` qualifier when the capability lands.
