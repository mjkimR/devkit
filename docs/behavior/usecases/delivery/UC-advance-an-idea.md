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
   For a delegated outcome the direction setter reads all active project Steering at the outset before defining
   success, framing options or choosing a first experiment (`CAP-DLV-adaptive-development#adaptive-design-input`).
4. The agent chooses a check that represents the request and identifies the next action from missing evidence (`CAP-DLV-adaptive-development`).
   Before any new or reopened design, including one exposed by a specific action, the designer checks the full
   collection again (`CAP-DLV-adaptive-development#specific-action-design`, `CAP-HARN-agent-guidance#reading-reuse`).
5. The agent acts within the agreed goal, authority and resource limits, alone or with the orchestration it judges best (`CAP-DLV-adaptive-development`).
6. The agent verifies the retained version through representative use against the constraints and applicable project checks (`CAP-DLV-adaptive-development`).
7. The agent retains current facts at applicable checkpoints and reports how the verified result compares with the original request (`CAP-DLV-adaptive-development`).

## 3. Extensions

- **1q.** The user defers cancellation support. The Host records the request, rationale and reconsideration condition in the neutral backlog. Later discovery and authorized pickup publish the workspace before step 3 (`INV-request-ownership`).
- **2q.** An immediate experiment can continue at step 3 with neither proposal nor workspace.
- **3q.** For paused work the Host verifies original task evidence and linked choices. Broken links leave the prior facts in place. Explicit return publishes one new request and preserves the attempt (`INV-request-ownership`).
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
- **5b.** When delegating, the Host picks a pattern and passes each agent the goal, the applicable constraints, the paths a writer may edit and the original task (`CAP-DLV-adaptive-development#host-discretion`, `CAP-DLV-adaptive-development#role-boundaries`). It shares the evidence behind settled choices and identifies what remains open. It may record a writer's scope with `uv run devkit adaptive boundary snapshot`. It checks each return against the actual change and folds it into current choices. Work resumes at step 6.
- **5b5.** Shared interface: if parallel tasks depend on an unsettled interface, the Host settles it first or orders the tasks, and names the agreed version to each. An interface that outlives the work may become a planned rule of a capability or invariant document or a `status: planned` document; resumes at step 5.
- **5b1.** An agent needs another task's output: it returns `needs_input` naming that output, or gets it the way its brief allows, and the Host supplies it or orders the tasks; resumes at step 5.
- **5b3.** Several writers run: they edit different files, together in one worktree or in separate ones as the Host judges. Tasks that share a file run in sequence or in separate worktrees (`CAP-DLV-adaptive-development#one-writer-per-file`). In a shared worktree one agent commits after the others stop (`CAP-DLV-adaptive-development#one-committer-per-shared-worktree`); resumes at step 6.
- **5b4.** Incompatible overlay or unavailable subagent: the Host rejects expanded permissions, does the work another way and says what changed; resumes at step 5.
- **5b6.** Governing documents: before splitting work, the Host finds the documents that govern the goal and names them to each agent they constrain by ID or, for ID-free topics, by absolute path. An agent returns a conflict to the Host instead of resolving it; resumes at step 5.
- **5b7.** Leads: the Host gives a task to a `lead`, which splits it, runs its own subagents and returns one result. When the user asks for leads, as in `with lead`, each independent task gets one and the leads run together (`CAP-DLV-adaptive-development#leads-on-request`); resumes at step 6.
- **5c.** Failed or out-of-scope result: a check fails, or `uv run devkit adaptive boundary audit` exits with `ADAPTIVE_BOUNDARY_VIOLATION`. The Host does not count the return as finished and has it repaired without discarding another agent's work; resumes at step 4.
- **5d.** Goal too large to land in one go: the Host lands it in steps, each in a working state, keeps the sequence pointer in In flight, revises the remaining plan and checks the goal's results on the combined tree at the end (`CAP-DLV-adaptive-development#batch-sequence`); resumes at step 6 per step and at step 7 after the last.
- **5e.** When the method is uncertain, the Host first looks for an applicable upstream answer within its authority unless only local conditions can settle the choice. If the answer settles the choice, the Host applies it and proceeds to step 6. For a local question or a gap in the sources, the Host uses existing observations or the smallest trial that can change its choice. It compares trial results with the verified baseline on the same workload and conditions. At the trial bound it ends that test and keeps the strongest verified result. It returns to step 4 for a distinct useful investigation within limits or proceeds to step 6.
- **5f.** When competing trials can change the choice within the available effort, the Host gives them common inputs, runs them in the arrangement it judges best and checks each finalist on its exact contents, by another agent when the choice matters or is close. Only a verified selection proceeds to step 6 (`CAP-DLV-adaptive-development#competing-trials`).
- **5f1.** Trials edit the same files: they run in separate worktrees or in sequence from the same start. If a dropped trial wins, the Host applies it again and checks the exact result.
- **5f2.** If no candidate qualifies, the Host preserves the last verified result and identifies the missing evidence. It returns to step 4 for useful authorized work or reports the gap at step 7.
- **5g.** During convergence the Host freezes new experiments and unstarted batches, keeps results that may be needed, applies 5e or 5f to existing results and proceeds to step 6. It reports deferred ideas as notes at step 7.
- **6a.** Failed retained or combined behavior: the Host has it repaired with the reproducing evidence, repeats the affected checks and reports an unresolved result at the stop condition; resumes at step 6.
- **6a1.** Probe fails before valid product execution: the agent classifies a harness or environment cause only on evidence, otherwise keeps the cause unknown and product behavior unverified; resumes at step 6 after a valid probe is available.
- **6a2.** Identical repair attempts produce no new diagnostic evidence: the agent changes strategy at the applicable bound, or reports an unresolved blocker when the needed next action is unavailable; resumes at step 6 or proceeds to step 7.
- **6b.** Missing verification evidence stays unverified. The agent returns to step 4 for available checks or reports the gap at step 7.
- **6c.** Work ready to land: the project's required verification passes on the exact content, or the user accepts the failure (`CAP-DLV-adaptive-development#verified-landing`). The Host adds the reviews and checks it judges useful. Where retained behavior, structure or choices changed, it updates the documents that describe them or has a `documenter` do it, removes the marker of a delivered planned rule or sets a delivered planned document `active`, and runs `uv run devkit rules check` on changed documents. An unavailable check is reported as unverified; resumes at step 6.
- **6d.** If the verified result falls short, the Host revisits invalidated choices and returns to step 4 while useful work remains within actual limits and the active mode. Otherwise it reports the shortfall at step 7.
- **7b.** Failure/interruption: the Host collects or stops running agents, preserves dirty/unmerged results and active ownership, and records the unfinished task, goal, project, source identity, failed checks, active assignment boundaries and the next recovery action in the In flight section of current context before cleanup; the use case pauses.
- **7d.** If another writer owns the update or current facts could be lost, the Host defers the write until ownership and content agree, then returns to step 7.
- **7a.** Explicit SDD adoption request: the agent explains preparing SDD assets while adaptive development remains active and routes to the separately available baseline procedure; this use case ends without activating SDD.
- **7c.** Retained behavior, structure or choice: from the document targets and uncovered paths `uv run devkit adaptive plan --tier batch --base <batch base>` lists, the Host maps each one in current context to its document ID, or its path where the document has no ID, or marks it `undocumented`, linking rather than copying content; a project that has no document yet records that fact and gets no seeded tree; resumes at step 7.

