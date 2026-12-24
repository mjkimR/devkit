---
id: CAP-DLV-adaptive-development
aliases:
  - CAP-DLV-idea-incubation
title: Adaptive Development
summary: "The opt-in /adaptive-dev entry carries one adaptive request through completion under either project default. The Host coordinates roles and extensions, uses trials to select the strongest verified result, checks batches and keeps resumable context with optional links to the premises of choices."
area: delivery
status: active
usecases:
  - UC-advance-an-idea
  - UC-extend-adaptive-development
entrypoints:
  - packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/adaptive-dev/SKILL.md
  - packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/steer/SKILL.md
  - packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/adaptive-dev/references/
  - packages/devkit-development/src/devkit_spec/bundles/development/bundle/adaptive/roles/
---

# [CAP-DLV-adaptive-development] Adaptive Development

## 1. Summary

The Adaptive part of `devkit-development` is the orchestration kernel of the `adaptive-dev` development
approach. It supplies one orchestration entry, `/adaptive-dev`, with its references (batch sequences for large work among them), six kernel role files (`planner`,
`implementer`, `reviewer`, `documenter`, `clarifier` and `lead`) that the Host names as the role file of the `essential`
bundle's generic subagents, a current-context template and the common routing pointer. The invoking agent, the Host, coordinates
decomposition, delegation, integration and final validation; roles return only to the Host. When the user asks for
leads, each independent task gets a `lead` that delegates its parts one tier further (`ADR-leads-on-request`). A product can remain in
adaptive development; no amount of work implies eventual SDD adoption. Retained results land in the project's
current-state documents, and agreed direction not yet built in planned capability rules or `status: planned`
documents. Explicit research teams are a separate bundle (`CAP-DLV-deep-research`); this bundle neither invokes nor
suggests them and links their retained material by ID.

Domain bundles build on the kernel without editing it: a selected bundle's extension file and the project's
configuration add domain roles, overlays of kernel roles, task and batch checks, named gates, Host-only paths,
document inputs, entry routes and current-context headings. The four `devkit adaptive` command groups (`extensions`,
`plan`, `boundary` and `context`) resolve those extensions, list the checks and document targets of a verification
tier, record and audit each delegated task's boundary and check the current-context record; their behavior is
`CAP-DLV-adaptive-kernel`. The Host still dispatches every role, runs every check and decides every landing.

`ADR-task-approach` governs the choice for one request, including an explicit adaptive task under SDD.
`ADR-adaptive-development-and-research` retains current-context ownership,
linking a research material by its ID, and the approach, entry and context-file names.
`ADR-adaptive-kernel-recast` owns the kernel: the single entry, kernel role files on generic subagents, hub-only
collaboration and the structured current-context record. `ADR-adaptive-extension-points` owns the extension model,
and `ADR-adaptive-check-tiers` owns the task, batch, gate and landing tiers and green batch landing.
`ADR-adaptive-requires-document-system` owns the dependency and document defaults in
`CAP-DLV-adaptive-development#independent-installation`, `CAP-DLV-adaptive-development#governing-documents` and
`CAP-DLV-adaptive-development#batch-current-state-documents`. `ADR-coordinator-led-adaptive-delegation` owns active
delegation without a fixed team; `ADR-worktree-isolated-parallel-workers` owns aggregate verification,
`ADR-adaptive-shared-worktree` owns the worktrees of the Host's writers, and
`ADR-lead-shared-worktree` owns the worktree a lead shares with its subagents.

The Host finishes a requested action with its usual checks. For a delegated outcome it assesses representative
usage across attempts and reports what remains unmet (`ADR-adaptive-goal-completion`).
When the method is uncertain, it tests local predictions and protects the strongest verified result
(`ADR-adaptive-trial-evidence`).

`ADR-adaptive-steering` explains the explicit controls for an active task.
`ADR-paired-development-installation` owns distribution and asset placement.

## 2. Scope and Boundary

- **In-Scope**: adaptive task intake and continuity, bounded actions, delegated outcomes, adaptive clarification, bounded research/experiments, representative implementation and actual
  usage, delegation to kernel and extension roles with hub-only returns, extension resolution and use at entry,
  tiered verification (task, batch, gate and landing), dependency-ordered batch sequences for work too large for one
  batch, with a Host scratchpad no command reads, mutable current facts and resume; linkage of delegated tasks
  and retained results to the project's current-state documents, and of shared interfaces and agreed direction to
  planned capability rules or `status: planned` documents.
- **Out-of-Scope**: the `devkit adaptive` commands and the extension contract (`CAP-DLV-adaptive-kernel`), the generic
  subagents the kernel roles run on (`CAP-DIST-essential-bundle`), explicit research teams and their retained materials
  (`CAP-DLV-deep-research`), shared policy and task resolution (`CAP-DLV-project-policy`, `CAP-DIST-sync-and-transactions`), generic projection and bundle role
  files (`CAP-DIST-agent-projections`), document formats (`CAP-DOCS-document-model`), project build/test tools and
  the separate baseline readiness/activation procedure (`CAP-DLV-sdd-baseline-adoption`); project-owned bundle
  packaging and installation (`CAP-DIST-in-repo-bundles`) and asset kinds and validation (`CAP-DIST-manifest-spec`).
- **Scope Excluded**: a runtime scheduler, agent bus, peer-to-peer role messaging, mandatory role sequence, model
  routing, fixed management hierarchy, automatic approach switching, automatic implementation/publication,
  per-change SDD artifacts, a sequence ledger, journal or command and reconstructed experiment history; a document tree seeded for a project that has no
  document.

## 3. Business Rules and Policies

