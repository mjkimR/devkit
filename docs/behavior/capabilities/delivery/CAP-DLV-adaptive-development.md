---
id: CAP-DLV-adaptive-development
aliases:
  - CAP-DLV-idea-incubation
title: Adaptive Development
summary: "Adaptive development preserves task identity, Host discretion and verified results. Direction setters read project Steering before defining success for a delegated outcome or framing a design."
area: delivery
status: active
usecases:
  - UC-advance-an-idea
  - UC-extend-adaptive-development
invariants: [INV-request-ownership]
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
bundle's generic subagents when it uses them, a current-context template and the common routing pointer. The invoking agent, the Host, answers
for the result and decides how to reach it: alone, with parallel implementers, with leads that run their own subagents,
with competing attempts or with any other pattern. A product can remain in
adaptive development; no amount of work implies eventual SDD adoption. Retained results land in the project's
current-state documents, and agreed direction not yet built in planned rules of capability or
invariant documents or in `status: planned` documents. Explicit research teams are a separate bundle
(`CAP-DLV-deep-research`); this bundle neither invokes nor suggests them and links their retained material by ID.

Domain bundles build on the kernel without editing it: a selected bundle's extension file and the project's
configuration add domain roles, overlays of kernel roles, task and batch checks, named gates, Host-only paths,
document inputs, entry routes and current-context headings. The four `devkit adaptive` command groups (`extensions`,
`plan`, `boundary` and `context`) resolve those extensions, list the checks and document targets of a verification
tier, record and audit each delegated task's boundary and check the current-context record; their behavior is
`CAP-DLV-adaptive-kernel`. No command dispatches an agent, runs a check or lands work.

`ADR-task-approach` governs the choice for one request, including an explicit adaptive task under SDD.
`ADR-adaptive-development-and-research` retains current-context ownership,
linking a research material by its ID, and the approach, entry and context-file names.
Under `ADR-adaptive-host-discretion` the Host chooses the pattern, subagents, worktrees and checks.
The owner made one exception for the timing of project Steering (`ADR-project-steering-reading` §4).
Every other fixed limit on orchestration needs a decision naming the waste or loss certain to follow
from breaking it. A possible loss does not suffice.
`ADR-adaptive-kernel-recast` owns the kernel: the single entry, kernel role files on generic subagents and the
structured current-context record. `ADR-adaptive-extension-points` owns the extension model.
`ADR-adaptive-requires-document-system` owns the dependency and document defaults in
`CAP-DLV-adaptive-development#independent-installation`, `CAP-DLV-adaptive-development#governing-documents` and
`CAP-DLV-adaptive-development#current-state-documents`.

The Host finishes a requested action with its usual checks. For a delegated outcome it assesses representative
usage across attempts and reports what remains unmet (`ADR-adaptive-goal-completion`).
For a general question about a method, the Host looks first for an established solution that fits the project.
It reserves exploratory trials for unanswered questions and protects the strongest verified result
(`ADR-adaptive-trial-evidence`). Requested experiments and required checks still run.

`ADR-adaptive-steering` explains the explicit controls for an active task.
`ADR-paired-development-installation` owns distribution and asset placement.

Scope: adaptive
Applies: global/intent/root-cause

Scope: adaptive
Applies: global/intent/change-value

Scope: adaptive
Applies: global/intent/adaptive-evidence

Scope: adaptive
Applies: global/intent/planned-direction

Scope: adaptive
Applies: global/intent/agent-autonomy

Scope: adaptive
Applies: global/intent/human-interaction

Scope: adaptive
Applies: global/intent/local-concurrency

Scope: adaptive
Applies: global/intent/recurring-decisions

Scope: adaptive
Applies: global/intent/orchestration-purpose

## 2. Scope and Boundary

