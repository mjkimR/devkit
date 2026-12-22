---
id: SPEC-shared-workspace-backlog
title: Keep a shared backlog and lightweight Adaptive workspaces
summary: Queue requests independently of approach and preserve their identity, rationale and outcome through pickup, return and completion.
status: in-progress
created: 2026-12-22
decomposed_from: PROP-shared-development-backlog
related_capabilities: [CAP-DLV-backlog-and-milestones, CAP-DLV-adaptive-development, CAP-DLV-proposal-authoring, CAP-DLV-proposal-handoff, CAP-DOCS-document-model, CAP-GOV-spec-rules]
related_usecases: [UC-advance-an-idea, UC-route-development-intent, UC-plan-and-hand-off-a-proposal]
workflow: sdd-spec-feature
---

# [SPEC-shared-workspace-backlog] Keep a shared backlog and lightweight Adaptive workspaces

## 1. Problem Statement & Motivation

Handed off from proposal PROP-shared-workspace-backlog on 2026-12-22.
- **Preserved Materials**: `docs/materials/2026-12/20261222-shared-workspace-backlog`
- Target Docs Blueprint: `PROP-shared-workspace-backlog-target` (Living Spec targets for this plan and reconcile.md)

### 1. Background & Hypothesis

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

## 2. User Stories

- **US-1**: As a maintainer following `UC-advance-an-idea`, I can defer a request and find it after changing approaches.
- **US-2**: As a Host following `UC-route-development-intent`, I can publish one claim and recover decisions from an empty-body workspace.
- **US-3**: As a planner following `UC-plan-and-hand-off-a-proposal`, I can adopt a queued request while preserving formal checks and dependencies.

## 3. Non-Goals

1. **Scope Excluded**: External tracking, compulsory immediate records, automatic switching, package consolidation, retroactive unbinding and iteration logs.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Recognize explicit ownership
- **Given** mixed dated specs, queued proposals and legacy formal anchors
- **When** reading, checking or fixing the tree
- **Then** accept four Adaptive fields with an empty body, require no formal companions, retain shared validation and report invalid or conflicting records without changing ownership.

### [AC-02] Protect workflow boundaries
- **Given** neutral or Adaptive metadata, including contradictions
- **When** invoking generic workflow selection or mutations
- **Then** refuse binding with WORKFLOW_NOT_BINDABLE and exit 2 before writes while allowing a custom workflow on its own anchor.

### [AC-03] Discover and recommend
- **Given** a deferred request, active and paused tasks and returned and completed history
- **When** listing, searching and recommending across namespaces
- **Then** hide valid history by default except feedback, filter joined anchors by state and milestone, show ownership and preserve formal overlays and prerequisite order without selecting a task.

### [AC-04] Adopt under SDD
- **Given** a published neutral request and a matching SDD continuation
- **When** invoking `devkit spec proposal new --from-queue` or another formal mutation
- **Then** only explicit, validated adoption binds the same source in place, retaining supporting files and pickup evidence. Reject a missing workflow or conflicting source without edits.

### [AC-05] Transfer across clones
- **Given** two candidates on the same published revision
- **When** publishing, retrying or returning a request under the shared procedure
- **Then** keep one owner, recover the winner by original identity, preserve decisions, placement, materials, feedback, namespace and outgoing targets, and retarget authorized live dependencies or retain the source.

### [AC-06] Establish readiness
- **Given** a prerequisite on an attempt
- **When** checking the selected base
- **Then** only a unique valid completed spec qualifies, requiring retained outcome and reachable evidence for transferred Adaptive work. An ordering exception leaves blockers intact.

### [AC-07] Preserve history on handoff
- **Given** a returned attempt and another accepted proposal
- **When** rewriting references, settling conflicts and checking collisions
- **Then** keep the attempt byte-identical except live feedback, and refuse translated ID or alias collisions before any write.

### [AC-08] Resume from a fresh checkout
- **Given** a rotated checkpoint with concurrent tasks and changed defaults
- **When** resuming or completing a transferred request
- **Then** recover original task and linked choices, preserve extensions and immediate inline facts, keep previous facts on broken links and distinguish verified delivery from milestone removal.

## 5. Carried Proposal Notes

Sections of the proposal that did not map to a spec section. Trim or promote them while drafting; they are not contracts.

### 2. Technical Spike Questions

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

### 3. Proposed Design & Impact

#### Capture and discover

Prefer a lightweight proposal under `docs/proposals/` with an explicit neutral state.
Capture a request and its rationale under a stable ID. Allow priority, milestone, links and
a condition for reconsideration. Deferral requires no plan, approval or effort estimate.
Keep existing bound proposals on their original SDD path. Preserve legacy identities and
report ambiguous records for repair before pickup.

Both approaches should offer one read-only view of queued, active and paused work. Include
unassigned items, allow filtering by milestone and state, and show priority and approach
where known. Support editing, deferring and dropping queued requests. Keep closed work
searchable in history. A suggestion about what to do next leaves ownership unchanged.

#### Share the workspace layout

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

#### Transfer and retirement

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

#### Incoming prerequisites