1. **Kernel selection**: WHERE `development:core` or `development:all` is selected, sync MUST deploy the `steer` control skill and the `adaptive-dev` entry skill with
   its references, the `planner`, `implementer`, `reviewer`, `documenter`, `clarifier` and `lead` role files at
   `.devkit/managed/development/adaptive/roles/<role>.md`, the current-context template, both SDD and Adaptive entries
   and one routing pointer. The Adaptive component contributes no native subagent.
   For a checkpoint the Host MUST use the path selected for `development:current-context-template`
   by `devkit status --bundles`, including a local override. A missing selection stops the update.
   Test: `packages/devkit-development/tests/integration/bundles/test_adaptive_dev.py`.
2. **Independent installation**: The optional devkit-development distribution MUST mount both command groups
   and retain the SDD providers. It pins devkit-docs and devkit-agt exactly. Both dependencies remain usable independently.
   Test: `packages/devkit-development/tests/e2e/bundles/adaptive_dev/test_installed_consumer.py`.
3. **Approach inspection**: WHEN starting a request, the Host MUST use the common task result before product actions,
   supplying `/adaptive-dev` for explicit adaptive intake under either default and omitting the selector for ordinary intake.
   Test: `packages/devkit-development/tests/e2e/bundles/adaptive_dev/test_installed_consumer.py`.
4. **Inactive entry**: IF the task is SDD or cannot be attributed to live adaptive work, THEN the Host MUST stop
   before product or context changes and direct the user to the matching workflow, original evidence or separate work.
5. **Unreadable policy**: IF policy inspection fails, THEN the coordinator MUST report the actual error and next
   configuration action without performing product work.
6. **Extension use**: WHEN the entry starts product work, the coordinator MUST resolve the extensions with
   `devkit adaptive extensions show`, read every `entry.read` document and follow each `entry.routes` entry whose
   condition the work meets.
7. **Adaptive clarification**: WHEN an action needs clarification, the Host MUST limit questions to consequential
   decisions only the user can make after checking known answers and available project evidence.
8. **Bounded evidence**: WHEN research or an experiment informs work, the coordinator MUST distinguish observations,
   assumptions, limitations and the decision informed; an experiment names its write boundary and stop condition.
9. **Representative implementation**: WHEN implementation is retained, the coordinator MUST provide executable run
   and verification instructions for its representative flow.
10. **Truthful verification**: WHEN reporting a check, the coordinator MUST identify actual source/artifact-specific
    execution and limitations; skipped, unavailable or inconclusive evidence remains unverified. Worker, aggregate
    and applicable landed-target results MUST identify their actual checked SHAs/artifacts, commands and outcomes.
11. **Iteration scope**: WHILE the product goal and constraints hold, the coordinator MAY reconstruct retained code,
    tests and documents without per-change SDD Units, approvals, envelopes or immutable experiment history.
12. **Changed direction**: IF the goal or constraints change, THEN the coordinator MUST obtain user direction before
    dependent work.
13. **Coordinator-led delegation**: WHERE useful work is separable, the coordinator SHOULD delegate research,
    implementation and verification under the `essential` bundle's orchestration stance document
    `.devkit/managed/essential/orchestration.md` (`CAP-DIST-essential-bundle#subagents-preset`), while retaining
    decomposition, coordination, integration and final validation; no action requires all roles or a fixed team
    count.
14. **Hub-only collaboration**: WHEN the coordinator delegates, each role MUST return only to the Host and MUST NOT
    delegate or address another role; a role that needs another task's output returns `needs_input`. Only a `lead`
    delegates, and the subagents it starts return only to it.
15. **Role boundaries**: WHEN a role is invoked, the coordinator MUST supply one goal, absolute boundaries,
    source/base identity, governing documents by ID or absolute path or `none`, permitted actions and Git operations,
    checks, stop condition and expected output before verifying the actual return. Child authority MUST narrow the
    parent assignment. The role reports native/emulated availability truthfully.
16. **Assignment brief**: WHEN delegating a writing task, the coordinator MUST name one owner, its literal write
    scope, commit authority, dependency or none, the task-tier checks, completion evidence and the expected
    integration, MUST record them with `devkit adaptive boundary snapshot` before dispatch, and MUST clear the record
    with `devkit adaptive boundary clear` when the task joins the batch or is dropped.
17. **Shared interface**: WHEN concurrent writers depend on an unsettled shared interface, the coordinator MUST
    assign its ownership and resolve it before dependent concurrent writes, or sequence those writers.
18. **Interface identity**: WHEN an assignment depends on a shared interface, the coordinator MUST provide the
    agreed interface and its source or artifact identity; a missing version requires explicit input or deferral, and
    a changed interface requires reassessing dependent assignments before accepting their results. An interface that
    outlives its assignment MUST first be recorded as a planned capability rule or in a `status: planned` document;
    that rule or document ID plus source identity then identify it, while a short-lived interface stays in the
    assignment.
19. **Kernel roles**: WHERE a kernel role is used, the Host MUST name its kernel role file as the role file of the
    `essential` bundle generic subagent the kernel-role table names and list in the brief every extension overlay that
    extends it, which the child reads after the kernel role file; no overlay expands tool, write or Git authority
    beyond the assignment.
20. **Current context record**: WHEN a batch is complete (before it lands), work pauses or a failure checkpoint is
    taken, the Host MUST update `.devkit/adaptive-dev.md` with the kernel and extension headings and a `Source:` line
    naming the last work commit it describes; its In flight section MUST retain source identity, dirty or unmerged
    results, active ownership and the next recovery action. Roles return evidence or drafts and never edit it.
21. **Context preservation**: WHEN sync, removal or re-selection runs, sync MUST preserve existing project-owned
    context and product notes. Tests: devkit-development integration and installed-consumer tests.
