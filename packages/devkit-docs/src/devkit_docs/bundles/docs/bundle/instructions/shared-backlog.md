---
name: shared-backlog
description: Read before handling deferred requests, finding or recommending work, transferring ownership or managing an Adaptive workspace.
---

# Shared backlog

As Host, use the project's command prefix for `devkit`.
On older clients, keep mixed trees read-only until readers and fixers support both markers.

## Find work without claiming it

1. Run `devkit docs list proposal spec --all-namespaces -n 0` and read the anchors.
   Add `--history` to list or `devkit docs search <query> --all-namespaces` for returned and completed work.
   Include historical work's open feedback via `devkit docs list feedback --status open --all-namespaces -n 0`.
2. Report anchors only, including unassigned requests and active and paused Adaptive work without targets.
   Show ID, title, state, priority, milestone or unassigned, namespace, source path and revision, and known approach or workflow.
   Join exact proposal IDs to each milestone's `proposals` list using `devkit docs list milestone --history --all-namespaces -n 0`.
   Read transferred priority from pickup evidence and historical placement from the roadmap at its Git source revision.
   Filter after joining by state and milestone. Count only direct proposal members.
3. Keep the recorded draft status. Report `planning_branch` separately as a source.
   Include branch-only work with its ref and revision. Read the actual proposal or spec before offering continuation.
   Prefer specs over same-slug proposals. A branch name alone never changes eligibility or ranking.
   Label missing, skipped or unavailable sources and conflicting identities for repair.
   This view cannot prove publication.
4. For a former ID, match one origin in `pickup.yaml` by proposal or original alias.
   Check translated aliases and SDD handoff provenance, including the dated materials.
   Follow reciprocal return links, showing attempts separately.
   Find dispositions via `git log --fixed-strings --grep=<original-ID> <base>`.
   On a loop, missing link or competing match, report unresolved ownership and stop
   ("Repair a contradictory record").
   Use provenance only for history, never as cross-kind aliases or live prerequisite resolution.

## Recommend or check explicit pickup

1. Offer continuation for in-flight work first. For active or paused Adaptive work verify the original task through its entry.
   Exclude returned attempts. Rank their queued successors normally.
2. Pin and report the local base ref and commit with `git --no-lazy-fetch rev-parse --verify '<base>^{commit}'`.
   Enumerate `git --no-lazy-fetch ls-tree -r --name-only <sha> -- .devkit/config.toml docs specs`.
   Read each input with `git --no-lazy-fetch show <sha>:<path>` at that commit across all namespaces, including archived milestones.
   Stop on failed reads. Never fetch implicitly, claim freshness or rank from working files or branch tips.
3. For each direct `depends_on` ID require one valid exact spec anchor with `status: completed` at that base.
   For Adaptive transfers check pickup, outcome and verification file below. Check Git history for missing evidence.
   Stop at satisfied targets. No edges means ready.
   Report each blocker ID and reason (unfinished or rejected proposal, unfinished spec, invalid or unknown evidence).
   Only explicit user pickup can override ordering. Record IDs and reasons in Planning decisions or the workspace
   (`ordering_exception` in pickup evidence for an empty body). Keep the edges and blockers. Repair invalid references and cycles first.
4. When idle, filter queued requests and formal drafts by prerequisites, even critical items.
   Hold unmet reconsideration conditions and route `needs_decompose` to backlog review.
   Match each proposal to its milestone by exact ID in `proposals` at that commit.
   Rank critical first by milestone state (active, ready planned, none, unready planned, done, dropped).
   For others use the first three groups and send the rest to review.
   A planned milestone is ready when every milestone prerequisite is done or dropped.
   Break ties by milestone creation date and ID, priority critical/high/medium/low (default high), size S/M/L/XL (default M),
   request creation date (missing last) and ID.
   Recommend without task selection, activation or pickup.

## Who may act

1. Take a queued request before you work on it or complete it.
2. Several sessions of the owning task may work at once. The state at landing decides whose work counts ("Publish each change" step 6).
3. While a workspace is paused, publish its resume before you work on it, land its work or complete it.
   Judge local work by the ref you last read, landing and completion by the integration tip.
4. When the user orders a pause, a return, a drop or a change to an Adaptive workspace from another task's session, show the
   current owner and get one confirmation before you apply it. Leave work, landing and completion to the owning task.
   Another task takes over Adaptive work only by a return and a fresh pickup.
5. Check the draft itself before editing, splitting or accepting it. A local or fetched branch reserves nothing.
   Start Planning without fetching for claims, making a claim commit or publishing a branch to reserve the draft.
   A draft never returns to the queue. Postponing it keeps the draft. Reject abandoned work.
6. Preserve existing workspaces and branches. Show the existing path on a duplicate start.
   Report a plan branch without a published formal proposal or spec. Check both the integration and branch tips.
   When the publishing task is different or unknown, remove it only after the user's approval.
   Continue an existing workspace explicitly. Before discarding work, confirm authority and recheck its tip.