## 4. Postconditions

- **Success guarantee**: the requested action has passed its applicable checks or representative evidence establishes the delegated outcome. The Host retains source-specific evidence and run instructions and retires the completed ID. An impact review alone leaves work and decisions unchanged. Transferred completions retain the verified result outside the checkpoint. A return leaves a fresh neutral request and the earlier attempt. The next ordinary request follows the project default.
- **Minimal guarantee**: if the goal remains unmet, the Host preserves the best verified result and reports the gap, evidence for stopping and what would allow another attempt. User constraints, unrelated edits and existing SDD history remain intact. The Host neither switches approach implicitly nor counts an unrun check as passed.

## 5. Acceptance Criteria (Given / When / Then)

Rules: approach inspection, inactive entry, unreadable policy, adaptive task continuity, unfinished task evidence and context ownership conflict, refusal preservation, extension use; adaptive next action, outcome evidence, comparable gains, revised measure, goal pursuit, outcome checkpoint and outcome report; bounded evidence; goal-bound iteration;
Host discretion, one writer per file, one committer per shared worktree, unfinished work kept, role boundaries, leads on request and lead request continuity; verified landing; upstream investigation, local prediction, reuse eligibility, trial selection, recoverable result, method revision, candidate selection, competing trials, selection fallback and retained result check; truthful verification; the Host-owned current context record; useful alternatives, optional choice links, dependent choices, possible matches, review limits and read-only impact review; voluntary
adoption; current-state documents; planned direction documents and upkeep; batch sequences and the Host
scratchpad.