- **In-Scope**: adaptive task intake and continuity, bounded actions, delegated outcomes, adaptive clarification, bounded research/experiments, representative implementation and actual
  usage, delegation to kernel and extension roles or other subagents, extension resolution and use at entry,
  checks and landing, batch sequences for large work, with a Host scratchpad no command reads, mutable current facts and resume; linkage of delegated tasks
  and retained results to the project's current-state documents, and of shared interfaces and agreed direction to
  planned rules of capability or invariant documents or `status: planned` documents.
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
13. **Host discretion**: WHILE pursuing the user's goal subject to `CAP-DLV-adaptive-development#adaptive-design-input`
    and `CAP-DLV-adaptive-development#specific-action-design`, the Host MAY choose the pattern, roles and
    subagents, their number and nesting, worktrees, boundary records, reviews and all other order of work. Test: `packages/devkit-development/tests/integration/bundles/test_adaptive_dev_kernel.py`.
14. **One writer per file**: Two agents MUST NOT edit the same file in one worktree at the same time. The Host runs such tasks
    in sequence or gives each its own worktree. Test: `packages/devkit-development/tests/integration/bundles/test_adaptive_dev_kernel.py`.
15. **One committer per shared worktree**: WHILE several agents write in one worktree, only one agent MUST commit there, after the
    others have stopped. Test: `packages/devkit-development/tests/integration/bundles/test_adaptive_dev_kernel.py`.
16. **Unfinished work kept**: The Host and its subagents MUST NOT reset or overwrite unfinished work of the user or another agent
    to clear the way. Test: `packages/devkit-development/tests/integration/bundles/test_adaptive_dev_kernel.py`.
17. **Role boundaries**: WHEN delegating, the Host MUST pass the goal, the user's constraints that apply and, to a writer, the
    paths it may edit and the Host-only paths among them, and MUST NOT pass authority it lacks. Test: `packages/devkit-development/tests/integration/bundles/test_adaptive_dev_kernel.py`.
18. **Interface identity**: WHEN parallel tasks depend on a shared interface, the Host SHOULD settle it first and name the
    agreed version to each task. An interface that outlives the work MAY be recorded as a planned rule of a capability
    or invariant document or in a `status: planned` document.
19. **Kernel roles**: WHERE a kernel role is used, the Host MUST name its kernel role file as the role file of the `essential`
    bundle generic subagent the kernel-role table names and list in the brief every extension overlay that extends it,
    which the child reads after the kernel role file; no overlay expands tool, write or Git authority beyond the
    assignment. The Host MAY use other subagents instead of a kernel role.
20. **Current context record**: WHEN work pauses, is handed off or fails with work left, or landed work changes what a later session
    needs, the Host MUST update `.devkit/adaptive-dev.md` with the kernel and extension headings and a `Source:` line
    naming the last work commit it describes; its In flight section MUST retain source identity, dirty or unmerged
    results, active ownership and the next recovery action. A role leaves the file alone unless its brief hands it over.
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
26. **Verified landing**: The Host MUST land only content on which the verification the project requires has passed, unless
    the user accepts the failure. That verification includes the task and batch checks that the resolved extensions
    declare for the changed paths. Every check beyond it is the Host's choice. Test:
    `packages/devkit-development/tests/integration/bundles/test_adaptive_dev_kernel.py`.
27. **Named gates**: WHERE an extension declares a gate, the Host MUST run it only when a route or its own judgment calls it.
28. **Interruption recovery**: On failure or interruption, the Host MUST stop or collect running agents and preserve dirty or unmerged
    work until its result is retained or the user agrees to drop it. Test: `packages/devkit-development/tests/integration/bundles/test_adaptive_dev_kernel.py`.
29. **Risk-based probes**: WHEN verifying a change, the Host SHOULD choose normal, relevant failure and integration probes from
    the changed behavior and the consequence of failure. A reported probe MUST state its expected signal, the actual
    interaction and outcome, the source identity and its limitation.