22. **Voluntary adoption**: WHEN the user explicitly requests SDD adoption, the coordinator MUST leave activation to
    the separately available baseline procedure while explaining preparation with adaptive development still active.
23. **Useful alternatives**: WHEN research choices affect resume, current facts SHOULD link retained notes, surviving
    alternatives and conditions that would reopen a choice, and link a retained research material by its `MAT-<slug>`
    ID rather than copy it.
24. **One name**: Documents MUST call the approach "adaptive development"; the bundle MUST use `development`. Approach, entry skill and context-file identifiers MUST use
    `adaptive-dev`; the command group is `devkit adaptive`.  Tests: `packages/devkit-development/tests/integration/bundles/test_adaptive_dev.py` and
    `packages/devkit-dist/tests/integration/features/project/test_development.py`.
25. **Kernel text boundary**: Kernel assets MUST name no domain bundle; a domain bundle customizes adaptive
    development only through its extension file and its own assets. Test:
    `packages/devkit-development/tests/integration/bundles/test_adaptive_dev_kernel.py`.
26. **Writer isolation**: The Host decides the worktrees of concurrent writers and SHOULD arrange a separate one where
    sharing would disturb the work, such as a lead that commits its own steps or trials whose edits would change each
    other's results. Actual changed paths MUST be checked before integration; only the Host integrates into the final
    target.
27. **Task check tier**: WHEN a writing task returns, the Host MUST run `devkit adaptive boundary audit`, every
    task-tier check `devkit adaptive plan --tier task --task <id>` lists for the task's changed paths and
    `devkit rules check` on its changed documents before the task joins the batch; a failing task returns for bounded
    repair.
28. **Batch check tier**: WHEN a batch is complete, the Host MUST run on the combined tree, before landing and in this
    order, the project's complete verification and every batch-tier check
    `devkit adaptive plan --tier batch --base <batch base>` lists, one independent `reviewer` pass over the combined
    diff, the batch document step (`CAP-DLV-adaptive-development#batch-current-state-documents`), the current-context
    update (`CAP-DLV-adaptive-development#current-context-record`), and then `devkit rules check` on changed
    documents, any project-defined document checks and `devkit adaptive context check`.
29. **Green batch landing**: IF a batch-tier check fails, THEN the Host MUST NOT land the batch until a bounded repair
    task scoped to the failure, under a new boundary snapshot, passes a rerun of the batch tier from its first step
    (or, for a repair confined to documents or the current-context record, of the document checks and
    `devkit adaptive context check`), unless the failure also reproduces on the batch base and the user authorizes
    landing with it recorded under "Open questions and limitations".
30. **Named gates**: WHERE an extension declares a gate, the Host MUST run it only when a route or its own judgment
    calls it, never per task.
31. **Batch recovery**: On failure or interruption, the Host MUST stop or collect running roles before releasing
    ownership and preserve active, dirty or unmerged worktrees until their results are retained or removal has
    separate authority; failed batch checks follow `CAP-DLV-adaptive-development#green-batch-landing`.
32. **Risk-based probes**: WHEN verifying a change, the coordinator MUST choose normal, relevant failure and integration probes from the changed behavior and consequence of failure and retain the expected signal, actual interaction, source identity, outcome and limitation.
33. **Probe classification**: IF a probe fails before valid product execution, THEN the coordinator MUST classify a harness or environment failure only on evidence and otherwise retain an unknown cause; product behavior remains unverified until a valid product probe passes.
34. **No-progress diagnosis**: IF no assignment repair bound is supplied and two consecutive attempts produce the same symptom without material new diagnostic evidence, THEN the coordinator MUST change strategy before another equivalent attempt. Material evidence changes or tests a causal hypothesis, isolates a dependency or identifies a distinct failure. The trigger does not cap authorized work or establish completion.
35. **Useful recovery facts**: WHEN a failed approach affects the next action, the Host MUST retain its reason, source identity, owner, surviving hypothesis, retry condition and next recovery action; on resume the coordinator rechecks applicability.
36. **Governing documents**: WHEN the coordinator partitions a multi-writer
    build, it MUST find the documents that govern the goal and name them in each assignment by ID, by absolute path
    where a document has no ID, or as `none`; an assignee treats them as constraints and returns a conflict with one
    to the Host instead of resolving it (`UC-advance-an-idea` 5b6). Test: `packages/devkit-development/tests/integration/bundles/test_adaptive_dev_documents.py`.
37. **Batch current-state documents**: WHEN a batch is complete, before it lands, the Host MUST give a `documenter`
    task every document target and uncovered path `devkit adaptive plan --tier batch --base <batch base>` lists, have
    it update the current-state documents the subject warrants, describing current state, linking rather than copying
    content and writing nothing for a discarded experiment, and map each retained behavior, structure or choice in
    current context to its document ID, to its path where the document has no ID, or to `undocumented`
    (`UC-advance-an-idea` 6c, 7c); a document check that could not run is reported as unverified. IF the project has
    no document yet, THEN the Host MUST record that fact in current context, MUST NOT seed a document tree and writes
    the first document only where a retained subject warrants one, in the document system's kinds. Document work adds
    no per-change record, SDD Unit, approval or envelope. Test:
    `packages/devkit-development/tests/integration/bundles/test_adaptive_dev_documents.py`.

    The Host MUST assess warranted DOMAIN, DESIGN and OPS responsibilities against the described source identity:
    affected IDs/statements, sole owner, maintenance action and source/detail/artifact verification, or a bounded
    unaffected reason. It consumes shared core policy (`CAP-DOCS-document-model`, `CAP-DOCS-documentation-ownership`).
    Composed rename/root moves, splits, reclassification and retirement preserve canonical/artifact ownership,
    actual ordinary link destinations and existing source/action authority. Source changes invalidate affected
    evidence; missing required coverage remains `undocumented`. Tests: `packages/devkit-development/tests/e2e/bundles/adaptive_dev/test_formal_document_lifecycle_scenarios.py`.