### A designer takes over after the first experiment

- **Covers**: main success scenario, 3a, 5b6
- **Given**: a validated explicit or default Adaptive request to reduce checkout abandonment, a governing
  keyboard topic and an unrelated aspiration for paperless receipts
- **When**: the Host sets provisional success criteria, tries one option and hands off a second design
- **Then**: the Host reads both topics before setting success or selecting the first experiment.
  The fresh designer reads both before framing the second option. Each affected agent receives the absolute
  keyboard topic path and returns conflicts. The aspiration adds no constraint.

### A settled correction resumes

- **Covers**: 3a, 5b6
- **Given**: the same two topics and an agreed typo correction
- **When**: a fresh implementer resumes the correction
- **Then**: the governing topic travels by absolute path and the aspiration stays nonbinding.
  No full read is due unless a design choice opens. Then both topics precede the first alternative.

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
- **Then** it exits `1` with `ADAPTIVE_BOUNDARY_VIOLATION` reporting the out-of-scope path, and the Host has the change repaired before it counts the task as finished.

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

### Scenario 9: Check the combined result of several writers

- **Covers**: 5b3, 5b4, 6a, 7b
- **Given**: two separable writing assignments and a shared product constraint.
- **When**: each worker passes its own checks but their combined result fails or work is interrupted.
- **Then**: the Host retains exact source-specific outcomes, has the defect repaired and preserves dirty/unmerged checkpoints; no worker pass substitutes for combined or applicable landed-target verification.

### Scenario 10: Diagnose a failed probe and preserve recovery

- **Covers**: 6a1, 6a2, 7b
- **Given**: a fixture fails twice with the same import error before product execution and no material new evidence.
- **When**: the coordinator assesses the failure and checkpoints before interruption.
- **Then**: product behavior remains unverified, diagnosis changes before an equivalent retry, and useful recovery facts remain available for applicability checks on resume.

### Scenario 11: Resolve a shared interface before concurrent work

- **Covers**: 5b5
- **Given**: two disjoint writing assignments depend on an unsettled API.
- **When**: the Host prepares them.
- **Then**: it settles the interface first or orders the work, and names the agreed version to both; it never records the unbuilt API as agreed prose in an `active` document.

### Scenario 12: Link a multi-writer build to project documents

- **Covers**: 5b6, 6c, 7c
- **Given**: a project with an architecture document and two writing assignments; one retained behavior has no document.
- **When**: the coordinator partitions the build, integrates the retained results and updates current context.
- **Then**: each assignment names its governing documents, the changed structure is described in the architecture document as current state, the project's document checks run with the combined checks, and current context maps each retained item to a document ID or `undocumented` without a per-change record.

### Scenario 13: Route a role's dependency through the Host

- **Covers**: 5b1
- **Given**: a delegated implementer task that needs an interface another task owns.
- **When**: the implementer reaches the dependency.
- **Then**: with a brief that allows no other contact, it returns `needs_input` naming the interface, and the Host supplies it or orders the tasks.

### Scenario 14: Run a large goal as a batch sequence

- **Covers**: 5d, 3c
- **Given**: a goal whose later work depends on an interface earlier work settles.
- **When**: the Host runs it as a batch sequence and its context is lost after the first batch lands.
- **Then**: each step landed in a working state; current context names the base commit, the finished and remaining steps; the resumed Host confirms the landing from Git and continues without the scratchpad; and at the end the goal's results are checked on the combined tree.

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
| E2 · 4, 5e | Upstream unavailable or permission unclear | Only a local comparison can settle the choice | Identify the missing evidence, avoid unauthorized reuse and run the smallest useful comparison. |
| E2a · 5b, 5d, 5e | An upstream regression test settles which parser option handles quoted fields in the installed version | A second batch needs the same behavior | Pass the test reference and chosen option to the next agent. Apply the fix and verify the result without repeating the search or comparing parsers. |
| E2b · 4, 5e, 6 | The best batch size depends on the local workload | Published measurements use different inputs | Compare the remaining sizes directly on representative local data. Claim a gain only against a comparable baseline. |
| E3 · 5e, 6 | Timing ranges overlap or setup costs move outside the timer | The trial reaches its bound | Claim no gain, keep the verified version and take a distinct useful test if affordable. |
| E3b · 5e, 6 | Two correct candidates beat the original baseline but the second is slower than the first | The Host selects the result for use | Run the first candidate and provide instructions that reproduce it. A tie also keeps the first. |
| E4 · 3a, 5e | The nested exception still matters on resume | Source and environment are checked | Skip the disproved approach while conditions hold. Reopen it when a changed implementation addresses the counterexample and repeat the check. |
| E5 · 6b, 6d, 7 | No useful trial fits remaining resources | Usage is blocked or the best result misses the goal | Identify the actual retained version if any, observed result, blocker or gap and evidence needed to continue. |
| E6 · 4–6 | A clear label correction | The intended text and location are known | Apply and verify it directly without a trial or research detour. |
| E7 · 5e, 5g, 6 | A single cache change against a verified build | The owner requests convergence | The Host compares both builds under identical conditions and checks actual usage. |

