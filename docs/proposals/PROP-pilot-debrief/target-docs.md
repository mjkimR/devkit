---
id: PROP-pilot-debrief-target
title: Target Living Spec Structure for PROP-pilot-debrief
status: draft
proposal: PROP-pilot-debrief
created_at: 2026-12-11
# The Living Spec files this proposal changes, one "- file: <workspace-relative path>" each;
# devkit spec scope collect reads them as future evidence once the proposal has a plan-* source.
targets:
  - file: docs/capabilities/delivery/CAP-DLV-pilot-debrief.md
  - file: docs/usecases/delivery/UC-debrief-an-agent-session.md
  - file: docs/architecture/ARCH-05-2-components.md
---

# [Blueprint] PROP-pilot-debrief: Target Living Spec Structure for Pilot Debrief Catalog Skill

This document defines the target blueprint of the Living Spec changes proposal PROP-pilot-debrief makes if it is accepted, its capability rule drafts included. It represents a hypothesis plan subject to adjustment during implementation. Upon handoff, it is copied into specs/ to serve as a baseline for plan.md boundaries and reconcile.md targets.

---

## 1. System Capabilities Plan (docs/capabilities/)

### New document CAP-DLV-pilot-debrief (Pilot and session debrief)

- Frontmatter: `area: delivery`, `status: active` when Development lands it, `entrypoints:
  packages/devkit-catalog/src/devkit_catalog/pilot_debrief/bundle/skills/pilot-debrief/SKILL.md`,
  `usecases: [UC-debrief-an-agent-session]`.
- Summary: an opt-in user-invoked skill debriefs workflow friction of the current agent session, with an optional
  start-mode observation log, and proposes dispositions without changing the repository on its own.