30. **Probe classification**: IF a probe fails before valid product execution, THEN the coordinator MUST classify a harness or environment failure only on evidence and otherwise retain an unknown cause; product behavior remains unverified until a valid product probe passes.
31. **No-progress diagnosis**: IF two consecutive attempts produce the same symptom without material new diagnostic evidence, THEN the coordinator SHOULD change strategy before another equivalent attempt. Material evidence changes or tests a causal hypothesis, isolates a dependency or identifies a distinct failure. The trigger does not cap authorized work or establish completion.
32. **Useful recovery facts**: WHEN a failed approach affects the next action, the Host MUST retain its reason, source identity, owner, surviving hypothesis, retry condition and next recovery action; on resume the coordinator rechecks applicability.
33. **Governing documents**: WHEN project documents govern a delegated task, the Host MUST name them to the agent by ID, or by
    absolute path where a document has no ID; the agent returns a conflict with one instead of resolving it
    (`UC-advance-an-idea` 5b6). Test: `packages/devkit-development/tests/integration/bundles/test_adaptive_dev_documents.py`.
34. **Current-state documents**: WHEN landed work changes retained behavior, structure or choices, the Host MUST keep the
    documents that describe them current, itself or through a role, describing current state and writing nothing for a
    discarded experiment. `devkit adaptive plan --tier batch --base <base>` lists the document targets and uncovered paths;
    a change without its document is marked `undocumented` in current context (`UC-advance-an-idea` 6c, 7c).
    IF the project has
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
35. **Planned direction documents**: WHERE the coordinator records agreed direction before the code that delivers it
    is retained, it MAY write a `status: planned` document or a planned rule of a capability or invariant document
    without an SDD proposal or spec, and the documenter MUST NOT report that document or rule as a defect; an unmarked
    statement of unimplemented behavior in an `active` document remains a defect, which the Host's comparison with the
    implementation finds because no check detects it. Test:
    `packages/devkit-development/tests/integration/bundles/test_adaptive_dev_documents.py`.
36. **Planned direction upkeep**: WHEN the Host integrates a retained result that delivers a planned rule of a
    capability or invariant document, or a `status: planned` document, it MUST remove the rule's marker or set the
    document `active` in that integration, and WHEN the direction is dropped, it MUST remove the planned rule or delete
    or retire the planned document, retiring it by the docs bundle's retirement procedure
    (`CAP-DOCS-document-model#archive-placement`). Test:
    `packages/devkit-development/tests/integration/bundles/test_adaptive_dev_documents.py`.
37. **Batch sequence**: WHERE a goal is too large to integrate and check in one go, the Host MAY land it in steps, each in a
    working state, and MUST check the goal's results on the combined tree at the end. Test: `packages/devkit-development/tests/integration/bundles/test_adaptive_dev_kernel.py`.
38. **Sequence pointer**: WHILE a batch sequence is in progress, the Host MUST keep one entry in the current-context In flight
    section with the goal and its results, the base commit, the finished and remaining steps and the next one, rewritten in
    place and dropped at the end. Test: `packages/devkit-development/tests/integration/bundles/test_adaptive_dev_kernel.py`.
39. **Host scratchpad**: WHERE the Host keeps working notes for a batch sequence, it MUST keep them in one directory
    under `.devkit/transient/adaptive/` that Git confirms ignored before the first write, and MUST NOT commit or
    automatically delete them; the user removes the directory. No command reads
    them, and they yield to current context and Git. Test: `packages/devkit-development/tests/integration/bundles/test_adaptive_dev_kernel.py`.
40. **Outcome evidence**: WHEN the user delegates an outcome, the Host MUST assess the original request and
    constraints through representative usage, labelling inferred criteria provisional.
41. **Comparable gains**: WHEN claiming improvement, the Host MUST show a gain beyond measurement variation
    against a comparable baseline under the same representative workload and conditions, preserving required
    behavior and accounting for skipped required work and displaced costs.
42. **Revised measure**: WHEN revising a success measure, the Host MUST explain the revision and its effect on
    comparison with the original target.
43. **Goal pursuit**: WHILE an outcome remains unmet and an action authorized under the active mode within actual limits can close a gap
    or resolve a blocking uncertainty, the Host MUST continue with such an action independent of any pending decision.
44. **Outcome checkpoint**: WHEN updating current context for an unfinished outcome, the Host MUST preserve
    the best verified result or lack of one, remaining limits and dependencies needed for the next action.