## Protect local edits

Before replacing, accepting or deleting work, compare the affected files with the versions you read.
For a directory removal include added and missing files. On a change, preserve the newer work, reread and reconsider.
For manual edits make the comparison immediately before applying the edit. It cannot detect a later write.
On failure restore only files still matching your own output. Leave unrelated files alone.

## Publish each change

For every transition below, including queue edits, follow these steps.

1. Use the agreed integration ref, local base for local projects or shared upstream base across clones.
   Prepare one isolated candidate from its observed commit.
   Retain the source as parent. Leave other checkouts untouched.
2. Check the published source and its history for prior bindings.
   Before queue edits exclude published successors and verify the request is still neutral.
   Only a valid bundle with both `status: queued` and `approach: unassigned` is neutral.
   Keep unmarked, single-file and legacy unbound drafts on their existing route.
   After published adoption follow SDD draft approvals, branch rules and handoff.
   Stop on invalid markers, a stripped binding or contradictory evidence, including a workflow key even if null,
   task kind, effort, gates, envelopes, blueprint, plan, tasks or reconciliation on a lightweight record.
3. Before staging check permissions, namespace registrations and source and destination paths.
   Refuse unreadable files, symlinks, escapes and collisions, including aliases translated across proposal and spec IDs.
   Reserve slugs across namespaces and history except the source being replaced.
4. Run `devkit rules check` on the candidate. Fix in scope and repeat until clean.
   Recheck the projected graph, links, evidence, lookup and recovery from a fresh checkout before publishing.
   If any fact, file or live edge lacks a verified destination, retain the last valid owner.
5. Create one fresh ID for the change and write it into the commit message as the trailer `Request-Change: <id>`.
   Keep the ID when you rebuild the change and the line when you squash it.
   Integrate the entire authorized change conditional on the expected old tip,
   or via a serialized queue rechecking that tip and source.
   New feedback needs none. A draft change requires no condition on a Planning branch.
   A local lock cannot serialize clones. Never force a ref.
   Without authority, access or serialization keep the candidate provisional and start no delivery or Planning.
   Verify one owner or the terminal state on the published ref.
6. Before you land work, check at the tip you merge onto that the attempt is still open.
   Repeat the check if the tip moves. If the attempt has ended, keep the work unlanded and report it.
   A merge without conflicts does not show that the attempt is open.

### Interrupted publication or stale base

1. Reread the agreed ref after a race, lost acknowledgment or interruption.
   Take the `Request-Change` ID from your surviving candidate commit and search the complete commit messages of the
   published history for it (`git log --fixed-strings --grep='Request-Change: <id>' <ref>`).
   Never compare commit hashes alone, because integration can rewrite them.
2. If the history holds the ID, reuse that exact published result once, even if later changes followed.
3. Rebuild only if you know the ID, the complete history would show it and does not, and the change is still allowed at the
   observed tip. A shallow history cannot prove absence.
   Reconcile only your authorized provisional changes on that tip, keep the ID and rerun all checks with the original task.
4. If the candidate or its trailer is gone, never rebuild. Reuse only a pickup or return whose published evidence
   proves it is yours: match original proposal ID, source revision, project and unchanged task in `pickup.yaml`
   or `returned_to`.
5. Stop on a competing transition and report the current owner or terminal state.
6. If neither side can be established, preserve both and report the recovery gap.
   Whenever you neither reuse nor rebuild, report the published state, or that it cannot be read, and stop.

### Repair a contradictory record

1. While a record is contradictory, only read and report it and keep its dependents blocked.
   Propose a repair with its evidence and apply it only after the user's approval.
2. Keep an ended attempt ended. A repair may correct its links, identities and markers.
3. If the evidence leaves open whether an attempt ended, let the user decide that first.
   Finding that it never ended is no reopening. An attempt whose successor was published stays ended.

## Prepare the transition

### Capture or edit

1. For an explicit deferral use `.devkit/managed/docs/templates/queued-proposal.md` at
   `docs/work/proposals/PROP-<slug>/proposal.md`. Leave incidental ideas as notes until the user decides to queue them.
   Use a fresh slug, matching ID, title, English summary, creation date and nonblank Request and Rationale sections.
   Preserve relevant links, priority and any condition for reconsideration.
   For placement, add the exact proposal ID to one milestone's optional `proposals` list in the same change.
   Keep milestone IDs out of proposal fields and prose.
   Save the request without selecting its future task, adopting a workflow or requiring an estimate.
2. To revise, defer again or reprioritize, edit the same unclaimed anchor in place.
   Review stale items with the user. Age and milestone closure confer no deletion authority.

### Pickup

1. For authorized pickup resolve one new task via `devkit config task-approach` with the default or explicit entry.
   Reuse prior intake. For retries and continuations verify original evidence.
2. For SDD use its guarded `--from-queue` adoption with matching continuation evidence.
   Verify the same proposal gained the formal draft binding in place and retained its supporting files and
   `materials/pickup.yaml`. Keep the proposal in its milestone. If unavailable, leave the neutral source alone.