38. **Planned direction documents**: WHERE the coordinator records agreed direction before the code that delivers it
    is retained, it MAY write a `status: planned` document or a planned capability rule without an SDD proposal or
    spec, and the documenter MUST NOT report that document or rule as a defect; an unmarked statement of unimplemented
    behavior in an `active` document remains a defect, which the Host's comparison with the implementation finds
    because no check detects it. Test:
    `packages/devkit-development/tests/integration/bundles/test_adaptive_dev_documents.py`.
39. **Planned direction upkeep**: WHEN the Host integrates a retained result that delivers a planned capability rule
    or a `status: planned` document, it MUST remove the rule's marker or set the document `active` in that
    integration, and WHEN the direction is dropped, it MUST remove the planned rule or delete or retire the planned
    document, retiring it by the docs bundle's retirement procedure (`CAP-DOCS-document-model#archive-placement`). Test: `packages/devkit-development/tests/integration/bundles/test_adaptive_dev_documents.py`.
40. **Batch sequence**: WHERE the Host judges, from whether later work depends on what earlier work settles and
    whether the writers or diff exceed what one batch tier integrates and reviews well, that a goal does not fit one
    batch, the Host SHOULD run the goal as a batch sequence: it decomposes the goal
    into dependency-ordered batches and the goal's success outcomes, plans each batch before dispatching its tasks, and
    lands each batch through `CAP-DLV-adaptive-development#batch-check-tier` and
    `CAP-DLV-adaptive-development#green-batch-landing` before it plans the next; work that fits one batch runs as one
    batch. Test: `packages/devkit-development/tests/integration/bundles/test_adaptive_dev_kernel.py`.
41. **Sequence handoff**: WHEN a batch of a batch sequence lands, the Host MUST carry the interfaces it settled and the
    open issues it left into the plan of the remaining batches and revise that plan where it no longer holds; an
    interface that outlives its batch follows `CAP-DLV-adaptive-development#interface-identity`, and an open issue that
    outlives its batch goes to the "Open questions and limitations" section in that batch's current-context update. Test:
    `packages/devkit-development/tests/integration/bundles/test_adaptive_dev_kernel.py`.
42. **Whole-sequence review**: WHEN the last batch of a batch sequence is complete, its batch-tier `reviewer` pass MUST
    check each success outcome of the decomposition against the combined tree, using the diff from the sequence base
    for orientation and leaving changes the sequence did not make out of scope; an unmet outcome follows
    `CAP-DLV-adaptive-development#green-batch-landing`, or `CAP-DLV-adaptive-development#changed-direction` when
    meeting it needs a goal change. Test: `packages/devkit-development/tests/integration/bundles/test_adaptive_dev_kernel.py`.
43. **Sequence pointer**: WHILE a batch sequence is in progress, the Host MUST keep one entry in the current-context
    In flight section with the sequence goal (including its checkable success outcomes), its base commit, the batches
    completed through the record's `Source:` commit, the remaining batches and the next batch, rewritten in place at each current-context update; the last
    batch's update states that the sequence ends with that landing and drops the entry, and any failure checkpoint or
    pause taken before that landing succeeds restores it, so that after task attribution sequence progress needs only the current-context record and Git, which confirms
    whether the recorded batch landed. Test: `packages/devkit-development/tests/integration/bundles/test_adaptive_dev_kernel.py`.
44. **Host scratchpad**: WHERE the Host keeps working notes for a batch sequence, it MUST keep them in one directory
    under `.devkit/transient/adaptive/` that Git confirms ignored before the first write, and MUST NOT commit or
    automatically delete them; the user removes the directory. Test: `packages/devkit-development/tests/integration/bundles/test_adaptive_dev_kernel.py`.
45. **Scratchpad non-authority**: The Host scratchpad MUST stay free-form and unread by any command; the Host MUST NOT
    pass it to a role as authority or rely on it for resume, and a scratchpad that disagrees with current context or
    Git yields to them. Test: `packages/devkit-development/tests/integration/bundles/test_adaptive_dev_kernel.py`.
46. **Outcome evidence**: WHEN the user delegates an outcome, the Host MUST assess the original request and
    constraints through representative usage, labelling inferred criteria provisional.
47. **Comparable gains**: WHEN claiming improvement, the Host MUST show a gain beyond measurement variation
    against a comparable baseline under the same representative workload and conditions, preserving required
    behavior and accounting for skipped required work and displaced costs.
48. **Revised measure**: WHEN revising a success measure, the Host MUST explain the revision and its effect on
    comparison with the original target.
49. **Goal pursuit**: WHILE an outcome remains unmet and an action authorized under the active mode within actual limits can close a gap
    or resolve a blocking uncertainty, the Host MUST continue with such an action independent of any pending decision.
50. **Outcome checkpoint**: WHEN updating current context for an unfinished outcome, the Host MUST preserve
    the best verified result or lack of one, remaining limits and dependencies needed for the next action.
51. **Outcome report**: WHEN reporting a delegated outcome, the Host MUST compare observed results with the
    request, identifying remaining gaps, evidence for stopping and conditions for another attempt.
52. **Upstream investigation**: WHEN uncertainty could change the implementation method, the Host SHOULD seek
    relevant open-source implementations, tests or issues within its authority using public search terms.
53. **Local prediction**: WHEN applying upstream evidence, the Host SHOULD derive a locally testable prediction
    from the mechanism, its source revision and differences in operating conditions.
