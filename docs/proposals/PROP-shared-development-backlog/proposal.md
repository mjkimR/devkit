---
id: PROP-shared-development-backlog
title: Keep a shared backlog for Adaptive and SDD
summary: Queue future work in shared proposals. Hand each request to a lightweight Adaptive workspace or the existing SDD lifecycle and retain its outcome under specs/.
status: draft                         # draft | reviewing | accepted
created_at: 2026-12-22
target_area: delivery/
priority: high                        # critical | high | medium | low
size: L                               # advisory estimate, gates nothing: S | M | L | XL (dependent waves)
planning_effort: high                 # low | medium | high (hint for Planning)
dev_effort: high                      # low | medium | high (hint for Development)
milestone: MS-unified-development
boundaries:
  owns:
    - delivery/
    - documents/
    - governance/
  excludes:
    - docs/decisions/
task_kind: feature                    # feature | bugfix: the spec follows sdd-spec-<task_kind>
workflow: sdd-proposal
---

# [PROP-shared-development-backlog] Keep a shared backlog for Adaptive and SDD

## 1. Background & Hypothesis

During an Adaptive iteration a team notices that large imports need a cancellation option.
The team wants to revisit it after the first release. Months later a different session should
find why it mattered, see its priority and decide whether to start it. The original iteration
may have ended and the team may still be using Adaptive exclusively.

The current context records work in flight. Planned documents express agreed direction
(`CAP-DLV-adaptive-development`, “Current context record” and “Planned direction documents”).
Neither purpose fits an undecided request. The repository backlog queues draft proposals
(`CAP-DLV-backlog-and-milestones` §3.1), but proposal creation binds an SDD workflow
(`CAP-DLV-proposal-authoring` §1). Installing both approaches alone leaves this gap.

Use one queue for deferred requests and one place to find ongoing and completed work.
An Adaptive team should be able to follow a request from capture to a verified outcome in
`specs/` without ever starting an SDD workflow. The handoff has succeeded when the workspace
can replace the queued draft even after the project checkpoint changes.

## 2. Technical Spike Questions

- What distinguishes a neutral proposal from a bound SDD proposal? Check legacy drafts,
  missing workflow metadata, namespace lookup and older clients. A damaged SDD binding
  must never make a proposal eligible for Adaptive pickup.
- Can the proposed header support lookup without imposing a body format? Locate transfer
  and recovery evidence outside the required fields. Check competing claims and collisions against
  `CAP-DLV-spec-bundles` §3, “One slug, one unit”. Define the shared authority for pickup
  and when a local claim can be published or retried.
- How do document lookup, active-work providers and rule selection recognize the two
  workspace kinds? Test conflicting metadata, legacy SDD files and interrupted moves.
- Which recovery facts can move out of the project checkpoint without breaking existing
  context checks, extensions, parallel work or experiments without a directory?

## 3. Proposed Design & Impact

### Capture and discover

Prefer a lightweight proposal under `docs/proposals/` with an explicit neutral state.
Capture a request and its rationale under a stable ID. Allow priority, milestone, links and
a condition for reconsideration. Deferral requires no plan, approval or effort estimate.
Keep existing bound proposals on their original SDD path. Preserve legacy identities and
report ambiguous records for repair before pickup.

Both approaches should offer one read-only view of queued, active and paused work. Include
unassigned items, allow filtering by milestone and state, and show priority and approach
where known. Support editing, deferring and dropping queued requests. Keep closed work
searchable in history. A suggestion about what to do next leaves ownership unchanged.

### Share the workspace layout

Use `specs/<YYYY-MM>/<YYYYMMDD>-<slug>/` for both approaches. At pickup of a neutral draft,
resolve a new task using the current default or explicit entry. On resume, verify the
original task evidence. Neither the folder nor the current default can reselect live work.

| Record | What it owns |
| --- | --- |
| Neutral proposal | Future request, rationale, priority and optional milestone |
| Adaptive `spec.md` | Current goal, progress, recovery links and eventual outcome |
| SDD `spec.md` | The existing formal Unit and its workflow binding |
| Milestone | Theme and exit condition |
| Living Spec | Retained product behavior, agreed direction and project decisions |

Use one `spec.md` per recorded workspace. Start Adaptive work with this minimal template.

```markdown
---
id: SPEC-import-cancellation
title: Cancel a running import
approach: adaptive-dev
status: active
---

Try cancelling a large import and check what happens to the rows already written.
```

Only the four header fields are required for the Adaptive template. Allow an empty body,
free-form notes or a checklist. Supporting files such as `decisions.md`, `notes.md` and
`experiments/` are optional. Require no particular headings, plan, task list or reconciliation
file. A small immediate task can still skip both queue and workspace.

Read status from the header without parsing prose. Use `active` and `paused` for unfinished
work, `completed` for a verified result and `returned` for a historical attempt sent back
to the queue. The header supports discovery. Resume still needs original task evidence.

Apply the lightweight checks only to an explicit `approach: adaptive-dev` with valid identity
and status and no conflicting workflow evidence. Keep the existing SDD path for legacy specs
without an approach. A missing workflow alone never selects Adaptive. Report conflicting
metadata before pickup or completion. Preserve shared project checks and SDD enforcement
for damaged formal Units (`CAP-GOV-spec-rules` §3.8).