45. **Outcome report**: WHEN reporting a delegated outcome, the Host MUST compare observed results with the
    request, identifying remaining gaps, evidence for stopping and conditions for another attempt.
46. **Upstream investigation**: WHEN an open implementation choice can benefit from external evidence, the Host
    SHOULD seek authoritative documentation or mature open-source implementations, tests or issues that match
    the relevant version and conditions before starting or delegating exploratory trials, using public search
    terms within its authority.
47. **Local prediction**: WHEN applying upstream evidence, the Host SHOULD derive a locally testable prediction
    from the mechanism, its source revision and differences in operating conditions.
48. **Reuse eligibility**: WHEN selecting third-party code or a dependency, the Host MUST exclude reuse until
    it has checked provenance, applicable licence obligations, compatibility and maintenance costs, confirmed
    authorization for the intended use and verified that the benefit justifies the cost.
49. **Trial selection**: WHEN neither applicable references nor existing observations settle a choice,
    the Host SHOULD choose the cheapest authorized trial that could change the next action.
50. **Recoverable result**: WHEN a trial could disturb a verified result, the Host MUST preserve a recoverable
    version of the strongest verified result before starting the trial.
51. **Method revision**: WHEN evidence contradicts an assumption or a working result falls short, the Host SHOULD
    revisit the method through a distinct investigation or trial that could change the choice within remaining
    authority and resources.
52. **Candidate selection**: WHEN choosing a result for use, the Host MUST retain the strongest verified candidate
    under the agreed criteria, keeping the eligible incumbent on a tie or inconclusive comparison.
53. **Retained result check**: WHEN the target is met or no affordable trial could change the choice, the Host MUST
    exercise the retained result through representative use or identify what prevented verification and which part
    of the goal remains unverified.
54. **Competing trials**: WHEN distinct hypotheses could change the choice, the Host MAY run competing trials. It SHOULD give them
    the same source, workload, environment and required checks, start with the smallest probes and have an agent other than
    the author reproduce a result that matters or is close. Test: `packages/devkit-development/tests/integration/bundles/test_adaptive_dev_kernel.py`.
55. **Selection fallback**: IF no competing candidate passes the required checks on its exact contents, THEN the Host MUST retain the
    last verified result and report the gap.
56. **Adaptive task continuity**: WHEN resuming a task, the Host MUST validate the original task unchanged in the working checkout
    through `CAP-DIST-sync-and-transactions#task-continuity` before further work, and WHEN delegating it MUST pass that
    task on unchanged.
57. **Unfinished task evidence**: WHEN checkpointing unfinished work, the Host MUST keep the original task object
    with its project, goal and working source, and who works on which paths, in In flight through final verification and repair.
58. **Context ownership conflict**: IF ownership conflicts or an update could overwrite another task's facts,
    THEN the Host MUST defer the write until the owners agree on the current contents and intended update.
59. **Refusal preservation**: WHEN refusing adaptive work or a conflicting context update, the Host MUST leave
    file contents (including configuration and current context), the Git index, refs and history unchanged.
60. **Investigation scope**: WHEN opening or extending an investigation, the Host SHOULD identify
    the unmet outcome, the observation that would change its next action and the stopping condition.
61. **Pruning**: IF further research, trials or optional checks cannot change the next choice for an unmet
    outcome, THEN the Host SHOULD stop that exploration until evidence or constraints change that assessment.
62. **Steering scope**: WHEN the user invokes `/steer`, the Host MUST apply it only to the
    verified active adaptive task under the existing continuation and authority rules.
63. **Incidental suggestions**: WHEN the user offers an idea without a directive or uses
    `/steer note`, the Host MUST keep the current plan unchanged by that suggestion alone.
64. **Requested consideration**: WHEN the user invokes `/steer consider`, the Host SHOULD
    explain the choice at the next relevant decision or in the closing report.
65. **Task constraint**: WHEN the user invokes `/steer require`, the Host MUST apply the
    constraint to affected work for the rest of the task unless the user revises it.
66. **Redirection**: WHEN the user invokes `/steer redirect`, the Host MUST replan only
    work affected by the stated change within the current mode and authority.
