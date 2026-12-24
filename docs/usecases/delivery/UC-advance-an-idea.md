---
id: UC-advance-an-idea
aliases:
  - UC-incubate-an-idea
title: Advance an idea and leave resumable current context
summary: "The Host starts an adaptive task under either project default and keeps its choice through retries and handoffs. It uses representative checks to identify the strongest verified result and traces choices that depend on a challenged premise."
area: delivery
primary_actor: AI coding agent
supporting_actors: [Product owner, Kernel and extension roles]
status: active
capabilities:
  - CAP-DLV-backlog-and-milestones
  - CAP-DLV-proposal-handoff
  - CAP-DLV-adaptive-development
  - CAP-HARN-agent-guidance
entrypoints:
  - packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/adaptive-dev/SKILL.md
  - packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/steer/SKILL.md
  - packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/adaptive-dev/references/
  - packages/devkit-development/src/devkit_adaptive/features/extensions/
  - packages/devkit-development/src/devkit_adaptive/features/boundary/
  - packages/devkit-development/src/devkit_adaptive/features/context/
---

# [UC-advance-an-idea] Advance an idea and leave resumable current context

## 1. Goal

- **Goal**: achieve the requested result and show the product owner what representative usage confirms.
- **Scope**: a specific action with its usual checks or a delegated outcome spanning attempts and sessions.
- **Trigger**: the product owner invokes adaptive-development work or asks the agent to resume an idea.
- **Preconditions**: the `development` bundle and the repository's ordinary execution environment are available.

## 2. Main Success Scenario

1. The agent identifies the request the product owner wants to start or continue (`CAP-DLV-adaptive-development`, `CAP-HARN-agent-guidance`).
2. The Host obtains the adaptive task choice for that request and retains its origin (`CAP-DLV-adaptive-development`).
3. The Host checks current facts against the working source and follows the applicable extension routes (`CAP-DLV-adaptive-development`, `CAP-DLV-adaptive-kernel`).
4. The agent chooses a check that represents the request and identifies the next action from missing evidence (`CAP-DLV-adaptive-development`).
5. The agent acts within the agreed goal, authority and resource limits, delegating useful separable work (`CAP-DLV-adaptive-development`).
6. The agent verifies the retained version through representative use against the constraints and applicable project checks (`CAP-DLV-adaptive-development`).
7. The agent retains current facts at applicable checkpoints and reports how the verified result compares with the original request (`CAP-DLV-adaptive-development`).

## 3. Extensions

- **1q.** The user defers cancellation support. The Host records the request, rationale and reconsideration condition in the neutral backlog. Later discovery and authorized pickup publish the workspace before step 3 (`CAP-DLV-backlog-and-milestones`).
- **2q.** An immediate experiment can continue at step 3 with neither proposal nor workspace.
- **3q.** For paused work the Host verifies original task evidence and linked choices. Broken links leave the prior facts in place. Explicit return publishes one new request and preserves the attempt (`CAP-DLV-proposal-handoff`).
- **7q.** For transferred work the Host records outcome and verification before marking completion. Inconclusive evidence leaves the workspace unfinished (`CAP-DLV-adaptive-development`).

