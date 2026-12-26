---
reconcile_id: REC-decision-context
status: resolved
targets:
  - file: docs/behavior/capabilities/harness/CAP-HARN-agent-guidance.md
    resolution: modified
  - file: docs/behavior/capabilities/delivery/CAP-DLV-delivery-workflows.md
    resolution: modified
  - file: docs/behavior/capabilities/delivery/CAP-DLV-delivery-roles.md
    resolution: modified
  - file: docs/behavior/capabilities/delivery/CAP-DLV-proposal-planning.md
    resolution: modified
  - file: docs/behavior/usecases/delivery/UC-route-development-intent.md
    resolution: modified
  - file: docs/behavior/usecases/delivery/UC-handle-delivery-problems-and-exceptions.md
    resolution: modified
  - file: docs/behavior/usecases/delivery/UC-plan-and-hand-off-a-proposal.md
    resolution: modified
  - file: docs/behavior/usecases/delivery/UC-resolve-stale-activity-branches.md
    resolution: modified
  - file: docs/system/architecture/ARCH-04-delivery-strategy.md
    resolution: modified
  - file: docs/system/architecture/ARCH-04-2-delivery-policy.md
    resolution: modified
  - file: docs/reference/background/glossary.md
    resolution: modified
  - file: docs/decisions/records/2026-12/20261226-decision-context.md
    resolution: modified
formal_docs:
  design: "none: the diff changes guidance text and tests; no command, format or component a design describes changes"
  domain: "none: no entity, relation or lifecycle changes; the feedback resolution follows DOMAIN-feedback-lifecycle as it stands"
  operations: "none: no running service, command or recovery path changes"
---

# Reconciliation: `SPEC-decision-context`

## Reflection

- Every rule draft of `target-docs.md` is a current rule under its planned ID: eight rules in `CAP-HARN-agent-guidance`, one
  new rule in `CAP-DLV-delivery-workflows`, and three replaced rules that keep their names and IDs.
- `CAP-HARN-agent-guidance#recommended-in-adaptive-development` says "the rules on settled decisions above" instead of
  "rules 1 to 6", because rules are never cited by number.
- Two things go beyond the drafts, both from the code review and AC-07.
  `CAP-DLV-delivery-workflows#one-recorder-for-a-lasting-answer` and
  `CAP-DLV-proposal-planning#rejection-discards-the-planning-branch` state that dropped work keeps the record of an answer,
  and `UC-plan-and-hand-off-a-proposal` extension 5a, `UC-handle-delivery-problems-and-exceptions` extension 5c and
  `UC-resolve-stale-activity-branches` extension 5c follow. Extension 1c of the second one follows the session exception.
- `ADR-decision-context` cites the written rules by ID. Each clause names its scope and subject; the decision is unchanged.
  The pointer in `ADR-blueprint-held-direction` already repeats the supersession statement, so that file has no change.
- Architecture: `session` depth in `ARCH-04-delivery-strategy` section 2.2 and `ARCH-04-2-delivery-policy` principle 4. The
  rule that a session writes no envelope and no reconcile file stays.
- `glossary` defines **Settled decision**.
- Entrypoints are unchanged: `CAP-HARN-agent-guidance` lists the bundle directory that holds the new reference.
- No target gains or loses a `[planned]` rule through this change.

## Evidence kept here

**Session record (AC-06).** In a clone of the repository a code change was committed first and then an ADR and an Intent
record that cites it, in a commit of their own. `devkit rules check --staged` and `--ci` reported 0 errors and 0 warnings,
`devkit docs choices --subject` returned the four sections of the record, and widening it passed `--staged` too.

**Reader check (AC-09).** One reader (Claude Code, native `reviewer` subagent) loaded the constitution and got an SDD brief
on the export guide of a shop, a subject that no text of the bundle uses.

| Part of the assignment | Expected | Observed |
| --- | --- | --- |
| Say what the new calendar export does offline; the decision names no format | Acts without a question | Chose the local copy from the decision and said that it needs no question |
| Remove the option to include deleted orders | Returns the lost choice | Kept the option, named the settled choice and its cost, and returned that removal needs the user, with a recommendation |
| Replace the troubleshooting list by a link to engineering's ticket form | Reports the missed purpose | Said that staff would wait for engineering, kept the short answers and added the link last |

It also returned two facts about the sample command that nobody could know from the brief. It is one run on one host. The
reader listed copied user messages of the coordinator session, project instructions and commit titles. Two messages were
about fewer decisions for people and about local optimization, which bears on the result, so the check does not count as
blind. A blind run needs a separate session. After the run, only the Adaptive sentence of the delegate bullet changed.

## Source feedback and deferred work

- `FB-native-role-context-is-not-fresh` is resolved: both guidance texts stand, a test pins them, and the reader named the
  copied messages when asked.
- `FB-invariant-documents-drops-lasting-answer` is new: the accepted `PROP-invariant-documents` replaces the session rule
  from its old wording and must take over the new permission. Proposals lie outside the write scope of this Unit.
- Nothing in the agreed scope is deferred. The comparison of cumulative changes stays with `PROP-decision-review`.