67. **Convergence**: WHEN the user invokes `/steer converge`, the Host MUST limit further work
    to safely collecting, selecting, finishing, verifying and reporting results already in hand.
68. **Deferred ideas**: WHILE converging, the Host SHOULD summarize follow-ups as brief notes
    without opening investigations or assigning work for them.
69. **Mode continuity**: WHEN checkpointing an unfinished task, the Host MUST preserve active
    convergence and binding constraints with that task in the existing current context.
70. **Leaving convergence**: WHILE the task remains active, the Host MUST leave convergence only when the user asks to continue, by
    `/steer resume` or in plain words, preserving constraints and rechecking the next action.
71. **Stop**: WHEN the user invokes `/steer stop`, the Host MUST halt product actions and
    follow interruption recovery without starting a finishing pass.
72. **Investigation priority**: WHEN several investigations could change the next choice,
    the Host SHOULD weigh their contribution beyond evidence already available across agents and batches
    against the cost of distinguishing them while reserving capacity for required verification.
73. **Optional choice links**: The Host MAY link a choice to a specific assumption or earlier decision
    in existing free-form notes or project decisions.
74. **Dependent choices**: WHEN asked for impact or when evidence challenges a premise, the Host MUST
    report every current choice explicitly linked to that premise in the examined sources, citing
    the choice and premise and explaining why to revisit it.
75. **Possible matches**: WHEN reporting impact, the Host MUST distinguish possible prose matches
    and indirect relationships from confirmed direct links.
76. **Review limits**: WHEN reporting impact, even with zero confirmed links, the Host MUST identify
    the sources examined, unresolved references and coverage limits.
77. **Read-only impact review**: The review itself MUST leave decisions, records, work status and
    queues unchanged without starting or reopening work.
78. **Lightweight workspace**: WHEN Adaptive takes a queued request, the Host MUST use `specs/<YYYY-MM>/<YYYYMMDD>-<slug>/spec.md`. Its required header consists of `id`, `title`, `approach: adaptive-dev` and `status`. The body may be empty or free-form.
79. **Context rotation**: WHEN replacing checkpoint detail with links, the Host MUST verify the destinations first and keep usable facts on failure. Keep recovery, source, extensions and assignments inline for each unfinished task.
80. **Choice retention**: WHEN retaining a consequential choice, the Host SHOULD record source, alternatives, reasons, evidence, assumptions, dependencies, replacement and reopening conditions in the workspace or existing notes. Link project decisions to their durable owners.
81. **Asset-only selection**: Selection MUST preserve the project default, task evidence, lifecycle authority, workspaces, product documents and checkpoint.
82. **Adaptive context**: The Host and roles MUST load the common context and `.devkit/managed/development/context/adaptive-dev.md` once per context before Adaptive work and after context loss. Inspection alone grants no SDD authority.
83. **Legacy identity refusal**: The former `incubation` name MUST NOT be accepted as a bundle (`SELECTION_INVALID`) or approach (`DEVELOPMENT_CONFIG_INVALID`). The kernel MUST NOT read `.devkit/incubation.md` as a fallback.
84. **Loosened checks verified**: WHEN a reviewed diff loosens a check (a raised limit, a new exclusion, a disabled or
    downgraded rule, a suppression, a removed, skipped or weakened test), the `reviewer` MUST verify its reason and name
    the change in its return, and report a loosening whose reason it cannot verify as a finding. Test:
    `packages/devkit-development/tests/integration/bundles/spec/test_loosened_check_guidance.py`.
85. **Leads on request**: WHEN the user asks for leads, as in `with lead`, the Host MUST start one `lead` for each independent
    task and run the leads together where the limits allow. The Host MAY use leads without that request. Test: `packages/devkit-development/tests/integration/bundles/test_adaptive_dev_kernel.py`.
86. **Lead request continuity**: WHEN checkpointing an unfinished task whose user asked for leads, the Host MUST keep
    that request with the task and apply it on resume until the task ends or the user withdraws it. Test: `packages/devkit-development/tests/integration/bundles/test_adaptive_dev_kernel.py`.