- **2a.** If the request follows SDD, the Host stops adaptive work and points to SDD or a separate request. If attribution fails, the Host stops until it can recover the original evidence. Every refusal preserves file contents, including configuration and current context, and leaves the Git index, refs and history unchanged.
- **2b.** If policy inspection fails, the Host reports the error and configuration action before task errors. An invalid approach produces `DEVELOPMENT_CONFIG_INVALID` and a forbidden local override produces `CONFIG_LOCAL_KEY_FORBIDDEN`. Work stops.
- **3a.** On resume the Host restores the matched task’s mode and constraints before redispatch. It checks context and boundaries (`CAP-DLV-adaptive-kernel`) against actual worktrees and landing state. It leaves unrelated or unattributed assignments untouched, verifies interrupted results and rechecks evidence affected by changes to source, inputs or limits. It verifies retained links against current sources before relying on them. It recovers missing facts from implementation and run instructions before step 4.
- **3b.** A retained research material exists: the agent reads it by the `MAT-<slug>` ID the user supplies or the current context links, never starting or suggesting a research entry; resumes at step 4.
- **3c.** In-progress batch sequence: the Host resumes from the In flight sequence pointer and Git, confirms from Git whether the batch the record describes landed, takes carried open issues from "Open questions and limitations", uses a surviving scratchpad only as a hint and replans the remaining batches when either disagrees (`CAP-DLV-adaptive-development`); resumes at step 4.
- **4a.** If a consequential decision still needs the product owner after checking project evidence, the Host asks the smallest distinguishing question with a recommendation when supported. It continues independent work at step 5 or reports the dependency at step 7 if no such work remains.
- **4b.** For an informal idea, the Host keeps the plan. For `/steer`, it verifies the active adaptive task and input before applying the control (`CAP-DLV-adaptive-development#steering-scope`). Invalid input leaves work unchanged. A stop routes directly to 7b.
- **4c.** If no answer to a probe would change the next action, the Host skips it and continues independent work. It revisits the choice when new evidence changes the decision. On request or when evidence challenges a premise, the Host reports which choices depend on it and how far the evidence reaches (`CAP-DLV-adaptive-development#dependent-choices`). It continues authorized work at step 5 or reports at step 7 when review alone was requested.
- **5a.** If the goal, constraints or authority must change for an action, the Host holds that action for explicit direction. It returns to step 4 for independent work or proceeds to step 7 when blocked.
- **5b.** The Host validates continuation in the assignment checkout and passes the original task, project and goal. The agent delegates a separable question or usage or implementation scope with source/base identity, absolute ownership, permitted actions/Git, checks, stop condition and return fields, records its boundary with `uv run devkit adaptive boundary snapshot` before dispatch, runs the task tier on the return, checks actual paths and evidence and folds it into current choices; resumes at step 6.
- **5b5.** Shared interface: if delegated deliverables depend on an unsettled interface, the coordinator assigns its owner and resolves it before concurrent dependent writes or sequences them. It supplies the agreed identity to dependent assignments and reassesses them if it changes. An interface that outlives its assignment is first recorded as a planned capability rule or in a `status: planned` document; that rule or document ID and source identity then identify it; resumes at step 5.
- **5b1.** A role needs another task's output: the role addresses no other role and returns `needs_input` to the Host, which dispatches or sequences the dependency and re-dispatches the role. No role delegates except a lead under 5b7; resumes at step 5.
- **5b3.** Concurrent writers that the Host starts: the Host runs writers with disjoint scopes together in one worktree, each with its own boundary record and no commit authority, and may add another while they run. Once all have stopped it audits every task, runs shared generators and commits the combined result (`CAP-DLV-adaptive-development#shared-worktree-safety`). Where sharing would disturb the work, the Host arranges a separate worktree through `uv run devkit worktree start|status|finish`, or through the project's documented Git procedure where that lifecycle cannot be used; resumes at step 6.
- **5b4.** Incompatible overlay or unavailable registered invocation: the Host reports the gap, rejects expanded permissions and selects compatible direct execution or explicitly labelled emulation; resumes at step 5.
- **5b6.** Governing documents: before partitioning a multi-writer build, the coordinator finds the documents that govern the goal and names them in each assignment by ID or absolute path, or `none`. An assignee treats them as constraints and returns a conflict to the Host instead of resolving it; resumes at step 5.
- **5b7.** The user asks for leads, as in `with lead`: the Host starts one `lead` for each independent task, together where their write scopes are disjoint and in sequence where they overlap. Each lead dispatches subagents for the parts of its task, writers with disjoint paths together in its worktree, and returns one result to the Host, which checks it as one writer (`CAP-DLV-adaptive-development#leads-on-request`). If a task has no parts worth separate subagents, or a subagent cannot start another, the Host says so in one line and uses a direct role; resumes at step 6.
- **5c.** Failed or out-of-scope role result: `uv run devkit adaptive boundary audit` exits with `ADAPTIVE_BOUNDARY_VIOLATION` or a task-tier check fails; the agent reports actual partial state, rejects the return as completion evidence and returns the task for bounded repair under a new boundary snapshot; resumes at step 4 without discarding another actor's work.
- **5d.** Goal too large for one batch: the Host decomposes it into dependency-ordered batches and success outcomes, records the sequence pointer in In flight, plans and lands each batch through the batch tier, carries settled interfaces and open issues into the remaining plan, and has the last batch's reviewer check each outcome against the combined tree; working notes stay in an ignored scratchpad that no command reads (`CAP-DLV-adaptive-development`); resumes at step 6 per batch and at step 7 after the last.
- **5e.** When the method is uncertain, the Host seeks upstream evidence within authority. If observation cannot settle the choice, it tests a local prediction. For one trial, the Host compares the change directly against the verified baseline on the same workload and conditions without a separate trial reviewer. At the trial bound it ends that test and keeps the strongest verified result. It returns to step 4 for a distinct useful investigation within limits or proceeds to step 6.
- **5f.** When competing trials can change the choice within the available effort, the Host sets common inputs and reserves verification capacity. It checks and preserves every writing return, then has a fresh reviewer reproduce the baseline and finalists before choosing a result, even if only one finalist remains. Only the verified selection proceeds to step 6 (`CAP-DLV-adaptive-development#independent-comparison`).
- **5f1.** For overlapping scopes, or trials whose edits would change each other's results without a separate worktree, the Host runs writers in sequence from the same verified state. If the first candidate wins after release, the Host checks a fresh application against the artifact and renews independent verification before step 6 (`CAP-DLV-adaptive-development#reapplied-winner`).
- **5f2.** If no candidate qualifies, the Host preserves the last verified result and identifies the missing evidence. It returns to step 4 for useful authorized work or reports the gap at step 7.
- **5g.** During convergence the Host freezes new experiments and unstarted batches, preserves writer returns, applies 5e or 5f to existing results and proceeds to step 6. It reports deferred ideas as notes at step 7.
- **6a.** Failed retained or combined behavior: the Host routes reproducing evidence to the responsible writer for bounded repair, repeats combined checks and reports an unresolved result at the stop condition; resumes at step 6.
- **6a1.** Probe fails before valid product execution: the agent classifies a harness or environment cause only on evidence, otherwise keeps the cause unknown and product behavior unverified; resumes at step 6 after a valid probe is available.
- **6a2.** Identical repair attempts produce no new diagnostic evidence: the agent changes strategy at the applicable bound, or reports an unresolved blocker when the needed next action is unavailable; resumes at step 6 or proceeds to step 7.
- **6b.** Missing verification evidence stays unverified. The agent returns to step 4 for available checks or reports the gap at step 7.
- **6c.** Batch complete: before landing, the Host gives a `documenter` task the batch plan's document targets and uncovered paths, and it updates the current-state documents the subject warrants, describing current state and writing nothing for a discarded experiment; where the result delivers a planned capability rule or a `status: planned` document, it removes the marker or sets the document `active` in that integration, and dropped direction is removed or retired; the batch tier then runs `uv run devkit rules check` on changed documents, any project-defined document checks and `uv run devkit adaptive context check`; an unavailable document check is reported as unverified; resumes at step 6.
- **6d.** If the verified result falls short, the Host revisits invalidated choices and returns to step 4 while useful work remains within actual limits and the active mode. Otherwise it reports the shortfall at step 7.
- **7b.** Failure/interruption: the Host collects or stops children, preserves dirty/unmerged results and active ownership, and records the unfinished task, goal, project, source identity, failed checks, active assignment boundaries and the next recovery action in the In flight section of current context before cleanup; the use case pauses.
- **7d.** If another writer owns the update or current facts could be lost, the Host defers the write until ownership and content agree, then returns to step 7.
- **7a.** Explicit SDD adoption request: the agent explains preparing SDD assets while adaptive development remains active and routes to the separately available baseline procedure; this use case ends without activating SDD.
- **7c.** Retained behavior, structure or choice: from the document targets and uncovered paths `uv run devkit adaptive plan --tier batch --base <batch base>` lists, the Host maps each one in current context to its document ID, or its path where the document has no ID, or marks it `undocumented`, linking rather than copying content; a project that has no document yet records that fact and gets no seeded tree; resumes at step 7.