- Scope: In-Scope: optional start-mode observation, the post-run debrief through four lenses, root-cause grouping,
  proposed dispositions, routing selected feedback. Out-of-Scope: runtime projection (`CAP-DIST-agent-projections`),
  feedback item format and recording (the `spec-feedback` skill of devkit-spec), sourced research
  (`CAP-DLV-deep-research`), design exploration (`CAP-DLV-design-exploration`), implementation of fix candidates (the
  consumer's workflow). Scope Excluded: host transcript reading (pending question q1), cross-session analysis,
  subagent delegation, hooks, lifecycle artifacts.
- Interface: `/pilot-debrief start [focus]`; `/pilot-debrief` (debrief); log
  `.devkit/transient/pilot-debrief/<run>/observations.md`.

Rule drafts (section 3, Business Rules and Policies):

1. **Opt-in entry**: WHERE `pilot-debrief:core` is selected, sync MUST deploy one user-only skill without subagents,
   always-loaded guidance or Python commands.
   Test: `packages/devkit-catalog/tests/integration/bundles/test_pilot_debrief.py`.
2. **Explicit invocation**: The skill MUST run only on explicit user invocation.
   Review: the entry guard and the user-only projection integration test.
3. **Unobserved behavior**: WHILE start mode is active, the agent MUST work as it would unobserved, asking no
   additional questions and adding no extra caution, narration or confirmation because of the observation.
   Review only: the start-mode instruction.
4. **Observation entries**: WHILE start mode is active, WHEN the agent guesses at an ambiguous instruction, works
   around a problem without reporting it, skips, abandons or contradicts a skill or rule, receives a user correction,
   meets unexpected tool or workflow friction, or the user flags a moment, the agent MUST append one line to the run's
   observation log. Review only: the start-mode instruction.
5. **Ignored log place**: WHEN start mode begins, the skill MUST write the observation log in a new run directory
   under `.devkit/transient/pilot-debrief/` only after Git reports that path ignored, and MUST keep the log in
   conversation otherwise. Test: `packages/devkit-catalog/tests/integration/bundles/test_pilot_debrief.py`.
6. **Log retention**: The skill MUST NOT stage, delete or move an observation log; the debrief MUST name the log's
   path. Review only: the entry procedure.
7. **Debrief lenses**: WHEN debriefing, the agent MUST audit the session's visible history, the observation log when
   one exists, the working-tree diff and verification outcomes for skill, rule and protocol adherence, silent
   workarounds and blockers, user corrections, and avoidable exploration or round trips.
   Test: `packages/devkit-catalog/tests/integration/bundles/test_pilot_debrief.py`.
8. **Stated coverage**: IF earlier turns were compacted and no observation log exists, THEN the debrief MUST state
   that coverage limit. Review only: the debrief procedure.
9. **Grouped dispositions**: WHEN reporting, the agent MUST group findings by root cause, lead with the groups and
   their proposed dispositions (feedback item, fix candidate or dismissal) and give the evidence after them.
   Review only: the report shape in the skill.
10. **Report authority**: WHEN the debrief finishes, the agent MUST return the report in conversation and MUST NOT
    change repository files, record feedback, apply a fix candidate or commit unless the user selects that action.
    Test: `packages/devkit-catalog/tests/integration/bundles/test_pilot_debrief.py`.
11. **Feedback routing**: WHEN the user selects a feedback disposition, the agent MUST record it through the installed
    `spec-feedback` skill's procedure, and IF that skill is not installed, THEN keep it in the report or write it to a
    destination the user explicitly names under that destination's existing format.
    Review only: the routing section of the skill.
12. **No lifecycle artifacts**: The debrief MUST NOT create a proposal, spec, decision record, envelope or approval.
    Review only: the entry procedure.
13. **Evidence privacy**: WHEN logging or reporting, the agent MUST cite evidence by pointer and short paraphrase and
    MUST NOT record secrets, credentials or personal data. Review only: the entry procedure.
14. **Inline debrief**: The skill MUST run inline in the invoking agent without delegating to a subagent.
    Test: `packages/devkit-catalog/tests/integration/bundles/test_pilot_debrief.py` (no agents directory).
15. **Independent lifecycle**: WHEN the bundle is removed or reselected, sync MUST preserve observation logs, user
    artifacts and other selected bundles. Test: the integration removal check.

Note for Development: rule 11 splits into two rules if `RULE` checks report two responses; keep the bold names.

---

## 2. Use Cases Plan (docs/usecases/)

### New document UC-debrief-an-agent-session (Debrief an agent session)

- Frontmatter: `area: delivery`, `primary_actor: AI coding agent`, `supporting_actors: [Developer]`,
  `capabilities: [CAP-DLV-pilot-debrief]`, the SKILL.md entrypoint.
- Goal: the developer receives root-cause-grouped friction findings of one session with proposed dispositions.
  Trigger: the developer invokes `/pilot-debrief` (optionally `start` earlier in the session).
- Main success scenario: (1) the agent locates the session's observation log if any; (2) audits the history, log,
  diff and verification outcomes through the four lenses; (3) groups findings by root cause; (4) presents the triage
  summary with dispositions and the evidence; (5) carries out the dispositions the developer selects.
- Extensions: 1a no log and compacted history: state the coverage limit; 1b several candidate logs: ask the developer
  to pick; start-mode path not ignored: log stays in conversation; 5a `spec-feedback` absent: keep selected feedback
  in the report or the named destination; 5b no disposition selected: the use case ends with the report.

---

## 3. Architecture & Decision Impact (docs/architecture/ & docs/decisions/)

- `ARCH-05-2-components` §1 catalog paragraph (lines 79-97): add one sentence placing the opt-in `pilot-debrief`
  bundle under `devkit_catalog/pilot_debrief/bundle/` with a user-invoked skill, no roles and no runtime dependency,
  owned by CAP-DLV-pilot-debrief.
- Unaffected otherwise. Searching `docs/architecture/` for `transient`, `user-invoked` and `feedback` found:
  `ARCH-07-deployment` §tree comment "transient/ # Atomic transaction journals" (descriptive; deep-research run
  directories already live there, `ARCH-07-deployment` lines 208-212); `ARCH-06-runtime-view` journal recovery
  (sync-owned files only); `ARCH-04-2-delivery-policy` rule 1 "non-blocking improvements become feedback records"
  (the debrief records feedback only through `spec-feedback`, consistent with it); `ARCH-05-4-distribution-components`
  lock and journal (sync-owned). None constrains a catalog skill's own subdirectory under `.devkit/transient/`.
- PADR `PADR-pilot-debrief-conversation-first` is promoted at handoff.

## 4. Non-Living-Spec changes

- `packages/devkit-catalog/pyproject.toml` entry point; `.devkit/architecture.toml` `data_roots` entry
  `pilot_debrief`.
- `packages/devkit-catalog/README.md`: table row and a short section.
- `guides/install/bundle-recommendations.md`: one row (explicit `core`, user-invoked, dist and catalog suffice, works
  under either approach).
- Tests: `packages/devkit-catalog/tests/integration/bundles/test_pilot_debrief.py` and
  `packages/devkit-catalog/tests/e2e/bundles/pilot_debrief/` following the design-explore precedent.