3. For Adaptive use `.devkit/managed/docs/templates/adaptive-spec.md` at `specs/<YYYY-MM>/<YYYYMMDD>-<slug>/spec.md`.
   Keep slug and title. Translate `PROP-` to `SPEC-` in ID and aliases. Copy namespace and outgoing
   `depends_on` exactly where present. Remove the proposal from its milestone's `proposals` list in the same commit.
   Leave milestone IDs out of the spec and `pickup.yaml`.
   Keep progress and choices in the workspace and add the task to the project checkpoint.
   Allow an empty body. Standalone workspaces need only the four template fields.
4. For queued Adaptive work write `pickup.yaml` beside the anchor.
   Compare the UTF-8 YAML mapping to the published source and task before retiring the proposal in this same change.
   Keep only nonsecret facts.

| Field | Value at pickup |
| --- | --- |
| `proposal`, `aliases` | Original full proposal ID and original proposal alias list (default `[]`) |
| `source`, `namespace` | Full observed Git commit and source namespace (default `global`) |
| `task`, `project` | Unchanged object with `task_id`, `approach`, `origin` and a separate stable project identifier |
| `goal`, `rationale`, `links` | Exact Request and Rationale section texts and a list of references (default `[]`) |
| `priority` | Source value or `null` when absent |
| `paths` | Map files relative to source bundle to destination-relative files, including `proposal.md: spec.md` |

### Preserve references on every transfer or retirement

1. Inventory files and decisions, including source feedback and evidence.
   Preserve the complete request text and choices in the successor or linked notes, even with an empty spec body.
   Keep relative paths where possible. Verify every mapped destination against the original.
2. Move open feedback exactly once to the receiving bundle's `feedback/` preserving IDs, observations and status.
   Without a successor, or for feedback that arrives after the record is gone, use
   `specs/<YYYY-MM>/feedback/<YYYYMMDD>-<slug>.md`.
   Compare the sets of open IDs. Keep earlier evidence accessible by ID or source revision.
3. Run `devkit docs refs <ID> --direction in` and scan live anchors across namespaces for IDs and aliases.
   When retiring a proposal, remove its entry from the owning milestone in this change.
   For each live incoming `depends_on` obtain the user's disposition and retarget to the required successor set
   in this change. Remove an edge only on explicit waiver, also in a plain edit; correcting a malformed reference is
   no removal. Keep the owner if any edit exceeds authority.
   Compare resolved outgoing targets before and after pickup or return, including blocked edges.
4. Repair live references and relative links both into and out of every moved file from their old resolved targets.
   Check files, fragments and unique IDs in the candidate. Reject dangling targets and cycles.
   Leave completed and returned snapshots byte-identical except live feedback and an approved repair.

### Pause, return or finish

1. To pause, retain the workspace and task and set `status: paused`. Resume as `active` only after matching the
   original task, project, source and assignments, and the checkpoint if one survives, even when the project default changed.
   Leave the request text in the pickup evidence unchanged, apart from repaired references.
   Record a change of scope that the user decides in the workspace.
2. On explicit return set `status: returned` and create one fresh queued proposal for
   the remaining scope. Record `returned_to` with its full proposal ID in pickup evidence (or standalone notes)
   and `returned_from` with the attempt's full spec ID on the new proposal.
   Keep that backlink on pickup. Link choices, evidence and ordering exception.
   Carry namespace, outgoing prerequisites and priority. Recover still-valid milestone placement from the roadmap
   at the pickup source commit and add the successor ID to the milestone's `proposals` list in the same change.
   Redirect live edges and feedback. Keep the attempt as history. Later pickup starts a new task.
3. Retain the verified result and evidence in the workspace and set `status: completed`.
   For transferred work add nonblank `outcome` and `verification` to `pickup.yaml`.
   Open the verification file relative to the dated bundle, for example `checks/import.md`.
   Verify its inputs, source and observed result independently of the checkpoint. If missing or inconclusive,
   preserve the unfinished state and keep dependents blocked.
4. Never reopen a returned or completed attempt. If its outcome proves wrong later, do the follow-up as new work
   that links it.
5. Taken Adaptive work stops only by pause, completion, return or drop. A deferral without a return is a pause.
   When the user drops it, set `status: returned`, record the reason and publish no successor.
   Before a split or a replacement, return or drop it. Before doing it as a session, drop it.
6. For authorized drop, split or replacement of an untaken request record decision, reason, original ID
   and successor IDs in the commit. Move materials and feedback and settle live edges before deletion.
7. At milestone review compare agreed scope and exit condition to verified outcomes, including former members.
   Handoff, removal and empty membership prove no delivery. Keep unresolved work open.
   Require the user's confirmations of decomposition and direct proposal work for the same close candidate.
   Reset both to pending on a scope change, preserve them on mechanical moves and recheck changed evidence before close.