## 4. Postconditions

- **Success guarantee**: the requested action has passed its applicable checks or representative evidence establishes the delegated outcome. The Host retains source-specific evidence and run instructions and retires the completed ID. An impact review alone leaves work and decisions unchanged. Transferred completions retain the verified result outside the checkpoint. A return leaves a fresh neutral request and the earlier attempt. The next ordinary request follows the project default.
- **Minimal guarantee**: if the goal remains unmet, the Host preserves the best verified result and reports the gap, evidence for stopping and what would allow another attempt. User constraints, unrelated edits and existing SDD history remain intact. The Host neither switches approach implicitly nor counts an unrun check as passed.

## 5. Acceptance Criteria (Given / When / Then)

Rules: approach inspection, inactive entry, unreadable policy, adaptive task continuity, unfinished task evidence and context ownership conflict, refusal preservation, extension use; adaptive next action, outcome evidence, comparable gains, revised measure, goal pursuit, outcome checkpoint and outcome report; bounded evidence; goal-bound iteration;
coordinator-led delegation, hub-only collaboration, leads on request, lead authority, lead writers, lead worktree safety and lead request continuity, role boundaries and assignment brief; task and batch check tiers
and green batch landing; upstream investigation, local prediction, reuse eligibility, trial selection, recoverable result, trial limit, method revision, candidate selection, competing trials, independent comparison, selection fallback and retained result check; truthful verification; the Host-owned current context record; useful alternatives, optional choice links, dependent choices, possible matches, review limits and read-only impact review; voluntary
adoption; batch current-state documents; planned direction documents and upkeep; batch sequences and the Host
scratchpad.

