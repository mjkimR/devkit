---
id: UC-debrief-an-agent-session
title: Debrief an agent session
summary: "An AI coding agent audits one session for workflow friction, optionally from a start-mode observation log, and presents root-cause-grouped findings with proposed dispositions for the developer to select."
area: delivery
primary_actor: AI coding agent
supporting_actors: [Developer]
status: active
capabilities:
  - CAP-DLV-pilot-debrief
entrypoints:
  - packages/devkit-catalog/src/devkit_catalog/pilot_debrief/bundle/skills/pilot-debrief/SKILL.md
---

# [UC-debrief-an-agent-session] Debrief an agent session

## 1. Goal

- **Goal**: the developer receives root-cause-grouped friction findings of one session with proposed dispositions
  and decides what to record, fix or dismiss.
- **Scope**: one agent session, from an optional start-mode invocation to the debrief.
- **Trigger**: the developer explicitly invokes the debrief entry, optionally after invoking start mode earlier in
  the session.
- **Preconditions**: the selected bundle and ordinary consumer environment are available.

## 2. Main Success Scenario

1. The agent ends start mode and locates the session's observation log, if any (`CAP-DLV-pilot-debrief`).
2. The agent audits the visible session history, the log, the working-tree diff and verification outcomes through
   the four lenses (`CAP-DLV-pilot-debrief`).
3. The agent groups findings by root cause and proposes one disposition per group (`CAP-DLV-pilot-debrief`).
4. The agent presents the coverage, the triage summary and the evidence in conversation (`CAP-DLV-pilot-debrief`).
5. The agent records the feedback items the developer selects and keeps selected dismissals in the report with their
   reason; fix candidates stay proposals for the project's own workflow (`CAP-DLV-pilot-debrief`).

## 3. Extensions

- **1a.** Earlier turns were compacted: the agent states the coverage limit and the last log entry; resumes at step
  2 with that limit.
- **1b.** Several run directories could belong to the session: the agent asks the developer to pick one; resumes at
  step 2.
- **1c.** Start mode found the log path not ignored or tracked: the log stayed in conversation; resumes at step 2
  with the conversation log.
- **5a.** The `spec-feedback` skill is not projected or the approach is not `sdd`: the agent keeps the selected
  feedback in the report or writes it to the destination the developer names; the use case ends.
- **5b.** The developer selects no disposition: the use case ends with the report and no file change other than the
  observation log.

## 4. Postconditions

- **Success guarantee**: the developer holds the report in conversation, and only the selected dispositions were
  recorded through the project's channel or the named destination.
- **Minimal guarantee**: no fix candidate is applied, no lifecycle artifact is created, nothing is committed beyond
  the selected dispositions and the observation log stays in place.

## 5. Acceptance Criteria

Rules: start mode end, debrief lenses, stated coverage, grouped dispositions, log path report, report authority, fix
candidates shown only, SDD feedback routing, other feedback routing, ignored log place and no lifecycle artifacts
(`CAP-DLV-pilot-debrief`).

### Scenario 1: Debrief a logged pilot

- **Covers**: main success scenario
- **Given**: start mode logged a guessed instruction and a user correction.
- **When**: the developer invokes the debrief.
- **Then**: the report names the log path, groups both entries under their root causes with a proposed disposition
  and gives the evidence after the triage summary; no file changes.

### Scenario 2: State a compaction gap

- **Covers**: 1a
- **Given**: the early turns were compacted and the log's last entry precedes the compaction.
- **When**: the agent debriefs.
- **Then**: the report states the coverage limit and names that last log entry.

### Scenario 3: Ask for the right log

- **Covers**: 1b
- **Given**: two run directories exist under `.devkit/transient/pilot-debrief/` and the log path is no longer in
  context.
- **When**: the agent locates the log.
- **Then**: it lists both and asks the developer to pick one.

### Scenario 4: Keep an unignored log in conversation

- **Covers**: 1c
- **Given**: the project does not ignore `.devkit/transient/`.
- **When**: start mode begins.
- **Then**: no log file is written and the agent tells the developer the log stays in conversation.

### Scenario 5: Record selected feedback under SDD

- **Covers**: main success scenario
- **Given**: the `spec-feedback` skill is projected and the approach is `sdd`.
- **When**: the developer selects one feedback disposition.
- **Then**: the agent records it through that skill's procedure and creates no proposal, spec or envelope.

### Scenario 6: Keep feedback in the report under adaptive development

- **Covers**: 5a
- **Given**: the approach is `adaptive-dev` and no destination is named.
- **When**: the developer selects a feedback disposition.
- **Then**: the feedback stays in the report and no file changes.

### Scenario 7: End with the report only

- **Covers**: 5b
- **Given**: the report proposes a fix candidate.
- **When**: the developer selects nothing.
- **Then**: the fix candidate stays unapplied and nothing is committed.