### Transfer and retirement

A request has at most one actionable owner. Transfer the rationale, source identity,
links, milestone evidence and supporting material to the successor. Resolve incoming
references and preserve open feedback at a valid destination. Verify that the successor
can be found and resumed before retiring the source. An interrupted transfer must leave
the last valid owner recoverable. Retry by the same request identity to avoid duplicates.

| Event | Proposed handling |
| --- | --- |
| Deferred or stale | Review during backlog or milestone review. Age alone never authorizes deletion. |
| Adaptive pickup | Retire the neutral proposal at successful transfer to the Adaptive `spec.md`. The workspace now owns active work. |
| Pause or resume | Keep the same workspace and task identity. Leave the queue unchanged. |
| Explicit return | End the active claim, retain its workspace as history and link one queued successor for the unfinished scope. |
| Adaptive completion | Keep the workspace with a verified outcome and evidence. Remove it from the active view. |
| SDD pickup | Bind the proposal through formal intake. Retire its directory at successful SDD handoff under `CAP-DLV-proposal-handoff` §4. |
| Drop, rejection, split or replacement | Preserve the authorized disposition, rationale and successor links under the applicable retirement rules. |

A return creates a new request for later pickup. It cannot switch a live task's approach.
Keep milestone membership on direct proposals. After transfer, evidence links let a reviewer
trace the outcome without counting a workspace as a second member. Handoff, dropping work
and an empty queue each fall short of verified delivery. Closing a milestone never triggers
bulk deletion.

### Incoming prerequisites

Use the shared `SPEC-` identity to preserve direct dependencies. At Adaptive handoff, resolve
live incoming `depends_on` edges to the successor in the same change under the existing
authorization rules. If an edge cannot move safely, retain the proposal and report the blocker.
On return, redirect live edges to the queued successor before retiring the active claim.
Only a uniquely resolved, valid completed spec satisfies a prerequisite. A paused or returned
attempt stays unsatisfied. Keep the existing SDD scheduling contract
(`CAP-DLV-backlog-and-milestones` §3.1).

### Adaptive decision tree

Start with the choices worth revisiting, including those made during immediate work. For
each consequential question, retain the chosen option, rationale, evidence, viable alternatives
and conditions for reconsideration. Distinguish a user decision from a working assumption.
Link a dependent choice to the assumption or earlier decision it relies on. Use a shared
reference when several choices rely on the same fact.

For example, a team defers import cancellation because imports finish within a second.
That assumption also informs the choice to omit progress reporting. If new measurements
show minute-long imports, surface both choices for review. Keep an unrelated file-format
choice intact. Reconsideration alone changes neither an accepted decision nor the backlog.

Keep task-local reasoning in `spec.md` or an optional `decisions.md`. Link experiments where
they support a choice. Promote durable project decisions to the existing decision documents
and link them from the workspace (`CAP-DLV-adaptive-development` §4, “Product notes and resume”).
Record why a choice changed and which one replaced it. Avoid an ADR for every trial.

### Resume after the queue changes

Keep `.devkit/adaptive-dev.md` as a Host-maintained project checkpoint. Aim to reduce it to
pointers for tasks with workspaces. Preserve its source commit, existing headings, extension
content, verification gaps and in-flight recovery facts under `CAP-DLV-adaptive-development`,
“Current context record”. Keep details inline for untracked immediate work and wherever
existing readers still require them. Move details only after proving a fresh session can
recover the same facts from a link. Preserve existing checkpoints through upgrades.

Keep each active task visible when another finishes. A broken link should surface a recovery
gap. Retain the last usable facts until resolved. A stale checkpoint cannot reopen completed
work, erase a decision or change task ownership.

### Non-goals

No external tracker, mandatory backlog record for immediate work, automatic mode switching,
retroactive unbinding of SDD proposals or mandatory log of each Adaptive iteration.

## 4. Lifecycle & Retirement Criteria

Demonstrate capture during an Adaptive task, replacement of current context, a fresh checkout,
reprioritization and completion under Adaptive without SDD artifacts. Repeat with a second
request picked up explicitly under SDD. Change the project default between capture and pickup
and again after work starts. Verify that only new work follows the changed default.

Test an unassigned item, an existing SDD draft, conflicting pickups, failed transfer, return to
queue and explicit drop. Verify milestone review against mixed outcomes and preserved links.
Removing and restoring development assets must leave the repository backlog intact.

Repeat retirement with open feedback and an interrupted transfer. Verify that retry preserves
one owner and every unresolved follow-up. Review an old deferred item without deleting it.
From a fresh checkout after checkpoint rotation, trace a retired request to its outcome and
reconsider only the choices affected by changed evidence. Resume a second paused task with
its original source and extension information intact.

Test a mixed `specs/` tree in a fresh checkout. Locate an active Adaptive workspace by the
former proposal identity and find its verified outcome in history after completion. Confirm
that the minimal Adaptive header works with an empty body and optional notes. Reject missing
or invalid status and conflicting bindings. Keep legacy SDD checks effective even for a broken
Unit. Exercise a dependent through interrupted transfer, retry, pause, return and eventual
completion. Verify that only verified completion unblocks it. Upgrade a legacy checkpoint with
an extension and an immediate task that has no workspace. Restore the previous checkpoint
if any recovery fact becomes unreachable.