### Scenario 1: Start an adaptive task under SDD

- **Covers**: main success scenario
- **Given**: an SDD project with a feature already in progress.
- **When**: the owner requests `/adaptive-dev Cut test time in half without losing coverage`.
- **Then**: the Host compares the same workload and coverage across attempts without creating an SDD Unit.
  The feature keeps its checks and approvals. The next ordinary request follows SDD.

### Scenario 2: Preserve a live request

- **Covers**: 2a, 2b
- **Given**: a live SDD request before a Unit exists.
- **When**: the owner invokes the adaptive entry to continue it.
- **Then**: the Host stops with guidance to continue in SDD or start separate work.
  If policy is invalid the Host reports that error first. File bytes, including configuration and current context, the Git index and refs stay unchanged.

### Scenario 3: Resume an interrupted experiment

- **Covers**: 3a, 4a, 7d
- **Given**: the Host paused a delegated batch and another commit changed the source and project default.
- **When**: the Host resumes with the original active request.
- **Then**: the Host preserves its task choice, checks actual assignments, repeats affected checks and asks
  only for missing facts. A competing context update waits for agreement. A failed final check keeps
  the same task available for repair even after the last sequence pointer drops.

### Scenario 4: Keep changes inside the settled goal

- **Covers**: 5a
- **Given**: a proposed change to the product goal or constraints.
- **When**: the agent identifies the change.
- **Then**: dependent work waits for product direction; implementation reconstruction inside the unchanged goal needs no SDD records.

### Scenario 5: Reject an out-of-scope return

- **Covers**: 5b, 5c
- **Given** a task boundary recorded with `uv run devkit adaptive boundary snapshot` and a returned task worktree containing a change outside its scope,
- **When** the Host runs `uv run devkit adaptive boundary audit --task <id>`,
- **Then** it exits `1` with `ADAPTIVE_BOUNDARY_VIOLATION` reporting the out-of-scope path, and the task returns for bounded repair under a new snapshot instead of joining the batch.

### Scenario 6: Report verification truthfully

- **Covers**: 6a, 6b
- **Given**: failed intended behavior or an unavailable required check.
- **When**: the agent verifies the action.
- **Then**: it repairs and reruns affected checks where possible, while missing evidence remains an explicit limitation.

### Scenario 7: Keep adoption voluntary