### Scenario 21: Choose among competing build changes

| Covers | Given | When | Then |
| --- | --- | --- | --- |
| PE1 · 5b3, 5f | Three independent writers | A scheduling race corrupts a clean build | Stop the trial before another probe, keep what may be needed and redirect the effort to a cold-cache challenge. |
| PE2 · 5f, 6, 6a | A faster build passes scoped checks | Its exact contents skip a required test | Exclude it. Check the selection again in the combined tree. A failure of the required verification holds landing. |
| PE3 · 5f, 5f2 | The base changes or two candidates are combined | Earlier comparisons no longer apply | Repeat the affected comparison on common inputs. If evaluation is unavailable or all fail, preserve the verified result and report the gap. |
| PE4 · 3a, 5f1, 7b | A trial was interrupted with unfinished edits | Ownership is uncertain | Preserve the work, compare current context with the actual edits and recheck stale evidence before continuing. |
| PE4b · 5f1, 6 | Two trials edit the same path | The first result wins after it was dropped | Run the trials in separate worktrees or in sequence. Apply the first result again and check the exact contents before integration. |
| PE5 · 5, 6 | One known fix | No comparison could change the decision | Apply the fix directly with its usual checks. |
| PE6 · 3a, 5f, 5g | Two approaches ran in sequence and one failed | Work resumes in convergence with one finalist | Check the survivor's exact contents against the baseline before selection. Without a passing check, retain the verified build and report the gap. |

### Scenario 22: Steer work in progress

| Covers | Given | When | Then |
| --- | --- | --- | --- |
| 4b, 4c | Two active writers | The owner mentions caching, then uses `/steer consider caching` | Keep both writers running and assess caching once. Skip a probe that cannot change the choice. |
| 4b, 5a | Independent storage and rendering | The owner corrects the database type and requires local storage | Recheck dependent decisions and keep rendering work moving. |
| 5g, 6d | A verified 65-second run against a 50-second goal | The owner invokes `/steer converge` | Verify the retained scope, report the 15-second gap and leave caching as a note. |
| 3a, 5g | A converging task with a pending batch | A new session restores the task | Keep the batch deferred until the user asks to continue exploring, by `/steer resume` or in plain words. |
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
- **Given**: a cache experiment and a login fix that edit different files.
- **When**: the owner requests `/adaptive-dev with lead` for both.
- **Then**: two leads run at the same time and each splits its own task. The cache lead runs two implementers on separate
  directories together. The Host receives one result per lead and checks the combined result.
  After a pause and resume, later independent tasks of the request still get leads.

### Scenario 27: Run disjoint implementers in one worktree

- **Covers**: 5b, 5b3
- **Given**: a parser fix in `src/parser/`, an export fix in `src/export/` and a second parser fix.
- **When**: the Host works on all three without a request for leads.
- **Then**: the parser and export fixes run at the same time in one checkout, and the second parser fix follows the first
  or runs in its own worktree. The Host commits the shared checkout after its writers stop, with only the checks and
  reviews it judged useful beyond the project's required verification.

### Scenario: One explicit task leaves the project default intact

- **Given** a project with `development:core` and docs selected,
- **When** a developer starts a new `/spec` task under Adaptive or a new `/adaptive-dev` task under SDD,
- **Then** the task follows the explicit entry. A subsequent ordinary request follows the project default.
  Resuming the earlier task still uses its original evidence.
- **Covers**: task choice and continuation under `CAP-DIST-sync-and-transactions`.