54. **Reuse eligibility**: WHEN selecting third-party code or a dependency, the Host MUST exclude reuse until
    it has checked provenance, applicable licence obligations, compatibility and maintenance costs, confirmed
    authorization for the intended use and verified that the benefit justifies the cost.
55. **Trial selection**: WHEN observation alone cannot settle a choice, the Host SHOULD choose the cheapest
    authorized trial whose outcome could change the next action.
56. **Recoverable result**: WHEN a trial could disturb a verified result, the Host MUST preserve a recoverable
    version of the strongest verified result before starting the trial.
57. **Trial limit**: WHEN a trial reaches its stop condition, the Host MUST end that trial.
58. **Method revision**: WHEN evidence contradicts an assumption or a working result falls short, the Host SHOULD
    revisit the method through a distinct investigation or trial that could change the choice within remaining
    authority and resources.
59. **Candidate selection**: WHEN choosing a result for use, the Host MUST retain the strongest verified candidate
    under the agreed criteria, keeping the eligible incumbent on a tie or inconclusive comparison.
    For a single trial, the Host compares the candidate directly with the verified baseline under the same
    workload and conditions without a separate trial reviewer. Task checks, representative usage and independent
    batch review still apply.
60. **Retained result check**: WHEN the target is met or no affordable trial could change the choice, the Host MUST
    exercise the retained result through representative use or identify what prevented verification and which part
    of the goal remains unverified.
61. **Competing trials**: WHEN distinct hypotheses could change the choice and independent verification
    fits the available effort, the Host SHOULD start with the smallest trials that can distinguish them.
62. **Common comparison**: WHEN starting competing trials, the Host MUST set one source state,
    representative workload, environment, mandatory checks, selection and tie criteria, per-trial
    effort limits and a reserve for independent evaluation, integration and batch verification.
63. **Trial redirection**: WHEN redirecting trial effort, the Host MUST retain ownership until affected writers
    have stopped or returned and the Host has checked and preserved their results.
64. **Overlapping trials**: WHEN competing writers need the same scope, the Host MUST defer the next writer
    until it has preserved the earlier result with its base, exact contents and task checks, dropped that
    assignment, cleared its boundary and checked the fresh assignment from the same verified start for overlap.
65. **Independent comparison**: WHEN selecting among competing trials, the Host MUST require a non-author
    reviewer to reproduce the baseline and each exact finalist independently on common inputs, including
    actual test coverage, compatibility and a relevant failure case, treating a combination as a distinct candidate.
    This applies even when trials run in sequence, only one finalist survives or the task enters convergence.
66. **Selection fallback**: IF no competing candidate has comparable independent evidence meeting the criteria,
    THEN the Host MUST retain the last verified result and report the gap.
67. **Reapplied winner**: WHEN a dropped assignment wins, the Host MUST verify a fresh application from the
    same start through the task tier, a content match and renewed independent reproduction before integration.
68. **Adaptive task continuity**: WHEN delegating, following up, retrying or resuming, the Host MUST validate the
    original task unchanged in the working checkout through `CAP-DIST-sync-and-transactions#task-continuity` before further work.
69. **Unfinished task evidence**: WHEN checkpointing unfinished work, the Host MUST keep the original task object
    with its project, goal, working source and assignment IDs in In flight through final verification and repair.
70. **Context ownership conflict**: IF ownership conflicts or an update could overwrite another task's facts,
    THEN the Host MUST defer the write until the owners agree on the current contents and intended update.
71. **Refusal preservation**: WHEN refusing adaptive work or a conflicting context update, the Host MUST leave
    file contents (including configuration and current context), the Git index, refs and history unchanged.
72. **Investigation scope**: WHEN opening or extending an investigation, the Host SHOULD identify
   the unmet outcome, the observation that would change its next action and the stopping condition.
73. **Pruning**: IF an investigation cannot change the next choice for an unmet outcome, THEN
   the Host SHOULD set it aside until evidence or constraints change that assessment.
74. **Steering scope**: WHEN the user invokes `/steer`, the Host MUST apply it only to the
   verified active adaptive task under the existing continuation and authority rules.
75. **Incidental suggestions**: WHEN the user offers an idea without a directive or uses
   `/steer note`, the Host MUST keep the current plan unchanged by that suggestion alone.
76. **Requested consideration**: WHEN the user invokes `/steer consider`, the Host SHOULD
   explain the choice at the next relevant decision or in the closing report.
77. **Task constraint**: WHEN the user invokes `/steer require`, the Host MUST apply the
   constraint to affected work for the rest of the task unless the user revises it.
78. **Redirection**: WHEN the user invokes `/steer redirect`, the Host MUST replan only
   work affected by the stated change within the current mode and authority.
79. **Convergence**: WHEN the user invokes `/steer converge`, the Host MUST limit further work
    to safely collecting, selecting, finishing, verifying and reporting results already in hand.
80. **Deferred ideas**: WHILE converging, the Host SHOULD summarize follow-ups as brief notes
    without opening investigations or assigning work for them.
81. **Mode continuity**: WHEN checkpointing an unfinished task, the Host MUST preserve active
    convergence and binding constraints with that task in the existing current context.
82. **Leaving convergence**: WHILE the task remains active, the Host MUST leave convergence
    only on `/steer resume`, preserving constraints and rechecking the next action.
83. **Stop**: WHEN the user invokes `/steer stop`, the Host MUST halt product actions and
    follow interruption recovery without starting a finishing pass.
84. **Investigation priority**: WHEN several investigations could change the next choice,
    the Host SHOULD weigh their evidenced contribution to the remaining gap against the cost
    of distinguishing them while reserving capacity for required verification.
85. **Optional choice links**: The Host MAY link a choice to a specific assumption or earlier decision
    in existing free-form notes or project decisions.