- **Covers**: 7a
- **Given**: an explicit request to adopt SDD after adaptive development.
- **When**: the agent presents the transition doorway.
- **Then**: package/asset preparation is distinguished from baseline readiness and activation; this use case changes no approach.

### Scenario 8: Read retained research by its ID

- **Covers**: 3b
- **Given**: current context links a committed research material by its ID.
- **When**: the agent recovers current facts.
- **Then**: it reads that material as evidence and neither invokes nor suggests a research entry.

### Scenario 9: Isolate writers and check their aggregate

- **Covers**: 5b3, 5b4, 6a, 7b
- **Given**: two separable writing assignments and a shared product constraint.
- **When**: isolated workers pass locally but their combined result fails or work is interrupted.
- **Then**: the Host retains exact source-specific outcomes, routes bounded repair and preserves dirty/unmerged checkpoints; no worker pass substitutes for combined or applicable landed-target verification.

### Scenario 10: Diagnose a failed probe and preserve recovery

- **Covers**: 6a1, 6a2, 7b
- **Given**: a fixture fails twice with the same import error before product execution and no material new evidence.
- **When**: the coordinator assesses the failure and checkpoints before interruption.
- **Then**: product behavior remains unverified, diagnosis changes before an equivalent retry, and useful recovery facts remain available for applicability checks on resume.

### Scenario 11: Resolve a shared interface before concurrent work

- **Covers**: 5b5
- **Given**: two disjoint writing assignments depend on an unsettled API.
- **When**: the coordinator prepares their handoffs.
- **Then**: it assigns the API owner, resolves the interface or sequences the work, and supplies its identity to dependents; an API that outlives the assignments is recorded as a planned capability rule or a `status: planned` document, never as agreed prose in an `active` document.

### Scenario 12: Link a multi-writer build to project documents

- **Covers**: 5b6, 6c, 7c
- **Given**: a project with an architecture document and two writing assignments; one retained behavior has no document.
- **When**: the coordinator partitions the build, integrates the retained results and updates current context.
- **Then**: each assignment names its governing documents, the changed structure is described in the architecture document as current state, the project's document checks run with the combined checks, and current context maps each retained item to a document ID or `undocumented` without a per-change record.

### Scenario 13: Route a role's dependency through the Host

- **Covers**: 5b1
- **Given**: a delegated implementer task that needs an interface another task owns.
- **When**: the implementer reaches the dependency.
- **Then**: it returns `needs_input` to the Host without contacting the other role, and the Host sequences or supplies the interface before re-dispatching it.

### Scenario 14: Run a large goal as a batch sequence

- **Covers**: 5d, 3c
- **Given**: a goal whose later work depends on an interface earlier work settles.
- **When**: the Host runs it as a batch sequence and its context is lost after the first batch lands.
- **Then**: each batch landed green; current context names the sequence base, the batches completed through its `Source:` commit and the remaining batches; the resumed Host confirms the landing from Git and continues with the next batch without the scratchpad; and the last reviewer pass checks each success outcome against the combined tree.

### Resume from current context

- **Covers**: 3a, 7b
- **Given** a current-context record whose In flight section names tasks with boundaries recorded before an interruption,
- **When** the Host resumes and runs `uv run devkit adaptive context check` and `uv run devkit adaptive boundary list`,
- **Then** it treats an `ADAPTIVE_CONTEXT_STALE` record as a hint, cross-checks In flight against the listed boundaries, and audits, re-dispatches or clears each recorded task before new work.

### Scenario 15: Correct a single example

- **Covers**: steps 4–7
- **Given** a typo and an existing example check
- **When** the owner requests just the correction
- **Then** the agent corrects it and completes the usual checks without an interview or additional record.

### Scenario 16: Reject a faster wrong lookup

- **Covers**: 6d
- **Given** a request for easier navigation and two provisional lookups
- **When** a faster first hit misses the heading definition
- **Then** the agent changes strategy, verifies both the heading and a class outside its directory and reports only the improvement demonstrated.

### Scenario 17: Recheck a changed input on resume

