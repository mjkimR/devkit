---
id: CAP-HARN-agent-guidance
title: Agent Guidance Assets
summary: "SDD and Adaptive share guidance on assignment recovery and retirement, Steering, Knowledge lookup, scoped curation and optional experiments. SDD agents trace decisions to original clauses and assess alternatives separately from execution authority."
area: harness
status: active
created_at: 2026-10-13
usecases:
  - UC-plan-and-hand-off-a-proposal
  - UC-route-development-intent
  - UC-advance-an-idea
  - UC-research-an-idea-and-shape-a-roadmap
  - UC-adopt-in-an-existing-repository
  - UC-adopt-sdd-from-adaptive-development
  - UC-handle-delivery-problems-and-exceptions
  - UC-resolve-stale-activity-branches
  - UC-drive-development-to-integration
entrypoints:
  - packages/devkit-development/src/devkit_spec/bundles/development/bundle/
  - packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/adaptive-dev/SKILL.md
  - bundles/devkit-catalog/src/devkit_catalog/deep_research/bundle/skills/deep-research/SKILL.md
---

# [CAP-HARN-agent-guidance] Agent Guidance Assets

## 1. Summary

The `development` bundle in devkit-development distributes the SDD and Adaptive entries together.
After explicit selection, sync deploys the common constitution and task-specific guidance under
`.devkit/managed/development/`, projects native assets and adds a routing pointer to the root guide.
Both approaches can consult verified internal and external findings independently of project adoption.

Scope: all
Applies: global/intent/recurring-decisions

Scope: all
Applies: global/intent/deterministic-checks

Scope: all
Applies: global/intent/adaptive-evidence

Scope: sdd
Applies: global/intent/orchestration-purpose

Scope: sdd-discovery
Applies: global/intent/orchestration-purpose

Scope: all
Applies: global/intent/docs-knowledge

## 2. Scope & Boundary

- **In-Scope**: the bundle manifest and presets, the constitution,  the guidance pointer, the
  `spec*` skills and their references, the playbooks and proposal template; the role
  contracts as deployed assets.
- **Out-of-Scope**:
  - Workflow definitions: `CAP-DLV-delivery-workflows`; role contracts: `CAP-DLV-delivery-roles`.
  - The rule assets and their guides: `CAP-GOV-spec-rules`.
  - The commands the guidance invokes: `CAP-HARN-command-mount` and the capabilities it lists.
  - Distribution, projection, context loading and playbook search themselves: devkit.
  - Backlog, milestones and next work: `CAP-DLV-backlog-and-milestones`; feedback capture: `CAP-DLV-project-policy`;
    the docs bundle: `CAP-DOCS-docs-bundle`; the generic subagents and the orchestration stance:
    `CAP-DIST-essential-bundle`; branch and final verification: `CAP-DLV-delivery-workflows`.
- **Non-Goals**:
  - **Scope Excluded**: host-specific content. Skills and role contracts are written once, host-neutral; devkit
    projects them per host (`.claude/`, `.agents/`, `.codex/`).
  - **Scope Excluded**: replacing project-owned starters. The docs bundle supplies them through core.

## 3. Business Rules & Policies

1. **Context first**: WHILE the resolved task is SDD, an agent MUST read `devkit get-context development` and `.devkit/managed/development/context/sdd.md` once per agent context and after context loss before
   development work, including work started without a skill, and read each relevant instruction body before the
   action it governs. An instruction never overrides a mandatory check; a conflict is reported, not resolved by
   picking one. Each SDD role or subagent loads both, so nested roles load
   the same lifecycle context. Before document work, SDD also loads `devkit get-context docs`; docs owns shared
   writing instructions and background summaries. Read relevant background bodies when their summaries concern
   the decision (`ADR-document-system`).
2. **One pointer in `AGENTS.md`**: WHEN guidance is enabled, development MUST contribute one line of at most
   300 bytes directing agents to resolve new requests, verify original task evidence on resume, load the common
   and selected context and stop on missing prerequisites.
3. **Managed files are read-only**: files under `.devkit/managed/` and projected agent files are never edited;
   project changes go through `devkit override` or the project's own bundle.