86. **Dependent choices**: WHEN asked for impact or when evidence challenges a premise, the Host MUST
    report every current choice explicitly linked to that premise in the examined sources, citing
    the choice and premise and explaining why to revisit it.
87. **Possible matches**: WHEN reporting impact, the Host MUST distinguish possible prose matches
    and indirect relationships from confirmed direct links.
88. **Review limits**: WHEN reporting impact, even with zero confirmed links, the Host MUST identify
    the sources examined, unresolved references and coverage limits.
89. **Read-only impact review**: The review itself MUST leave decisions, records, work status and
    queues unchanged without starting or reopening work.

Distribution checks enforce file/metadata contracts. Clarification, evidence, optionality, resume and document
linkage are semantic agent contracts; keyword assertions alone do not establish them.

90. **Lightweight workspace**: WHEN Adaptive takes a queued request, the Host MUST use `specs/<YYYY-MM>/<YYYYMMDD>-<slug>/spec.md`. Its required header consists of `id`, `title`, `approach: adaptive-dev` and `status`. The body may be empty or free-form. Immediate work MAY omit both queue and workspace.
91. **Durable outcome**: WHEN completing transferred work, the Host MUST retain the verified outcome and evidence reference independently of the replaceable checkpoint.
92. **Context rotation**: WHEN replacing checkpoint detail with links, the Host MUST verify the destinations first and keep usable facts on failure. Keep recovery, source, extensions and assignments inline for each unfinished task.
93. **Choice retention**: WHEN retaining a consequential choice, the Host SHOULD record source, alternatives, reasons, evidence, assumptions, dependencies, replacement and reopening conditions in the workspace or existing notes. Link project decisions to their durable owners.
94. **Asset-only selection**: Selection MUST preserve the project default, task evidence, lifecycle authority, workspaces, product documents and checkpoint.
95. **Adaptive context**: The Host and roles MUST load the common context and `.devkit/managed/development/context/adaptive-dev.md` once per context before Adaptive work and after context loss. Inspection alone grants no SDD authority.
96. **Legacy identity refusal**: The former `incubation` name MUST NOT be accepted as a bundle (`SELECTION_INVALID`) or approach (`DEVELOPMENT_CONFIG_INVALID`). The kernel MUST NOT read `.devkit/incubation.md` as a fallback.
97. **Loosened checks verified**: WHEN a reviewed diff loosens a check (a raised limit, a new exclusion, a disabled or
    downgraded rule, a suppression, a removed, skipped or weakened test), the `reviewer` MUST verify its reason and name
    the change in its return, and report a loosening whose reason it cannot verify as a finding. Test:
    `packages/devkit-development/tests/integration/bundles/spec/test_loosened_check_guidance.py`.
98. **Leads on request**: WHEN the user asks for leads, as in `with lead`, the Host MUST dispatch one `lead` for each
    independent task, together up to the host's limit where write scopes are disjoint and in sequence where they
    overlap. Where a task has no parts worth separate subagents or nesting is unavailable, the Host MUST say so in one
    line and dispatch a direct role. Without that request the Host MUST start no lead. Test:
    `packages/devkit-development/tests/integration/bundles/test_adaptive_dev_kernel.py`.
99. **Lead authority**: A lead MUST delegate only parts of its one task inside its recorded scope, start no other lead
    and forbid its subagents to delegate. WHEN the task writes, the Host MUST record the lead and its subagents as one
    boundary; a lead whose task writes nothing gets no record and starts only read-only subagents. The Host MUST keep the
    current context, the task tier, the batch review and integration. Test: `packages/devkit-development/tests/integration/bundles/test_adaptive_dev_kernel.py`.
100. **Lead writers**: WHERE parts of a lead's task have disjoint write paths and no unsettled shared interface, the lead
     SHOULD run their writing subagents together in its one worktree. It MUST run parts that share a file in sequence.
     Test: `packages/devkit-development/tests/integration/bundles/test_adaptive_dev.py`.
101. **Lead request continuity**: WHEN checkpointing an unfinished task whose user asked for leads, the Host MUST keep
     that request with the task and apply it on resume until the task ends or the user withdraws it. Test: `packages/devkit-development/tests/integration/bundles/test_adaptive_dev_kernel.py`.
102. **Lead worktree safety**: WHILE writing subagents share a lead's worktree, each MUST have its exact write paths,
     stage and commit nothing, run no command that writes outside those paths and check only its own paths, and the lead
     MUST write nothing. After they stop, the lead MUST confirm that HEAD and the index are unchanged and compare the
     actual changed paths with the assigned paths before the combined checks and any commit. Test:
     `packages/devkit-development/tests/integration/bundles/test_adaptive_dev.py`.
103. **Shared worktree**: WHERE writers that the Host starts have disjoint write scopes, the Host SHOULD run them
     together, by default in one worktree. It MUST run tasks that share a file in sequence. Test:
     `packages/devkit-development/tests/integration/bundles/test_adaptive_dev_kernel.py`.
104. **Shared worktree safety**: WHILE writers that the Host starts share a worktree, each MUST have its own boundary
     record, stage and commit nothing and run no command that writes outside its scope. The Host MUST commit nothing
     there until all of them have stopped and MUST audit every task before it commits or clears a record. Test:
     `packages/devkit-development/tests/integration/bundles/test_adaptive_dev_kernel.py`.

## 4. Interfaces and Data Contracts

### Distribution and entry

Install devkit-development, which requires the document system and harness, then select `uv run devkit add development`
(`development:core` or `development:all`). The entry skill uses the existing skill projection; the six role
files are bundle role files (`CAP-DIST-agent-projections#bundle-role-files`) deployed only to
`.devkit/managed/development/adaptive/roles/<role>.md`. The distribution is not a bundle snapshot source
(`BUNDLE_SNAPSHOT_UNSUPPORTED`).