Use the shared `SPEC-` identity to preserve direct dependencies. At Adaptive handoff, copy
all outgoing `depends_on` IDs and the original namespace onto the successor anchor when
present. Compare the resolved targets before and after the move. Keep an authorized
ordering exception separate from its edges, including on return. Resolve
live incoming `depends_on` edges to the successor in the same change under the existing
authorization rules. If an edge cannot move safely, retain the proposal and report the blocker.
On return, redirect live edges to the queued successor before retiring the active claim.
Only a uniquely resolved, valid completed spec satisfies a prerequisite. A paused or returned
attempt stays unsatisfied. Keep the existing SDD scheduling contract
(`CAP-DLV-backlog-and-milestones` §3.1).

#### Preserve decisions and their sources

Start with the choices worth revisiting, including those made during immediate work. For
each consequential question, retain the chosen option, rationale, evidence, viable alternatives
and conditions for reconsideration. Distinguish a user decision from a working assumption.
Link a dependent choice to the assumption or earlier decision it relies on. Use a shared
reference when several choices rely on the same fact.

Keep task-local reasoning in `spec.md` or an optional `decisions.md`. Link experiments where
they support a choice. Promote durable project decisions to the existing decision documents
and link them from the workspace (`CAP-DLV-adaptive-development` §4, “Product notes and resume”).
Record why a choice changed and which one replaced it. Avoid an ADR for every trial.

#### Resume after the queue changes

Keep `.devkit/adaptive-dev.md` as a Host-maintained project checkpoint. Aim to reduce it to
pointers for tasks with workspaces. Preserve its source commit, existing headings, extension
content, verification gaps and in-flight recovery facts under `CAP-DLV-adaptive-development`,
“Current context record”. Keep details inline for untracked immediate work and wherever
existing readers still require them. Move details only after proving a fresh session can
recover the same facts from a link. Preserve existing checkpoints through upgrades.

Keep each active task visible when another finishes. A broken link should surface a recovery
gap. Retain the last usable facts until resolved. A stale checkpoint cannot reopen completed
work, erase a decision or change task ownership.

#### Planning decisions

The queue stores a decision to revisit work. The task resolver decides the approach only
when someone picks it up. The four-field template, shared paths and established SDD route
settle the direction. The comparison in `docs/materials/2026-12/20261222-shared-workspace-backlog/pickup.md` explains how to preserve them.

**Capture.** Both entry guides use one repository procedure supplied with docs. Write a
proposal bundle with the normal ID, title, English summary, creation date and a nonblank
request and rationale. Use `status: queued` and `approach: unassigned` together. Leave out
workflow keys, task kind, effort and SDD records. A reconsideration condition can defer
recommendation without claiming the request. Require an explicit decision to queue an
incidental idea. Older installations may reject the unfamiliar status. Treat mixed trees
as read-only for those clients and update readers and fixers before producing these records.

**Recognition.** Share one structural classification in devkit-docs across index, rules
and consumers. Only the exact pair on a valid bundle is neutral. Only the exact Adaptive
approach on a valid dated spec with matching ID, nonblank title and listed status is
lightweight. Validate optional fields when present. Reject contradictions including a
workflow key even if null, gate or envelope files, SDD task kind, blueprint, plan, tasks
or reconcile artifacts in reserved locations. Never inspect free prose for the approach.
A missing marker stays on the old path, including legacy unbound and single-file proposals.
An unknown or inconsistent marker, malformed anchor, alias collision or conflicting prior
binding requires repair. Compare the retained source on mutation so stripping metadata
cannot opt a formal Unit out. Keep formal checks wherever formal ownership is possible.
No fix can manufacture eligibility, retire a record or complete ambiguous work.

**One view.** Build a Host report from `devkit docs list proposal spec --all-namespaces -n 0`
and the returned anchors, with `--history` for past work. Limit rows to anchors. Show ID,
title, state, priority, milestone or unassigned, namespace, source and known binding.
Filter the joined rows by state and milestone, distinguishing historical evidence from
membership. Preserve SDD overlay precedence for in-flight branches and label missing or
unavailable sources. A queued record with a published SDD binding is a formal draft.
An unclaimed request remains visible alongside active and paused work. Treat unresolved
identities as repair items. Neither this view nor a branch tip is publication evidence.

**Publishing.** Use the project's one agreed integration ref, the local base for a local
project or the shared upstream base across clones. Prepare one candidate on its observed
commit in an isolated checkout. Validate the projected tree and exercise lookup and
recovery there before publishing. Use existing authorized Git integration with an
expected-old-tip check or a serialized integration queue that rechecks the same source.
A stale base requires reread and fresh validation. Without access, permission or a
serialization mechanism, keep the candidate provisional. Never force a ref or treat a
local lock across independent clones as sufficient. No delivery work starts on a provisional
claim. Apply this discipline to queue edits, pickup, return and terminal transitions.
Keep SDD's own approval and branch rules once bound.

