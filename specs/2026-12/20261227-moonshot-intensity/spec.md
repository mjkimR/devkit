---
id: SPEC-moonshot-intensity
title: Honor user-selected Moonshot intensity
summary: Let users override the default competition size and round budget while preserving independent experiments and caller limits.
status: completed
created: 2026-12-27
related_capabilities: [CAP-DIST-essential-bundle]
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-moonshot-intensity] Honor user-selected Moonshot intensity

## 1. Problem Statement & Motivation

The default and deep presets can be mistaken for ceilings. Users need predictable control over the
breadth and duration of a competition without sacrificing the independent experiments.

## 2. User Stories

- **US-1** As a user, I can set either track's size and the round count in ordinary language.
- **US-2** As a coordinator, I can distinguish a queue from a genuine conflict in the requested budget.

## 3. Non-Goals

- **Scope Excluded** New roles, syntax, permissions, unbounded searches, changes to the shared single-design procedure
  or an extra confirmation on every run.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Override only the specified settings
- **Given** an ordinary or deep competition
- **When** the user specifies counts or limits above or below the preset
- **Then** replace the matching defaults, keep the other defaults and recalculate assignments.
  Three conventional attempts and five designers require thirteen assignments per round, including five probes.

### [AC-02] Respect feasible work
- **Given** a limited number of concurrent slots
- **When** the requested work fits the total budget
- **Then** queue work without trimming it or asking again. Protect one experiment per designer and independent scoring.
  When binding limits conflict with explicit sizing, ask once for a feasible choice before dispatch unless the user
  already supplied a priority. Keep permissions and host limits in force.

### [AC-03] Respect the requested stopping rule
- **Given** verified success before the requested round count
- **When** the user specified a maximum or an exact count
- **Then** allow early success to stop a maximum, but continue fresh hypotheses for an exact count.
  Stop on exhausted evidence or binding limits, explain shortfalls and never extend without a new budget.