4. **Classification**: WHILE the resolved task is SDD, the `spec` skill MUST classify work on `task-kind`, then `planning-depth`, then per activity
   the mode and `activity-effort`, after reading `devkit spec policy`, propose the classification for the user to
   state at intake (for `proposal` depth, scaffolding `planning_effort` and provisional `dev_effort` hints on
   `proposal.md`, refining `dev_effort` before `plan-accept`, and using `dev_effort` from `handoff` as the default
   Development start hint while recording confirmed run effort only on `worker-NN.yaml` envelopes), and drive the one
   workflow `sdd-<planning-depth>[-<task-kind>]` (`CAP-DLV-delivery-workflows`). `planning-depth` follows what must be
   settled before implementation, not size.
   Unit depths write `spec.md`, `plan.md` and `tasks.md` before production code; a `session` task writes no Unit,
   envelope, gate record file or reconcile document. The Host raises the depth on its own judgment (`[tool.spec]
   depth_escalation = "ask"`: after the user's confirmation), never lowers it except through a proposal's handoff or,
   on the user's explicit decision at pickup, the session reclassification of a queued draft
   (`ADR-delivery-classification`), and a `session` → `spec` raise keeps
   the work by adding a spec Unit; Development never returns to Planning, and a wrong direction is a close (depth
   escalation, supersede or abandon) under a new slug. The mode is chosen per activity: `direct` by default,
   `orchestrated` only on the user's instruction. Explicit user instructions take precedence.
5. **Progressive disclosure**: a skill loads only the instructions and references of the current phase; a reference
   names the moment to read it ("Read this before ...").
6. **No session hijacking**: agents MUST NOT unilaterally terminate the user's session or stop active work without
   user direction.
7. **Playbooks offered at intake; writing ones wait**: playbooks are occasional procedures, not part of routine
   delivery. The `spec` skill runs one `devkit playbook search "<English query>" --limit 3 --max-bytes 4096` as the
   first step of a new task intake, before classification (`ADR-decision-ledger`). Intake is a
   `/spec <intent>` or a user's own message outside the agreed scope of the current task; continuations, same-task
   follow-ups, explicit entries, steps inside a selected playbook and information-only questions skip it, and so does
   every later intake once the user declines playbooks for the conversation; a declined candidate is not offered
   again. A candidate is offered, in at most one line with the classification statement, only when its description
   names the operation the request asks for (never a topic match), covers the main operation and fits the requested
   scope; scores never decide. Nothing of it runs before the user invokes it. WHEN the candidate's description does
   not state that it is read-only, the intake reply MUST end with the offer and wait for the answer before a Unit,
   branch or edit is created; a read-only candidate is named with the classification statement and the task
   continues. No match and search errors stay silent. Read the `spec` reference `references/playbooks.md` on a match or
   exact invocation. Invoked IDs and aliases, explicit exact schedules and confirmed offers use exact retrieval
   before classification under `CAP-DIST-context-and-playbooks`. An ID question or a rule's prescribed lookup
   or search grants no execution authority. Explicit discovery stays with `devkit-playbook`.
8. **Templates by path**: shared documents start from `.devkit/managed/docs/templates/<kind>.md`; the proposal template MUST come from `.devkit/managed/development/templates/proposal.md`; seeded files are
   written once where absent and are project-owned afterwards.
9. **Skill names**: Development MUST preserve the SDD names `spec` and `spec-<procedure>` and the Adaptive
   names `adaptive-dev` and `steer` (`ADR-paired-development-installation`).
10. **Planned direction reading**: WHEN an agent reads a `status: planned` document or a planned rule of a capability or
    invariant document while planning, reviewing or implementing work, it MUST treat it as intended direction to stay
    compatible with where practical and never as live runtime behavior; the body of an `active` document other than a
    capability or invariant document is read as current state. The
    common development constitution directs agents to `.devkit/managed/development/context/sdd.md` or
    `.devkit/managed/development/context/adaptive-dev.md`. Both documents state this rule. The SDD document
    applies to `spec-plan`, `challenger` and `code-reviewer`. Test: `packages/devkit-development/tests/integration/bundles/spec/test_workflows.py`,
    `packages/devkit-development/tests/integration/bundles/test_adaptive_dev.py`.
11. **Runtime behavior check**: WHEN a planning, review or implementation decision depends on whether documented
    behavior is live, the agent MUST check the code, the document's entrypoints or `devkit docs show` instead of
    relying on the document text alone. Test: `packages/devkit-development/tests/integration/bundles/spec/test_workflows.py`,
    `packages/devkit-development/tests/integration/bundles/test_adaptive_dev.py`.
12. **Milestone code-sweep offer**: WHEN an agent prepares a milestone completion candidate, the `spec` skill's
    milestone completion reference MUST have it run `devkit rules check -p hygiene` and review the planned inventory
    it reports, and, WHERE the `kit-code-sweep` skill is projected, offer the user to invoke it for its docs drift area.
    Test: `packages/devkit-development/tests/integration/bundles/spec/test_milestone_completion_guidance.py`.
13. **Non-blocking anti-rot findings**: IF the milestone completion review
    (`CAP-HARN-agent-guidance#milestone-code-sweep-offer`) finds stale planned direction or drift, THEN the agent MUST
    report it as feedback or follow-up work, and the finding alone MUST NOT hold the milestone open or add a gate to
    `devkit-docs`. Test:
    `packages/devkit-development/tests/integration/bundles/spec/test_milestone_completion_guidance.py`.
14. **Orchestration stance as base**: The `spec-orchestrate` and `spec-delegate` skills and the `planning-worker` and
    `development-worker` contracts MUST cite the `essential` bundle's orchestration stance document
    (`CAP-DIST-essential-bundle`) by its managed path `.devkit/managed/essential/orchestration.md` as their base stance
    for delegation, parallel launch, conclusion returns, disjoint write scopes and waiting for delegated results, MUST
    state that their own sequencing, scope and delegation rules bind over the base where they differ, and MUST NOT
    restate those generic points. Every spec-layer addition stays, for example literal write scopes, overlap and union
    checks, snapshot pairs, writer attribution, the wave journal, envelopes, the Tier A/B/C boundaries, sync-output
    admission, the emergency commit, the git-operator split, waiting for every nested role
    before ending the turn, the sequential order of an unmarked or `[WAVE_CHECK: sequential]` checklist, leaf
    no-delegation lines and independence checks on actual ranges. For Planning and Development, apply
    `CAP-DLV-delivery-roles#delegation-authority` at every handoff. Test:
    `packages/devkit-development/tests/integration/bundles/spec/test_orchestration_base.py`.
15. **Explicit SDD intake**: WHEN a user starts a new task with `/spec`, the Host MUST resolve it under
    `CAP-DIST-sync-and-transactions#explicit-task-choice` before SDD intake under either project default.
16. **No implicit selection**: WHEN a new request has no explicit selector, the Host MUST follow
    `CAP-DIST-sync-and-transactions#new-task-default` even after automatic skill routing, installation or prior SDD work.
17. **SDD continuation**: WHEN delegating, retrying or resuming identified work, the Host MUST match active work
    and verify its original evidence under `CAP-DIST-sync-and-transactions#task-continuity` before proceeding.
18. **Unavailable prerequisites**: IF required SDD tooling, assets or operation prerequisites are missing,
    THEN the Host MUST stop before the operation and explain how to supply them without automatic installation,
    selection, adoption or fallback.
19. **Reuse before planning**: WHEN an SDD task adds a function, class or component or merges copies, the planner MUST read the shared code map for the target directory or, without it,
    search the repository, and MUST record the reuse decisions of `CAP-HARN-shared-code` in `plan.md` or, for a session, in its stated approach. Test:
    `packages/devkit-development/tests/integration/bundles/spec/test_shared_code_guidance.py`.
20. **Decisions before choices**: WHILE the task is SDD, WHEN the work leaves a choice that a person could care about, the
    caller MUST establish the purpose and applicable decisions before briefing a worker or support role
    except for `CAP-DLV-delivery-roles#early-scout-evidence`, and SHOULD do so before choosing an approach
    or asking about a trade-off. Before any of those substantive steps a caller using Scout evidence
    MUST reconcile returns against decisive originals, consumer exceptions and gaps, reusing verified
    discovery while scope, effects and sources hold (`ADR-direct-scout-discovery`).
    Test: `packages/devkit-development/tests/integration/bundles/test_settled_decisions_guidance.py`.
21. **Purpose and decisions in a brief**: WHILE the task is SDD, WHEN briefing a worker or support role other than
    `moonshot-designer`, the caller MUST give the purpose of the work and, under **Do not re-ask**, each settled decision that could
    change the assignment (only known ones for early Scout evidence) with the cases it covers, what stays open and its source, and MUST leave out decisions that
    cannot change it. Only for early Scout evidence, give the known constraints and any known sources,
    the open question by actor, entry and effect, starting points, permitted read roots and revision
    without requiring the result (`ADR-direct-scout-discovery`).
    Test: `packages/devkit-development/tests/integration/bundles/test_settled_decisions_guidance.py`.
22. **Acting on a brief**: WHILE working on such a brief in SDD, a delegate MUST apply those decisions as the user's in
    every case they cover without asking again, choose reversible means itself and report when the assignment as written
    would miss the purpose.
    Test: `packages/devkit-development/tests/integration/bundles/test_settled_decisions_guidance.py`.
23. **Questions from a delegate**: WHILE the task is SDD, a delegate MUST return a question about such a decision only if
    going on would change it, two decisions conflict, or an open choice would set a new value, a lasting cost or a
    protected freedom, and MUST finish the work that does not depend on the answer.
    Test: `packages/devkit-development/tests/integration/bundles/test_settled_decisions_guidance.py`.
24. **Answers from settled decisions**: WHILE the task is SDD, WHEN a returned question falls within a settled decision, the
    Host MUST answer it from that decision instead of passing it to the user. A `Direction tradeoff:` question is closed by
    `CAP-DLV-proposal-planning#direction-tradeoff-question`.
    Test: `packages/devkit-development/tests/integration/bundles/test_settled_decisions_guidance.py`.
25. **No assumed isolation**: WHILE the task is SDD, the caller MUST write a brief that stands without the caller's
    conversation, and WHERE a check depends on what a role does not know, MUST ask it for every other input it received.
    In either approach a report MUST NOT call a check blind if such an input bears on the result.
    Test: `packages/devkit-development/tests/integration/bundles/test_settled_decisions_guidance.py`.
26. **Recommended in adaptive development**: WHILE the task is Adaptive, the Host and its delegates SHOULD work by the
    settled decision procedure where helpful and MAY choose another method without explanation outside
    the project Steering read (`CAP-DLV-adaptive-development#host-discretion`).
    The following still bind the Host and delegates. The user's goal, constraints and
    decisions travel with the assignment (`CAP-DLV-adaptive-development#role-boundaries`).
    Preserve commitments (`CAP-DOCS-documentation-ownership#protected-changes`) and report truthfully
    (`CAP-DLV-adaptive-development#truthful-verification`). A lasting answer is kept as
    `CAP-DOCS-documentation-ownership#kept-answer` already requires.
    Test: `packages/devkit-development/tests/integration/bundles/test_settled_decisions_guidance.py`.
27. **Explicit orchestration unchanged**: WHERE the user invoked `/kit-orchestrate`, the guidance on settled decisions MUST leave
    its rules for splitting, early dispatch and handoff as they are. The lines this guidance adds to a brief do not count
    when the coordinator weighs a trivial action against its brief, and a longer lookup is exploration to hand off
    (`CAP-DIST-essential-bundle#active-delegation`, `CAP-DIST-essential-bundle#early-dispatch`).
    Test: `packages/devkit-development/tests/integration/bundles/test_settled_decisions_guidance.py`.
28. **Discovery by effect**: WHEN `CAP-HARN-agent-guidance#decisions-before-choices` applies, SDD guidance
    MUST direct planners to trace each affected feature to the clauses and consumer exceptions that govern
    its effects, including relevant records the owner has not adopted even when no question is pending,
    independently of search ranking.
    Test: `packages/devkit-development/tests/integration/bundles/test_settled_decisions_lookup.py`.
29. **Supplementary search**: WHEN discovering settled decisions, guidance MUST route the reader from
    entry and owner metadata through relevant links to decisive clauses without keyword or embedding search
    even on retry, reserving a full paginated metadata listing for gaps or verified absence
    (`ADR-direct-scout-discovery`).
    Tests: `packages/devkit-development/tests/integration/bundles/test_settled_decisions_lookup.py`,
    `packages/devkit-docs/tests/integration/bundles/docs/test_intent_guidance.py`.
30. **Incomplete discovery**: IF an owner, source, replacement or relevant page remains unchecked, THEN SDD
    guidance MUST direct the planner to identify the unresolved effect and the missing evidence.
    Test: `packages/devkit-development/tests/integration/bundles/test_settled_decisions_lookup.py`.
31. **Assigned readings**: WHEN briefing a developer on an SDD Unit edit, the caller MUST give only the applicable
    decision scenarios with their original readings and checks under **Do not re-ask** within the developer’s
    permitted read scope, using available criteria before planning and task links for implementation and reproduction.
    Test: `packages/devkit-development/tests/integration/bundles/test_settled_decisions_guidance.py`.
    Entrypoints: `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-delegate/references/payload.md`
32. **Original before edit**: WHEN starting or resuming an affected SDD Unit edit, the developer MUST read the
    governing clause in force before editing, including before an affected reproduction test.
    Test: `packages/devkit-development/tests/integration/bundles/test_settled_decisions_guidance.py`.
    Entrypoints: `packages/devkit-development/src/devkit_spec/bundles/development/bundle/context/settled-decisions.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-specify/SKILL.md`
33. **Reuse of discovery**: WHILE the verified scope, sources and combined effects hold, an SDD Unit developer MAY
    reuse discovery for covered implementation choices.
    Test: `packages/devkit-development/tests/integration/bundles/test_settled_decisions_guidance.py`.
    Entrypoints: `packages/devkit-development/src/devkit_spec/bundles/development/bundle/context/settled-decisions.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-plan/SKILL.md`
34. **Unresolved reading**: IF a required source is missing, superseded or conflicting, THEN the SDD Unit developer
    MUST refer the affected choice through the caller to the Host for targeted verification before proceeding
    with that choice.
    Test: `packages/devkit-development/tests/integration/bundles/test_settled_decisions_guidance.py`.
    Entrypoints: `packages/devkit-development/src/devkit_spec/bundles/development/bundle/context/settled-decisions.md`
35. **Coverage of new effects**: IF an SDD Unit edit reaches an uncovered entry, actor, choice or outcome, THEN
    the developer MUST obtain verified coverage in the criterion, plan and assignment before that edit,
    even within the same file.
    Test: `packages/devkit-development/tests/integration/bundles/test_settled_decisions_guidance.py`.
    Entrypoints: `packages/devkit-development/src/devkit_spec/bundles/development/bundle/context/settled-decisions.md`
36. **Assessment of alternatives**: WHEN a current rule would exclude a plausible way to serve the
    proposal's purpose, SDD guidance MUST direct the planner to assess it against the applicable human
    decision, verified premises, purpose, risks, compatibility and cost of an authorized revision or exception.
    Test: `packages/devkit-development/tests/integration/bundles/test_settled_decisions_guidance.py`.
    Entrypoints: `packages/devkit-development/src/devkit_spec/bundles/development/bundle/context/settled-decisions.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec/references/planning.md`
37. **Scope carried into work**: WHEN an assessed option affects an SDD Unit edit, guidance MUST keep
    the applicable human commitment or evidence status, binding execution constraint and open choices
    distinguishable in its acceptance scenario and relevant developer assignment.
    Test: `packages/devkit-development/tests/integration/bundles/test_settled_decisions_guidance.py`.
    Entrypoints: `packages/devkit-development/src/devkit_spec/bundles/development/bundle/context/settled-decisions.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/templates/proposal.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-delegate/references/payload.md`
38. **Review of exclusions**: WHEN a plan or result excludes a plausible alternative on the basis of a
    rule, SDD guidance MUST direct review to check the stated reason against the original evidence
    and remaining freedoms even if the proposed behavior stays unchanged.
    Test: `packages/devkit-development/tests/integration/bundles/test_change_against_decision_guidance.py`.
    Entrypoints: `packages/devkit-development/src/devkit_spec/bundles/development/bundle/context/settled-decisions.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/roles/challenger.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-review/SKILL.md`
39. **SDD design reading**: WHEN each proposal Planning turn starts or a direct specification or Development task
    opens or revisits a design choice, the person or agent setting direction MUST read project Steering in full
    before framing options. Early Scout evidence remains independent. The brief-only alternative designer
    receives no additional inputs.
    Test: `packages/devkit-development/tests/integration/bundles/test_settled_decisions_guidance.py`.
    Entrypoints: `packages/devkit-development/src/devkit_spec/bundles/development/bundle/context/sdd.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec/references/planning.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-specify/SKILL.md`
40. **Project reading scope**: WHEN a full read applies in either approach, the reader MUST read every active
    regular `*.md` file directly in the project root's `docs/direction/steering/`, including `README.md` and
    undeclared prose, regardless of summary, package or declared applicability.
    A missing directory is empty. Topics without status are active. Retired, rejected and superseded material
    is historical. Proposals express direction only. Readers never follow symlinks.
    Test: `packages/devkit-development/tests/integration/bundles/test_settled_decisions_guidance.py`.
    Entrypoints: `packages/devkit-development/src/devkit_spec/bundles/development/bundle/context/project-steering.md`
41. **Reading reuse**: WHEN reusing a complete read in the same context, the reader MUST check current inventory
    and revisions, read additions and edits in full, discard removed or inactive text and reassess affected
    conclusions before the next design choice.
    A removal leaves any protected commitment in force (`CAP-DOCS-documentation-ownership#protected-changes`).
    Test: `packages/devkit-development/tests/integration/bundles/test_settled_decisions_guidance.py`.
    Entrypoints: `packages/devkit-development/src/devkit_spec/bundles/development/bundle/context/project-steering.md`
42. **Fresh reading**: IF context or reliable freshness evidence is lost, THEN the reader MUST repeat the full
    read at the next trigger. Each fresh designer reads independently, including after transfer or resume.
    Routine fixes and implementing a settled design add no full read.
    Test: `packages/devkit-development/tests/integration/bundles/test_settled_decisions_guidance.py`.
    Entrypoints: `packages/devkit-development/src/devkit_spec/bundles/development/bundle/context/project-steering.md`
43. **Incomplete reading**: IF access, unsafe links or incomplete input prevent a required read, THEN the reader
    MUST report the gap and leave only the affected choice with an authorized reader while independent work continues.
    Test: `packages/devkit-development/tests/integration/bundles/test_settled_decisions_guidance.py`.
    Entrypoints: `packages/devkit-development/src/devkit_spec/bundles/development/bundle/context/project-steering.md`
44. **Reference first**: WHEN a method is uncertain before or during implementation, the common development
    constitution MUST direct the Host or delegate in SDD and Adaptive to
    `.devkit/managed/development/context/reference-first.md` before starting or delegating an optional experiment.
    An experiment resolves uncertainty about a choice. A test verifies expected behavior.
    For a clear change, proceed directly. Reuse existing observations and evidence supplied in a brief.
    If only local conditions can settle a question, use local evidence.
    Otherwise prefer reliable external references that fit the relevant version and conditions.
    Search within existing permissions, keep private details local and stop once the choice is settled.
    When applying a reference, link the source and use its mechanism and differences from local conditions
    to make a testable local prediction. Before copying code or adding a dependency, check provenance,
    applicable licence obligations, compatibility, maintenance cost and authorization for the intended use.
    Exclude reuse if any check remains unresolved or the verified benefit fails to justify the cost.
    If sources are weak, conflicting or unavailable, or a local question remains, consider an optional experiment
    only if observations leave a choice open. Choose the least costly authorized experiment that could change
    the next action. A reference never replaces requested experiments, tests or required verification.
    Test: `packages/devkit-development/tests/integration/bundles/test_adaptive_dev.py`.
    Entrypoints: `packages/devkit-development/src/devkit_spec/bundles/development/bundle/AGENTS.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/context/reference-first.md`

45. **Knowledge cue**: WHEN an unfamiliar term, symptom, method or pattern leaves a question open
   about an internal or external finding, shared SDD and Adaptive guidance MUST point the Host or assigned delegate to
   read-only `knowledge-usage` within existing read and research permissions.
   For discovery with docs available, the shared context gives the first search from
   `CAP-DOCS-docs-bundle#knowledge-lookup-guidance` before broad file scans.
   Early Scout decision evidence stays on the metadata route under `CAP-DLV-delivery-roles#early-scout-evidence`.
    Test: `packages/devkit-development/tests/integration/bundles/test_adaptive_dev.py`.
46. **Evidence and adoption**: WHEN applying a sourced observation, development guidance MUST keep
   its conditions and local prediction separate from the project decision governing adoption.
    Test: `packages/devkit-development/tests/integration/bundles/test_adaptive_dev.py`.
47. **Curation beyond scope**: IF an agent cannot complete a requested or enabled correction within its write scope,
   THEN development guidance MUST direct it to return the proposed change, destination and supporting
   passage with version limits to its caller.
    Test: `packages/devkit-development/tests/integration/bundles/test_adaptive_dev.py`.
48. **Retained research citation**: WHEN an agent proposes citing a retained research report, development
   guidance MUST direct it to verify the cited passage in committed material under
   `CAP-DLV-deep-research#research-completion`.
    Test: `packages/devkit-development/tests/integration/bundles/test_adaptive_dev.py`.

49. **Curation trigger**: SDD and Adaptive guidance MUST route Knowledge edits to `knowledge-writing`
    only on explicit user request or at a workflow step that explicitly enables curation, even after
    a verified diagnosis or experiment and within existing write scope.
    Test: `packages/devkit-development/tests/integration/bundles/test_adaptive_dev.py`.
50. **Working context discovery**: After context loss, guidance MUST direct the Host to try
    bare refresh in the retained checkout where permitted on a distinct thread and verify the original evidence
    before acting. A Host working directly in a temporary worktree can target the retained checkout explicitly.
    Delegates recover from their brief or request a fresh one without managing notes.
    Test: `packages/devkit-development/tests/integration/bundles/test_working_context.py`.
51. **Manual progress**: Guidance MUST leave initial progress and checkpoints optional and explicit for the Host.
    Test: `packages/devkit-development/tests/integration/bundles/test_working_context.py`.
52. **Interrupted recovery**: WHEN resuming interrupted work, the Host MUST check the original task, live ownership,
    Git, actual files, workflow records and effect receipts before repeating a consequential action.
    Test: `packages/devkit-development/tests/integration/bundles/test_working_context.py`.
53. **Durable handoff**: WHEN handing off unfinished work, the agent MUST preserve the needed facts and source links
    in the authorized handoff independently of local notes.
    Test: `packages/devkit-development/tests/integration/bundles/test_working_context.py`.
54. **Affected assignments**: WHEN the user changes direction, guidance MUST direct the Host to notify
    affected delegates or hold potentially affected work at the next boundary it controls while allowing
    independent work to continue.
    `packages/devkit-development/tests/integration/bundles/test_working_context.py`
55. **Changed brief**: WHEN a delegate learns of a changed instruction, guidance MUST direct it to
    reconcile the current brief and effects before its next affected action.
    `packages/devkit-development/tests/integration/bundles/test_working_context.py`
56. **Result reuse**: WHEN relying on a delegated result, guidance MUST direct the Host to check its
    original scope, assumptions and evidence against current instructions regardless of arrival order,
    format or subsequent refresh.
    `packages/devkit-development/tests/integration/bundles/test_working_context.py`
57. **Retained conclusions**: WHEN a premise changes, guidance MUST direct the Host to flag dependent
    conclusions as uncertain before reuse or handoff until verified, preserving independently valid evidence.
    `packages/devkit-development/tests/integration/bundles/test_working_context.py`

## 4. Interfaces & Data Contracts

After context loss the Host starts with “Recover” in `context/working-context.md`.
Writing, exceptions and retirement have separate instructions for those operations.
A task-wide correction requires a separate checkpoint for each affected note the Host can safely update within its authority.
Changes stay local to that note. Treat uncorrected notes as stale and preserve uncovered
work and restrictions in the authorized handoff.
On correction, restate the full direction and reason, including surviving constraints and open questions.
Check the next action again. Before retirement, verify that the handoff covers the exact version
under `CAP-DIST-working-context#verified-retirement`. Ordinary delegation covers
changes to briefs and late results independently. The Host confirms effects before repeating actions.
`CAP-DIST-working-context` owns the commands. Adaptive sequence notes stay in the Host's scratchpad
under `CAP-DLV-adaptive-development#host-scratchpad`.


### 4.1 Manifest and Presets

`bundle.toml`: `schema = 1`, `name = "development"`, `version`, `default_preset = "core"`, `auto_select = false`.

| Preset | Selection | Assets |
| --- | --- | --- |
| `core`, `all` | Explicit selection with `devkit add development` or `devkit add development:all` | Both entries, lifecycle guidance, five lifecycle rules, proposal template, skills, workflows, role contracts and playbooks. |

The devkit-docs wheel auto-selects `docs:core` for shared guides and missing project starters. The supported SDD setup selects both core bundles.

A project opts out of the bundle with `[presets] development = false` in `.devkit/config.toml`. The constitution
(`AGENTS.md` at the bundle root) is deployed to `.devkit/managed/development/AGENTS.md` when selected.

| Asset kind | Assets |
| --- | --- |
| `instruction` | Shared instructions belong to docs:core (`CAP-DOCS-docs-bundle`); development declares none. |
| `guidance` | `development-pointer` |
| `rule` | `task-coverage`, `spec-lifecycle`, `spec-progress`, `reconcile-contract`, `proposal-boundaries` (`CAP-GOV-spec-rules`) |
| `skill` | the 15 SDD skills of 4.4, `adaptive-dev` and `steer` |
| `workflow` | `sdd-session-feature`, `sdd-session-bugfix`, `sdd-spec-feature`, `sdd-spec-bugfix`, `sdd-proposal` |
| `subagent` | `planning-worker`, `development-worker`, `git-operator`, `triage`, `decomposer` |
| `playbook` | `brownfield-adoption`, `sdd-baseline`, `feedback-hygiene`, `adr-consolidation`, `feedback-consolidation` |
| `document` | `context` holds both approach documents and the shared references `project-steering.md`, `reference-first.md`, `shared-code.md` and `settled-decisions.md`. `adaptive-roles` and `current-context-template` supply the kernel overlays and template. `templates` holds the proposal template; `roles` holds the spec role files (`challenger`, `code-reviewer`, `reconcile-reviewer`, `ux-reviewer`, `scout`, `implementer`) that run on the `essential` bundle's generic subagents. docs owns the shared templates and project starters; `essential` owns the generic subagents (`CAP-DIST-essential-bundle`). |

### 4.2 Constitution

`devkit get-context development` returns the common routing constitution with empty instruction and
document lists. The selected context is an ordinary managed document. The command does not load either
document into the result. Shared writing instructions and background summaries come from `devkit get-context docs`.
The SDD document contains the following sections.

1. **Context**: read it once per agent context and each relevant instruction before the action it governs; a
   mandatory check wins over an instruction.
2. **Living Spec and Scope**: `docs/` holds current behavior plus planned direction (`[planned]` rules of capability and
   invariant documents, and `status: planned` documents), read as intended and never as live behavior, while the body
   of any other `active` document is current state; a decision on whether behavior is live checks code, entrypoints or
   `devkit docs show`; feature specs are `specs/<YYYY-MM>/<YYYYMMDD>-<slug>/`;
   shared document context loaded through docs; namespaces under
   `docs/packages/<name>/`; references by full ID; Non-Goals and `_Boundary:` are the expected scope.
3. **Classification and Authority**: the three axes, the `sdd-<planning-depth>[-<task-kind>]` workflow names, raising
   and lowering the depth, the approval boundaries `plan-accept`, `proposal-handoff` and `dev-integration` with
   `ask|auto`, task scope authorized by an explicit instruction, and policy read through `devkit spec policy`.
4. **Verification and Completion**: compare diff, requirements, check results and Living Spec impact before
   reporting completion; a `session` task reports in its final response or PR body.
5. **Managed Files**: template paths, policy read through `devkit spec policy`, managed files changed only by override.

### 4.3 Shared Instructions and Guidance Pointers

Namespace steering registers and the docs:core writing instructions: `CAP-DOCS-docs-bundle` section 3.2.

The `authoring` bundle's `agent-asset-writing` instruction applies to skills, playbooks, instructions and
subagents. Authors SHOULD load role-specific placement, delegation and path-resolution guidance from the
skill-authoring playbook's `references/roles.md` only when authoring delegated work or role-file paths. The common
instruction SHOULD retain only a conditional route to that reference; the playbook SHOULD link it at the
applicable step (`ADR-role-authoring-guidance`). Authors SHOULD keep a role used only within one skill in that skill's `roles/<role>.md`, unless
independent selection or required role-specific host settings justify registering a subagent. Authors SHOULD
separate procedural instructions from native settings and state that Markdown does not enforce tool or sandbox
permissions. The skill-authoring playbook retains its skill/playbook authoring trigger without expanding into
native subagent configuration authoring.

For skill-local delegation, authors SHOULD route the child to its assigned absolute role path and first read,
with a goal, relevant sources, read/write boundaries, permitted actions, stop condition and expected return.
Authors SHOULD name the subagent type per role or assignment: `role-worker` by default
(`CAP-DIST-agent-projections`), the host's general subagent (`general-purpose` on Claude Code) for a role that needs
a capability outside the `role-worker` tool list, and the skill's own delegation for a child that holds commit
authority or worktree ownership, such as adaptive-dev's implementer role on the `implementer` subagent. A missing
`role-worker` stops that delegation with its cause reported, never a runtime fallback (`ADR-role-worker-subagent`,
`ADR-generic-subagents-in-docs-bundle`, `ADR-essential-delegation-package`). Test: `packages/devkit-agt/tests/integration/bundles/authoring/test_bundle.py`.
Authors SHOULD specify fresh context without parent conversation inheritance where supported and report the
limitation otherwise. Unavailable delegation or permissions leave explicit missing coverage. Review checks these
semantic criteria; authoring bundle tests check distribution, self-containment and size.

The single `development-pointer` line directs the Host to resolve a new task with `uv run devkit config task-approach`, whose
result carries the project default, to distinguish explicit new entries from ordinary work and to verify the original
choice on continuation. It preserves SDD context and
intake discovery even if the skill body is missing, with a stop for missing prerequisites. Adaptive work uses
its own guidance and independent checks without implicit SDD records.

### 4.4 Skills

| Skill | Purpose | Commands it runs (under `devkit spec`; `docs ...` under `devkit docs`) |
| --- | --- | --- |
| `spec` | Entry router: classify the work, run Backlog (direct acceptance and session reclassification of a draft included) and inline Planning, raise the depth and close, drive the workflow; first runs intake playbook discovery with devkit's `devkit playbook search` (principle 7). | `policy`, `new`, `proposal new`, `proposal check`, `proposal accept`, `proposal handoff` |
| `spec-next` | Orientation: diagnose work under way; when idle, filter queued drafts by direct prerequisites on one local base snapshot, then rank by repository milestone, priority and size, offering Planning, a direct acceptance or a session reclassification. | `policy`, `docs list spec\|proposal\|feedback`, `proposal padr`, `proposal accept --check`, `proposal accept-plan`, `proposal handoff` |
| `spec-specify` | Write `spec.md` (feature or bugfix reference); creates the bundle with `devkit spec new`. | `new`, `docs list spec`, `docs list --file`, `docs refs --direction in`, `policy` |
| `spec-plan` | Write `plan.md`: design, interfaces, verification plan. | `docs refs --direction in`, `docs choices` |
| `spec-tasks` | Write `tasks.md` with `_Boundary:` and `_Requirements:`. | `docs list spec` |
| `spec-review` | Verify the change against the spec, the diff and the checks before completion. | |
| `spec-ux-review` | Run by the `ux-reviewer`: walk each linked use case through drafted screens and score each screen on six rubric items with evidence, before code, without severity, at most two rounds (`ADR-ux-screens`). | |
| `spec-sync` | Reconcile the change into the Living Spec and resolve `reconcile.md`. | `docs list --file`, `docs refs`, `docs choices`, `proposal new` |
| `spec-integrate` | Prepare integration: conflicts, re-verification, reconcile confirmation and cumulative check; obtain Host conversational approval, then run `devkit integration integrate` and recover from observed Git or PR state; clean up. | `policy`, `scope sweep`, `proposal prune` |
| `spec-delegate` | Delegate to a role contract as the `activity-effort` asks, compare HEAD, index and working-tree snapshots before and after a support role, record its envelope (none for a Backlog role), validate a worker's committed range and handle its questions and problems. | |
| `spec-review-proposal` | Review a committed proposal and all PADRs; preserve exclusive Planning ownership during refinement, commit/review changes, present findings for approval and run the acceptance, landing and handoff sequence. | `proposal report`, `proposal accept-plan`, `proposal handoff` |
| `spec-orchestrate` | User-invoked `orchestrated` mode per activity: one-shot Planning and Development workers in their own worktrees, the Host keeping preparation, validation, questions, problems and integration; a plain instruction returns to `direct`. | `new`, `proposal accept-plan`, `scope collect` |
| `spec-rule` | Author or tune a project rule for `devkit rules` in the project's own bundle. | |
| `spec-feedback` | Record and sweep feedback observations (`specs/<YYYY-MM>/feedback/`), after looking up existing feedback of every status. | `docs search`, `docs list feedback`, `docs resolve`, `policy` |
| `spec-entrypoints` | Derive capability and use case entrypoints from spec bundles, review and apply them. | `entrypoints derive`, `docs list capability` |

Each skill keeps its references under `<skill>/references/`; each reference names the moment to read it (principle 5).

### Delegation evidence and integration responsibilities

The Host payload names necessary official-documentation reads separately from external-service mutations; it grants
no blanket network or sandbox exception. When workers cannot read the sources, the Host provides verified evidence.
Design-critical facts that remain unverified are exposed as problems or questions, not settled design.

For intended moves or deletions, the Host checks ID references and path links before delegation and grants exact
link-repair-only document paths. Unexpected repair targets require narrow boundary expansion before editing.
Workers retain their strict write boundaries.

For changed bundle sources, the Host runs `devkit sync` in the source worktree and commits tracked outputs before
approval. A local conflict-free moved target needs no source base merge; Git conflicts or `ff-only`/PR ancestry
refusals require source preparation and re-verification. Generated conflicts may be seeded and disclosed.
After landing, the Host synchronizes dependencies in a fresh process, synchronizes bundles, regenerates stale
tracked artifacts and commits before final checks (`ADR-post-merge-verification`).

### Host scope observation

Before scheduling or reconstructing parallel work, the Host uses `devkit spec scope collect`, which reads creation
snapshots, `plan-*`/`dev-*` refs and accessible worktrees in one run. Fetch is explicit and separate from observation. The Host reads evidence by horizon: units whose `current`
evidence overlaps run sequentially, except on a path whose evidence is `observed` only for both units and that each
unit's handoff commit changed but no later commit of that unit touched: such a path is integration-conflict evidence,
resolved during integration in overlap order and named in no worker payload as a write target. A pair with only `future` evidence (a Planning unit's declared or candidate
paths) does not serialize Planning runs. Before a handoff the Host treats a unit's `future` evidence as `current`,
so units whose `future` evidence overlaps are handed off and integrated sequentially. Partial coverage and unknown
attribution inform both choices, never prove independence, and grant or refuse no write.

The contract, including registration duties and visibility limits, is CAP-COLL-work-scope-registry; the rationale
is ADR-host-owned-scope-observation and `ADR-collect-only-scope-observation`. Source assets are `spec-tasks`, `spec-sync`, `spec-delegate/references/worker.md` and `spec-orchestrate`.

Repository, final landed and orchestrated-mode verification: `CAP-DLV-delivery-workflows` section 4.8.

Feedback capture policy: `CAP-DLV-project-policy`.

### 4.5 Playbooks

| Playbook | Procedure |
| --- | --- |
| `brownfield-adoption` | Adopt spec-driven delivery in a repository that already has code and docs: install, take the baseline, contain legacy Markdown under `docs/reference/materials/_legacy/` and record any deferral as a commented `.devkit/config.toml` entry the user decided, then migrate legacy content through normal work. |
| `sdd-baseline` | Verify the user-selected retained adaptive-development product through current documents, implementation and actual checks, then activate SDD under an exact-effects user decision; package selection is preparation, not activation (`CAP-DLV-sdd-baseline-adoption`). |
| `feedback-hygiene` | Triage open feedback in one batch: group by target, order by severity and recurrence, promote to rules, playbooks, decisions or spec work, or dismiss or forward, with the user's decision; above 5 open items, on a host that runs it natively, the read-only `triage` role groups and recommends from a clean checkout. |
| `adr-consolidation` | Consolidate related approved ADRs into replacement ADRs that keep the retired IDs as aliases, without changing any decision (`ADR-decision-ledger`). |
| `feedback-consolidation` | When invoked or confirmed by the user, delete eligible resolved feedback, including resolved consolidated records and aliases. Consolidate promoted, dismissed and forwarded feedback into per-area, same-status records with aliases. Protect current references, incomplete work, unmerged branches, invalid files and materials. Verify status and fidelity for consolidated outcomes (`ADR-feedback-lifecycle-ledger`). |

Document templates and the docs skeleton: `CAP-DOCS-docs-bundle` section 4.

### Host-approved CLI integration

After checks, review, reconcile and the final report, the agent asks the Host for conversational approval and then
runs `devkit integration integrate`. The CLI revalidates Git identities and retained approval policy and derives automatic
authority only from that base's policy. The Host runs branch checks with the source runtime and final checks after
synchronizing the landed runtime in fresh processes. It accepts no approval token and persists no lifecycle request. Local
and pull-request routes are explicit; after interruption, inspect Git or remote PR state and rerun only against
the observed state. Approval is never inferred from a successful prepare or a prior process result.

Repository Backlog, milestones, next work and direct unit prerequisites: `CAP-DLV-backlog-and-milestones`.

## Approach-aware SDD entry

Resolve each new request once through `devkit config task-approach`. Keep the returned task object with
the project, original request and active work before dispatch. Include the Unit and worktree when assigned.
Apply SDD discovery and classification at new SDD intake. Orientation, a skill match and an existing
proposal establish no choice. Explicitly bound history retains its checks under either default.

Carry that identity through Host resume notes, worker and Git operator assignments, depth changes and the
proposal-to-spec rename. Before further actions, including workflow records, Git effects and final checks,
match the live request independently and continue with all attributable evidence and no selector.
Stop on ambiguity. Recover lost evidence, including for a record-free session. Reserve legacy origins for
work predating selection. Retire the task at completion. The Host checks readiness of devkit-development, selected
and synchronized development and docs assets, workflow, roles, templates and commands before their use.

An explicit `/discovery` invocation is not development intake: the spec router runs no playbook discovery,
classification or Unit creation. It follows `CAP-DLV-idea-discovery`; later implementation starts as ordinary intake.

An explicit `/deep-research` invocation is not development intake: the spec router runs no playbook discovery,
classifies it into no depth and creates no Unit for it, and work the research later informs starts as ordinary
intake. A proposal, spec or ADR cites research retained outside it by its `MAT-<slug>` ID in a code span and never
copies it into a proposal's `materials/` (`ADR-adaptive-development-and-research`).

The `development:core` entry, its roles and current context: `CAP-DLV-adaptive-development`.

The `deep-research:core` entry and its roles: `CAP-DLV-deep-research`.