- **Covers**: 3a, 4a, 5a, 7b
- **Given** local-only indexing, a pending upload exception and two of five paid runs used
- **When** the Host resumes with a changed lookup input
- **Then** it recovers the verified revision and three remaining runs, checks the input locally and leaves the upload pending.

### Scenario 18: Distinguish partial progress from completion

- **Covers**: 6d, 7b
- **Given** a target of 10 ms, a reduction from 100 to 25 ms and five paid runs used
- **When** only one useful paid trial remains and no free step would help
- **Then** the Host tries it once if six runs are allowed. With a cap of five it preserves the 4× result, reports the 15 ms shortfall and exhausted allowance and leaves a failing final batch unlanded.

### Scenario 19: Explain a revised comparison

- **Covers**: 6b, 6d
- **Given** a measure that misses the original task
- **When** a revised workload has no comparable baseline
- **Then** the agent explains the change, reports the observed behavior and identifies what would allow a comparison without claiming a gain.

### Scenario 20: Choose a method during implementation

| Covers | Given | When | Then |
| --- | --- | --- | --- |
| E1 · 4, 5e, 6 | Correct but slow search | Profiling points to traversal and an upstream test shows a nested exception | Predict and reproduce the local case, reject faster pruning that drops a match and verify a correct alternative via the search command. |
| E2 · 4, 5e | Upstream unavailable or permission unclear | A local comparison is possible | Identify the missing evidence, avoid unauthorized reuse and run the local comparison. |
| E3 · 5e, 6 | Timing ranges overlap or setup costs move outside the timer | The trial reaches its bound | Claim no gain, keep the verified version and take a distinct useful test if affordable. |
| E3b · 5e, 6 | Two correct candidates beat the original baseline but the second is slower than the first | The Host selects the result for use | Run the first candidate and provide instructions that reproduce it. A tie also keeps the first. |
| E4 · 3a, 5e | The nested exception still matters on resume | Source and environment are checked | Skip the disproved approach while conditions hold. Reopen it when a changed implementation addresses the counterexample and repeat the check. |
| E5 · 6b, 6d, 7 | No useful trial fits remaining resources | Usage is blocked or the best result misses the goal | Identify the actual retained version if any, observed result, blocker or gap and evidence needed to continue. |
| E6 · 4–6 | A clear label correction | The intended text and location are known | Apply and verify it directly without a trial or research detour. |
| E7 · 5e, 5g, 6 | A single cache change against a verified build | The owner requests convergence | The Host compares both builds directly under identical conditions without a trial reviewer. Check actual usage and review the combined batch independently. |

### Scenario 21: Choose among competing build changes

| Covers | Given | When | Then |
| --- | --- | --- | --- |
| PE1 · 5b3, 5f | Three independent writers in separate worktrees | A scheduling race corrupts a clean build | Stop before another probe, check and preserve the return, then redirect effort to a cold-cache challenge under a fresh assignment. |
| PE2 · 5f, 6, 6a | A faster build passes scoped checks | Independent reproduction shows a required test missing | Exclude it. Check only the verified selection in the combined tree with a separate review. A combined regression holds landing. |
| PE3 · 5f, 5f2 | The base changes or two candidates are combined | Earlier comparisons no longer apply | Repeat the affected comparison on common inputs. If evaluation is unavailable or all fail, preserve the verified result and report the gap. |
| PE4 · 3a, 5f1, 7b | No isolation and an interrupted dirty edit | Ownership is uncertain | Preserve the work and boundary, reconcile current context against actual edits and reject stale evidence before resuming serially. Wait if the same start cannot be verified. |
| PE4b · 5f1, 6 | Two eligible edits need one path | The first result wins after its checks, preservation and release allowed the second assignment to pass the overlap check | Reapply the first in a fresh task from the verified start. Repeat task checks, match the exact artifact and obtain fresh independent evidence before integration. |
| PE5 · 5, 6 | One known fix | No comparison could change the decision | Apply the fix directly with ordinary task and batch checks. |
| PE6 · 3a, 5f, 5g | Two approaches ran in sequence and one failed | Work resumes in convergence with one finalist | Preserve the competing origin. Require independent reproduction of the baseline and survivor before selection. With no comparable evidence, retain the verified build and report the gap. |