87. **Reuse decisions**: WHEN work adds a function, class or component or merges copies, the Host SHOULD read the shared code map or search the
    repository, name the reuse decisions of `CAP-HARN-shared-code` to the task they concern and finish an `extend` move before the work that uses
    it. Test: `packages/devkit-development/tests/integration/bundles/spec/test_shared_code_guidance.py`.
88. **Change compared with the human decision**: WHEN a retained change newly requires, forbids, allows or stops delivering
    something, the Host SHOULD compare the combined result with the human decision behind that effect, and MAY choose
    whether, when and by whom (`CAP-DLV-adaptive-development#host-discretion`). What binds stays as it is
    (`CAP-DOCS-documentation-ownership#protected-changes`). Test:
    `packages/devkit-development/tests/integration/bundles/test_change_against_decision_guidance.py`.
89. **Adaptive design input**: WHEN the user delegates an outcome, the person or agent setting direction MUST
    read all active project Steering at the outset before defining success, framing options or choosing the first
    experiment and again before framing any new or reopened design, including after transfer or restart.
    Inferred success criteria stay provisional (`CAP-DLV-adaptive-development#outcome-evidence`).
    Test: `packages/devkit-development/tests/integration/bundles/test_settled_decisions_guidance.py`.
90. **Specific action design**: WHEN a specific action first needs design judgment or reopens a design,
    the person or agent setting direction MUST read all active project Steering before framing options.
    Test: `packages/devkit-development/tests/integration/bundles/test_settled_decisions_guidance.py`.

Both triggers follow `CAP-HARN-agent-guidance#project-reading-scope`, `CAP-HARN-agent-guidance#reading-reuse`,
`CAP-HARN-agent-guidance#fresh-reading` and `CAP-HARN-agent-guidance#incomplete-reading`.
Routine work and implementing a settled design add no full read. Before splitting work, identify governing
topics and pass each by absolute path to affected agents (`CAP-DLV-adaptive-development#governing-documents`).

Distribution checks enforce file/metadata contracts. Clarification, evidence, optionality, resume and document
linkage are semantic agent contracts; keyword assertions alone do not establish them.

### Choice scope

Subject: delegation
Owning area: delivery
Scope: adaptive
Choice: #host-discretion
Basis: `ADR-adaptive-host-discretion` §4 leaves orchestration to the Host except for project Steering timing under `ADR-project-steering-reading` §4.

Scope: adaptive
Applies: global/intent/adaptive-delegation

Scope: adaptive
Applies: global/intent/documentation-drift