Match retries by original proposal ID, source revision and task identity. Reopen the
published successor on an exact match, including after a lost acknowledgment. A competing
task stops with the published owner. If the source remains, recover or discard only the
caller's own provisional effects under existing authority before retry. If neither side
can be established, report the gap and preserve both. Verify all paths, permissions,
namespace registrations, slug and alias translations, link targets and the projected
dependency graph across namespaces. Reject a destination collision, escape, symlink,
unreadable source, cycle or unauthorized incoming edit before publication. Never edit
another checkout or rewrite completed history. Preserve the source in the parent commit.

**Transfer evidence.** For a queued pickup retain a small UTF-8 YAML record named
`pickup.yaml` with the original proposal ID and aliases, source revision, namespace,
original task object, project, goal, rationale, links, priority, milestone evidence and
a map of carried paths. Keep it beside the Adaptive anchor, or in proposal materials for
SDD where normal handoff carries it to dated materials. Check it against the source at
transfer. This is evidence for that operation only. A standalone workspace needs no
sidecar. Retain only nonsecret recovery data. Keep live progress in the workspace and
the required recovery facts in the checkpoint. On verified completion retain the outcome
and verification reference in the workspace, using the transfer record when the body
stays empty. For a transferred request verify the record and evidence destination before
publishing completion or treating the result as ready. Check missing evidence against the
retained source and Git history. Unknown evidence cannot release a dependent.

Resolve a former proposal ID for the report by matching the unique recorded origin,
including translated aliases and SDD handoff provenance. Follow explicit return links to
the current request, showing attempts separately. Refuse loops, missing links or competing
matches. This historical lookup creates no aliases across kinds and cannot resolve a
current reference or satisfy a prerequisite. Keep the original slug for pickup. Carry
optional namespace, aliases translated to spec IDs, and prerequisites on the anchor
only when present. Preserve the original proposal names in transfer evidence. A return
uses a fresh unused slug and records the reciprocal IDs, the remaining scope and the old
attempt's evidence. Preserve outgoing prerequisites, namespace and still-valid milestone
placement on the successor. Move live edges with explicit disposition and carry open
feedback exactly once, repairing actual relative links and references. Keep prior evidence
reachable by ID or source revision. For a drop, split or replacement, preserve the
decision, reason and successor IDs in the authorized commit searchable by original ID.
Relocate open feedback and retained material before deleting a neutral draft.

**SDD adoption.** Extend guarded `devkit spec proposal new` with an explicit
`--from-queue` mode for the existing neutral bundle. Require an SDD continuation, validated
workflow, task kind, matching source and all normal creation and branch checks except
the candidate's own occupancy. Preserve the ID, request and supporting files, replace
neutral metadata with the formal draft binding and publish before Planning. No implicit
unbound fallback. Refuse ordinary formal mutations of neutral records. Existing SDD
acceptance, feedback moves, handoff, cleanup and direct intake stay in place.
Exclude valid returned history on each relevant snapshot only from reference rewrites
and automatic conflict settlement, except for live feedback. Keep all returned IDs and
aliases in the collision index. Test that a translated alias matching a returned attempt's
alias refuses handoff before any write.

**Generic workflow access.** A matching filename alone cannot enroll a neutral or
Adaptive anchor. Enforce the exclusion before writes at the generic workflow boundary,
including explicit binding, default selection and rebinding. Reject incompatible records
before creating decisions or envelopes. Keep policy with SDD and avoid imports of docs
or spec from the workflow engine. Use a generic constraint supplied by the owning
methodology, leaving unrelated workflow layouts unaffected.

**Checkpoint.** Keep all required recovery facts inline for this release. Link detailed
notes and decisions only after checking their destinations. Preserve backups in Git and
verify equivalent recovery before replacing a checkpoint. A failed check leaves the
previous facts in place. Record active and paused tasks separately and keep immediate
work inline. Decision impact analysis belongs to separate work.

#### Non-goals

No external tracker, mandatory backlog record for immediate work, automatic mode switching,
retroactive unbinding of SDD proposals or mandatory log of each Adaptive iteration.

### 4. Lifecycle & Retirement Criteria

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
recover both choices linked to the same assumption with their evidence intact. Resume a second paused task with
its original source and extension information intact.

Test a mixed `specs/` tree in a fresh checkout. Locate an active Adaptive workspace by the
former proposal identity and find its verified outcome in history after completion. Confirm
that the minimal Adaptive header works with an empty body and optional notes. Reject missing
or invalid status and conflicting bindings. Keep legacy SDD checks effective even for a broken
Unit. Exercise a dependent through interrupted transfer, retry, pause, return and eventual
completion. Verify that only verified completion unblocks it. Upgrade a legacy checkpoint with
an extension and an immediate task that has no workspace. Restore the previous checkpoint
if any recovery fact becomes unreachable.

With a returned attempt and only its queued successor left, recommend the successor.
Repeat an authorized out-of-order pickup through return and assert identical outgoing
targets, namespace and continuing blocker. Hand off another proposal under SDD and
compare the returned anchor and notes byte for byte while its open feedback reference
changes. Attempt generic binding to both neutral and Adaptive anchors, including a default
workflow, and verify refusal leaves both files and records unchanged. Verify a matching
unrelated custom workflow still operates on its own anchor.

