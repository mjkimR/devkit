---
id: ADR-pilot-debrief-conversation-first
title: Keep pilot debriefs conversation-first and inline with an optional transient log
summary: For session friction debriefs under any approach, we debrief inline with an optional ignored transient log and record feedback only via an installed spec-feedback on user selection, to survive compaction without diff noise, accepting unlogged compacted turns as a stated gap.
proposal: SPEC-pilot-debrief
status: accepted
created_at: 2026-12-11
---

# [ADR-pilot-debrief-conversation-first] Keep pilot debriefs conversation-first and inline with an optional transient log

## 1. Context & Problem Statement

Subtle workflow friction (guesses at ambiguous instructions, silent workarounds, skipped or mis-triggered skills,
repeated corrections, avoidable exploration) is rarely recorded during work and is lost when long sessions are
compacted. A debrief must work under SDD, adaptive development and plain repositories; only SDD ships a feedback
channel (`spec-feedback`), and adaptive development keeps no SDD records. Host session transcripts are not
a documented skill input: their format and compaction retention are undocumented and a skill cannot learn its own
transcript path.

## 2. Decision Drivers

- Keep the observed agent's behavior unchanged (observer effect).
- Keep signals that compaction would otherwise drop, without changing tracked files.
- Work without devkit-spec, and keep one owner for feedback recording where it exists.
- Add no runtime code, hook, subagent dependency or always-loaded guidance.

## 3. Considered Options

- Conversation-only notes: no file, but compaction can drop the notes themselves.
- Optional append-only log in an ignored transient run directory, conversation fallback (selected): survives
  compaction without diff noise; costs an ignore check and a user-removed scratch file.
- `devkit docs remarks` entries: indexed and durable, but remarks hold situational facts about current behavior, not
  session logs, and need devkit-docs.
- Host transcript as the evidence source with a fresh examiner subagent: would recover compacted turns, but depends on
  an undocumented host format and path and puts plaintext transcripts with possible secrets into the debrief.
- Delegated independent critique: a fresh child sees only the coordinator's summary of the session, so it adds cost
  without independent evidence.

## 4. Decision Outcome

- The debrief runs inline in the invoking agent and delegates to no subagent.
  → `CAP-DLV-pilot-debrief#inline-debrief` (MUST)
- Start mode writes one append-only log per run under `.devkit/transient/pilot-debrief/` only after Git reports the
  path ignored, and keeps the log in conversation otherwise; the skill never stages or deletes it.
  → `CAP-DLV-pilot-debrief#ignored-log-place` (MUST), `CAP-DLV-pilot-debrief#log-preservation` (MUST NOT)
- The report stays in conversation; feedback items are recorded on the user's selection through `spec-feedback`
  when that skill is projected and the approach is `sdd`, and are otherwise kept in the report or written to a
  destination the user names; fix candidates are shown, never applied.
  → `CAP-DLV-pilot-debrief#sdd-feedback-routing` (MUST), `CAP-DLV-pilot-debrief#other-feedback-routing` (MUST),
  `CAP-DLV-pilot-debrief#fix-candidates-shown-only` (MUST)
- The debrief creates no proposal, spec, decision record, envelope or approval, because it is not a lifecycle stage.
  → `CAP-DLV-pilot-debrief#no-lifecycle-artifacts` (MUST NOT)
- The debrief reads no host transcript, even one the user names; compaction gaps are stated instead.
  → `CAP-DLV-pilot-debrief#no-transcript-evidence` (MUST NOT), `CAP-DLV-pilot-debrief#stated-coverage` (MUST)

## 5. Consequences

- Positive: one skill serves every development approach; feedback recording keeps its single owner.
- Negative: compacted turns are a coverage gap the report must state; a log covers only entries written while the
  start-mode instruction was in context.
- Risk: log writes may prompt for permission; entries are batched at turn ends and the user is told at start.
- Follow-up: if a host documents a stable transcript path and format for skills, revisit transcript evidence.

## 6. Confirmation

- The bundle integration test for `pilot-debrief` (user-only projection, no subagent or guidance assets).
- Review only: the log ignore check, routing and no-lifecycle-artifact clauses in the skill body.