For one new request the Host reads the approach once from `uv run devkit config task-approach`, which returns the project
default, its source and the task's approach, and retains the first successful `task` before dispatch.
`uv run devkit config show` exposes the project default and its source without starting a task.
See the [task approach reference](../../development/reference/distribution.md#task-approach) for inputs and origins.
An explicit adaptive request leaves the next ordinary request's default intact.

On continuation the Host checks the project, goal, active status, ID and checkout independently.
It supplies all attributable task objects without a selector, even on explicit resume.
Every brief and handoff carries the unchanged task, goal, project and working source.
Assignment and boundary IDs stay separate. A role returns inconsistent or missing evidence before acting.

Policy errors such as `DEVELOPMENT_CONFIG_INVALID` and `CONFIG_LOCAL_KEY_FORBIDDEN` take precedence
over `ARGUMENT_INVALID` and `TASK_APPROACH_UNRESOLVED`. These errors exit 2. An SDD task resolves
successfully and stops adaptive work even before a Unit exists. Recover the original evidence before
continuing. Only work predating task selection qualifies for the reference's legacy recovery.
Read `get-context development` and `.devkit/managed/development/context/adaptive-dev.md` once and the docs context and instructions before relevant document work.

The entry skill reads its references conditionally. Under adaptive development, independent document and project
checks and the protections of retained SDD artifacts remain applicable. Sync owns the pristine current-context
template and preserves the project-owned `.devkit/adaptive-dev.md`.

`/adaptive-dev` keeps small questions inline and invokes no other bundle's entry. A retained research material is an
input it reads by its `MAT-<slug>` ID when the user supplies or the current context links it.

### Steering an active task

Use one form per invocation. A text argument must be nonempty. Unknown verbs, missing arguments and
extra arguments on a mode or stop command leave the task unchanged. The Host shows the valid forms.
Steering never selects a task, changes the project default or grants permissions.

| Form | Effect |
| --- | --- |
| `/steer note <idea>` | Keep the idea in conversation, like an informal suggestion. |
| `/steer consider <idea>` | Assess once at the next relevant choice or explain deferral at wrap-up. |
| `/steer require <constraint>` | Bind the task until the user revises the constraint. |
| `/steer redirect <direction>` | Replan affected work within the current mode. |
| `/steer converge` | Finish results already in hand and defer new investigations, candidates and unstarted batches. |
| `/steer resume` | Leave convergence on this active task while preserving binding constraints. |
| `/steer stop` | Halt product work and preserve recovery facts without a finishing pass. |

Questions, direct instructions and corrections retain their usual meaning. Only dependent evidence needs
rechecking after a correction. Restoring a session preserves convergence. During convergence, retain writer
ownership through collection and verification. Keep the same selection rules for single and competing trials,
required checks, bounded repair and landing authority. Report any shortfall against the original goal, including unattempted batches.
If a binding constraint requires broader work, defer only the expansion. Block selection, integration
and completion of incompatible results until the user resolves the conflict. Keep independent work moving.

### Kernel commands

`CAP-DLV-adaptive-kernel` owns the four command groups the entry uses; none dispatches a role, runs a check or writes
the current-context record:

- `devkit adaptive extensions show|check`: the merged extensions of the selected bundles and the project.
- `devkit adaptive plan --tier task|batch|gate:<name>`: the checks, roles and, for `batch`, document targets and
  uncovered paths of one tier.
- `devkit adaptive boundary snapshot|check|audit|list|clear`: per-task boundary records and the audit of a return.
- `devkit adaptive context check`: the headings, `Source:` line and staleness of `.devkit/adaptive-dev.md`.

### Extensions

A domain bundle extends adaptive development by shipping `adaptive/extension.toml` as an ordinary `document` asset; a
project adds entries, or disables entries by ID, under `[tool.devkit-adaptive]` in `.devkit/config.toml`. An extension
declares domain roles on the bundle's own subagent assets, overlays that extend a kernel role, task and batch checks
with the paths they apply to, named gates, Host-only paths, document paths never reported as uncovered, entry
documents and routes, and current-context headings. `DESIGN-adaptive-extension-schema` holds the field formats; the
resolution, merge and conflict behavior is `CAP-DLV-adaptive-kernel`'s. Selecting the bundle and syncing enables its
entries; a project `disable` entry or deselecting the bundle removes them.

### Kernel roles

| Role | Base subagent | Role file | Git boundary |
| --- | --- | --- | --- |
| planner | `role-worker` | `.devkit/managed/development/adaptive/roles/planner.md` | Read-only sources, index and HEAD |
| implementer | `implementer` | `.devkit/managed/development/adaptive/roles/implementer.md` | Writes only its recorded scope; commits only with the brief's commit authority; no final integration or publication |
| reviewer | `reviewer` | `.devkit/managed/development/adaptive/roles/reviewer.md` | Read-only product sources and Git; assigned ignored probe or test outputs only |
| documenter | `implementer` | `.devkit/managed/development/adaptive/roles/documenter.md` | Writes only its assigned document paths; commits only with the brief's commit authority; never edits `.devkit/adaptive-dev.md` |
| clarifier | `role-worker` | `.devkit/managed/development/adaptive/roles/clarifier.md` | Read-only; invents no user decision |
| lead | `role-worker` | `.devkit/managed/development/adaptive/roles/lead.md` | Its writes and its subagents' stay in its recorded scope; commits only with the brief's commit authority; no `boundary` record, final integration or publication |

The base subagents are the `essential` bundle's generic subagents (`CAP-DIST-essential-bundle`), whose host support
statements apply; a role file grants no host, model or approval override. An extension overlay is a role file that
only narrows authority; the brief lists it and the child reads it after the kernel role file. A domain role runs on
its bundle's own subagent asset under the same brief and return contract; when the extension gives it a role file,
the brief names that file as the subagent's role file.

Briefs and returns identify goal/result, source/base/final SHA where committed, actual paths, permitted actions,
checks/commands/outcomes, stop condition, defects and unverified areas. A return contains status (`completed`,
`needs_input` or `failed`), summary, observations with evidence or failure conditions, recommendation or draft,
assumptions and unverified areas; an experiment also returns actual changed paths, commands and outcomes. The Host
verifies boundaries and evidence before fold-back, and verifies combined and applicable landed-target results under
the consuming project's required checks. Adaptive product iteration has no SDD envelope requirement; an external SDD
caller retains its own required records.

### Evidence-scoring test support

`python packages/devkit-development/tests/support/adaptive_behavior_scorer.py <evidence.json>` scores supplied evidence
without invoking a model; its module docstring holds the evidence schema, verdicts and limits.

### Product notes and resume

For queue pickup keep `pickup.yaml` beside the anchor (`DESIGN-proposal-handoff`).
An `active` or `paused` workspace resumes only after matching project, original task, source and assignments.
After interruption verify publication first. Repair stale checkpoint links from retained facts or the prior commit.
Explicit return ends the attempt as `returned`. Later pickup of its successor starts a fresh task.
A `completed` transfer retains outcome and verification even after the checkpoint rotates.
Standalone workspaces require no pickup record. Existing kernel and extension heading checks apply to the checkpoint.

A direct link explicitly identifies what the choice depends on. A unique label suffices within
one note or the live conversation. Across sources, use the full document ID or an ID-free
note's path, plus a heading or quoted passage when necessary. No workspace or new record is required.

The Host checks the supplied evidence and relevant notes and decisions identified by the
conversation or validated current context. On resume it verifies the source and current applicability
of each link. Missing, ambiguous, stale or conflicting references remain unresolved until verified.
A choice linked only through another choice falls outside the direct count. Independent work
continues under its existing instructions.

Product notes reuse existing destinations and are written only when they help the next decision or describe
retained behavior. Native capability/use-case/decision/milestone semantics apply only when their subject warrants
them. The skill's `references/documents.md` holds the document linkage: retained behavior goes to a capability or use
case, conceptual meaning to DOMAIN, implementation mechanisms/examples/datasheets to DESIGN, operational evidence
and action-owner routing to OPS, structure and boundaries to architecture, and a retained choice to a decision when
its reason or reopening condition matters later. Document writing is the batch document step: a `documenter` task
under its own boundary snapshot receives the document targets and uncovered paths of
`devkit adaptive plan --tier batch --base <batch base>`, the described source identity and governing documents, with
one owner per document. The documenter compares that implementation with existing documents, updates warranted
current-state documents or returns `undocumented` per path, returns conflicts to the Host and runs document checks,
reporting unavailable checks as unverified. Its return includes changed paths, source identity and retained-item
document mappings for the Host; current-context writes and final integration remain with the Host. Planned direction
follows `CAP-DLV-adaptive-development#planned-direction-documents`.

`.devkit/adaptive-dev.md` remains mutable project-owned Markdown that only the Host writes; no command writes it. The
first non-blank line after its H1 title is `Source: <commit>`, the hexadecimal ID of the last work commit the record
describes, and its H2 headings are, in this order:

1. `Goal and intended usage`
2. `Retained decisions and current choices`
3. `Documents`
4. `Run and verify`
5. `In flight`
6. `Open questions and limitations`
7. `Next useful action`

The headings each resolved extension declares follow the kernel headings. Keep current goals, choices versus
assumptions, source-specific checks, unresolved evidence and exact note links, retained research material IDs,
useful surviving alternatives/reopening conditions and the next action. Remove superseded experiments only when they
no longer inform work. `## Documents` maps each retained behavior, structure or choice to its document ID, to its path
where the document has no ID, or to `undocumented`; `undocumented` entries stay, because they show a later SDD
adoption which retained items lack a document. A project that has no document yet says so there. `## In flight`
holds the failure-checkpoint facts of `CAP-DLV-adaptive-development#current-context-record`, and
`devkit adaptive boundary list` is its mechanical cross-check. A batch sequence's resume facts are one In flight
entry (`CAP-DLV-adaptive-development#sequence-pointer`), not a heading; the heading list is unchanged. A fresh context runs `devkit adaptive context check`,
treats a stale record as a hint rather than current state and rechecks identities and applicability instead of
replaying history.

The Host coordinates one writer and rereads the current version immediately before updating it.
In flight holds each unfinished task in prose separately from the sequence pointer.
Beside each matching task, keep binding constraints, pending requested comparisons, active convergence
and the results in scope for finishing. For pending selections, keep whether the candidates came from
competing trials. Carry these facts through handoffs. On return, restore them
before redispatch or batch planning. If evidence about the mode conflicts, hold expansion until resolved.
Match boundary records to live assignments and check actual worktrees, dirty paths and landing state.
Leave foreign or unattributed work untouched. Treat interrupted returns as unverified and repeat checks
affected by source drift. Completion retires the task ID even if an earlier checkpoint survives.
Omit completed tasks at the next update.

## Integration and final verification

Adaptive development uses the same explicit-branch Git integration as SDD without task labels, claims or provider
selection. The Host performs independent branch checks and, after approved landing and cleanup, synchronizes the
landed dependencies and runs required final checks in fresh processes; this is the landing tier of
`ADR-adaptive-check-tiers`. Integration creates no implicit Unit. A final failure leaves delivery unfinished until
target repair and recheck pass (`CAP-INT-mcp-services`, `CAP-DLV-delivery-workflows`, `ADR-post-merge-verification`).