Subject: writing
Owning area: delivery
Scope: adaptive
Choice: #one-writer-per-file
Basis: `ADR-adaptive-host-discretion` protects concurrent work from overlapping edits.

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
See the [task approach reference](../../../reference/development/reference/distribution.md#task-approach) for inputs and origins.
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
rechecking after a correction. Restoring a session preserves convergence. During convergence, retain writers and the
results that may be needed. Keep the same selection rules, required checks and landing authority. Report any shortfall against the original goal, including unattempted batches.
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
| implementer | `implementer` | `.devkit/managed/development/adaptive/roles/implementer.md` | Writes only the paths of its brief; commits only when the brief allows it |
| reviewer | `reviewer` | `.devkit/managed/development/adaptive/roles/reviewer.md` | Read-only product sources and Git; assigned ignored probe or test outputs only |
| documenter | `implementer` | `.devkit/managed/development/adaptive/roles/documenter.md` | Writes only its assigned document paths; commits only when the brief allows it |
| clarifier | `role-worker` | `.devkit/managed/development/adaptive/roles/clarifier.md` | Read-only; invents no user decision |
| lead | `role-worker` | `.devkit/managed/development/adaptive/roles/lead.md` | Its writes and its subagents' stay in the paths of its brief; commits only when the brief allows it |

The base subagents are the `essential` bundle's generic subagents (`CAP-DIST-essential-bundle`), whose host support
statements apply; a role file grants no host, model or approval override. An extension overlay is a role file that
only narrows authority; the brief lists it and the child reads it after the kernel role file. A domain role runs on
its bundle's own subagent asset under the same brief and return contract; when the extension gives it a role file,
the brief names that file as the subagent's role file.

A return contains status (`completed`, `needs_input` or `failed`), the result with its evidence, the actual changed
paths, the checks run with their outcomes, assumptions and unverified areas. Adaptive product iteration has no SDD
envelope requirement; an external SDD caller retains its own required records.

### Evidence-scoring test support

`python packages/devkit-development/tests/support/adaptive_behavior_scorer.py <evidence.json>` scores supplied evidence
without invoking a model; its module docstring holds the evidence schema, verdicts and limits.

### Product notes and resume

`INV-request-ownership` decides pickup, pause, resume, return and completion of a workspace.
For queue pickup keep `pickup.yaml` beside the anchor (`DESIGN-proposal-handoff`).
After interruption verify publication first. Repair stale checkpoint links from retained facts or the prior commit.
Existing kernel and extension heading checks apply to the checkpoint.

A direct link explicitly identifies what the choice depends on. A unique label suffices within
one note or the live conversation. Across sources, use the full document ID or an ID-free
note's path, plus a heading or quoted passage when necessary. No workspace or new record is required.

The Host checks the supplied evidence and relevant notes and decisions identified by the
conversation or validated current context. On resume it verifies the source and current applicability
of each link. Missing, ambiguous, stale or conflicting references remain unresolved until verified.
A choice linked only through another choice falls outside the direct count. Independent work
continues under its existing instructions.

Product notes reuse existing destinations and are written only when they help the next decision or describe
retained behavior. Native capability/invariant/use-case/decision/milestone semantics apply only when their subject
warrants them. The skill's `references/documents.md` holds the document linkage: retained behavior goes to a capability,
an invariant document or a use case, conceptual meaning to DOMAIN, implementation mechanisms/examples/datasheets to
DESIGN, operational evidence and action-owner routing to OPS, structure and boundaries to architecture, and a retained
choice to a decision when its reason or reopening condition matters later. The Host updates the documents itself or
gives them to a `documenter`, from the document targets and uncovered paths of
`devkit adaptive plan --tier batch --base <base>`. The writer compares the implementation with the existing documents,
updates the warranted ones or marks a path `undocumented`, and reports a document check it could not run as unverified. Planned direction
follows `CAP-DLV-adaptive-development#planned-direction-documents`.

`.devkit/adaptive-dev.md` remains mutable project-owned Markdown that the Host keeps; no command writes it. The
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
`devkit adaptive boundary list` shows recorded tasks, if any. A batch sequence's resume facts are one In flight
entry (`CAP-DLV-adaptive-development#sequence-pointer`), not a heading; the heading list is unchanged. A fresh context runs `devkit adaptive context check`,
treats a stale record as a hint rather than current state and rechecks identities and applicability instead of
replaying history.

The Host coordinates one writer and rereads the current version immediately before updating it.
In flight holds each unfinished task in prose separately from the sequence pointer.
Beside each matching task, keep binding constraints, pending requested comparisons, active convergence
and the results in scope for finishing. Carry these facts through handoffs. On return, restore them
before planning or delegating. If evidence about the mode conflicts, hold expansion until resolved.
Match boundary records to live assignments and check actual worktrees, dirty paths and landing state.
Leave foreign or unattributed work untouched. Treat interrupted returns as unverified and repeat checks
affected by source drift. Completion retires the task ID even if an earlier checkpoint survives.
Omit completed tasks at the next update.

## Integration and final verification

Adaptive development uses the same explicit-branch Git integration as SDD without task labels, claims or provider
selection. The Host performs independent branch checks and, after approved landing and cleanup, synchronizes the
landed dependencies and runs required final checks in fresh processes; see
`ADR-post-merge-verification`. Integration creates no implicit Unit. A final failure leaves delivery unfinished until
target repair and recheck pass (`CAP-INT-mcp-services`, `CAP-DLV-delivery-workflows`, `ADR-post-merge-verification`).