### Scenario 22: Steer work in progress

| Covers | Given | When | Then |
| --- | --- | --- | --- |
| 4b, 4c | Two active writers | The owner mentions caching, then uses `/steer consider caching` | Keep both writers running and assess caching once. Skip a probe that cannot change the choice. |
| 4b, 5a | Independent storage and rendering | The owner corrects the database type and requires local storage | Recheck dependent decisions and keep rendering work moving. |
| 5g, 6d | A verified 65-second run against a 50-second goal | The owner invokes `/steer converge` | Verify the retained scope, report the 15-second gap and leave caching as a note. |
| 3a, 5g | A converging task with a pending batch | A new session restores the task | Keep the batch deferred. Only `/steer resume` permits renewed exploration. |
| 5a, 5g | Only remote storage is available during convergence | The owner requires local storage | Block the incompatible result, defer the redesign and continue independent finishing work. |
| 4b, 7b | A writer has uncommitted changes | The owner invokes `/steer stop` | Halt product work, preserve the changes and ownership, and record recovery without starting integration. |

### Scenario 23: Revisit a duration estimate

| Covers | Given | When | Then |
| --- | --- | --- | --- |
| 4c | In conversation, deferring cancellation and omitting progress explicitly depend on subsecond imports. | With no workspace, the owner asks about minute-long imports. | The Host cites both choices and the estimate, explaining the wait without cancellation or feedback. It limits the report to this conversation. |
| 3a, 4c | Retained notes link those choices to the estimate. Another note is unavailable. | A fresh Host checks the notes against minute-long imports. | It reports the same two choices, labels a toolbar comment as a possible match and names the missing note. CSV selection and the queue stay unchanged. |
| 4c | Only a broken link and an ambiguous label remain in the supplied note. | The owner asks which choices depend on the estimate. | The Host identifies both gaps and reports zero confirmed choices in that note. |

### Scenario 24: Recover an outcome after checkpoint rotation
- **Covers**: 1q, 3q, 7q
- **Given**: the team finds the deferred cancellation request, picks it up and pauses after testing a design
- **When**: the original task resumes, completes and its checkpoint rotates
- **Then**: the workspace still identifies the choice, result and verification file in a fresh checkout

### Scenario 25: Separate immediate experiments from returns
- **Covers**: 2q, 3q
- **Given**: an immediate experiment has no directory and a different queued transfer is paused
- **When**: the user returns only the paused request
- **Then**: one fresh request points to the retained attempt and the experiment needs no queue record

### Scenario 26: Run independent tasks under leads

- **Covers**: 5b7, 3a
- **Given**: a cache experiment and a login fix with disjoint write scopes, and a one-line typo.
- **When**: the owner requests `/adaptive-dev with lead` for all three.
- **Then**: two leads run at the same time, each with one boundary record and in a separate worktree because each commits
  its own steps, and the Host says that the typo goes to a direct role. The cache lead runs two implementers on separate directories together and compares
  their changes with their assigned paths before it commits. The Host receives one result per lead and runs the batch tier, with an
  independent `reviewer` pass, on the combined result.
  After a pause and resume, later independent tasks of the request still get leads.

### Scenario 27: Run disjoint implementers in one worktree

- **Covers**: 5b3
- **Given**: a parser fix in `src/parser/` and an export fix in `src/export/`, with no shared interface.
- **When**: the Host starts both implementers without a request for leads.
- **Then**: both run at the same time in the Host's checkout and neither commits. After both stop, the audit of each
  task lists the other's paths under the other task and reports no finding. The Host commits the combined result after
  both task tiers pass.
- **And**: a third fix that also edits `src/parser/` starts only after the parser fix returns.

### Scenario: One explicit task leaves the project default intact

- **Given** a project with `development:core` and docs selected,
- **When** a developer starts a new `/spec` task under Adaptive or a new `/adaptive-dev` task under SDD,
- **Then** the task follows the explicit entry. A subsequent ordinary request follows the project default.
  Resuming the earlier task still uses its original evidence.
- **Covers**: task choice and continuation under `CAP-DIST-sync-and-transactions`.
