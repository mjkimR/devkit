---
id: CAP-DIST-essential-bundle
title: Essential Bundle
summary: "The essential bundle defines presets, generic subagent placement, orchestration and opt-in skills for learning, Knowledge curation on request and documentation review with separate fixes and decisions. Subagent projection, role contracts and code sweep behavior belong elsewhere."
area: distribution
status: active
entrypoints:
  - bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/
  - bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/bundle.toml
  - bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/orchestration.md
  - bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/subagents/
  - bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/
  - bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/moonshot.md
  - bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/kit-moonshot/SKILL.md
  - bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/kit-skillify/SKILL.md
  - bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/kit-knowledge/SKILL.md
  - bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/kit-docs-enrich/SKILL.md
created_at: 2026-12-11
usecases:
  - UC-run-a-maintenance-sweep
---

# [CAP-DIST-essential-bundle] Essential Bundle

## 1. Summary

The content-only `devkit-essential` wheel registers `essential`, which carries generic delegation assets
without document rules or a runtime dependency (`ADR-essential-delegation-package`). Its default `subagents` preset
deploys the five generic subagents and managed orchestration and moonshot guidance. Its opt-in `skills` preset
projects user-invoked skills including `kit-orchestrate`, `kit-moonshot` and `kit-skillify`.
With `kit-knowledge` a developer requests curation from the conversation or designated Materials.
With `kit-docs-enrich` a maintainer can find and selectively fill gaps in existing guidance.
With `kit-skillify` a developer creates an independent repository skill from experience, requirements or both,
and chooses whether it reviews its work for improvements.
The `kit-moonshot` skill calls the `moonshot-designer` subagent. Other workflows can use the same designer and guidance independently.
devkit-docs and devkit-catalog depend on the wheel with an exact pin
(`CAP-DIST-content-packages`), so every docs, development or catalog installation also receives
`essential:subagents`.

Scope: all
Applies: global/intent/bundle-placement

Scope: all
Applies: global/intent/essential-skill-invocation

Scope: all
Applies: global/intent/skill-learning

Scope: all
Applies: global/intent/docs-knowledge

## 2. Scope and Boundary

- **In-Scope**: the `essential` bundle's registration and presets, the placement of the generic subagents, the
  orchestration stance document and the contents of the `kit-orchestrate`, `kit-moonshot`, `kit-decision-brief`, `kit-review-triage`,
  `kit-polish-skill`, `kit-retro`, `kit-product-review`, `kit-skillify`, `kit-knowledge` and `kit-docs-enrich` skills and the shared moonshot guidance.
- **Out-of-Scope**: generic subagent projection, host settings and contract text (`CAP-DIST-agent-projections`), the
  `kit-code-sweep` skill's sweep behavior (`CAP-DLV-maintenance-sweep`), the wheel's dependency position
  (`CAP-DIST-content-packages`) and the spec and adaptive workflows that read the stance document
  (`CAP-HARN-agent-guidance`), and the mechanics of user-global installation (`CAP-DIST-global-scope`); this
  capability owns only which essential assets are eligible for it.

## 3. Business Rules and Policies

1. **Essential bundle**: The `devkit-essential` wheel MUST register the `essential` bundle with `auto_select = true`
   and `default_preset = "subagents"`, and MUST declare no runtime dependency.
   Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_essential_bundle.py`.
2. **Subagents preset**: WHEN a project syncs `essential:subagents`, devkit MUST deploy the generic subagents
   `role-worker`, `scout`, `reviewer`, `implementer` and `moonshot-designer` with the stance at
   `.devkit/managed/essential/orchestration.md` and the five pattern files under
   `.devkit/managed/essential/orchestration/`, deploy `.devkit/managed/essential/moonshot.md`, project no skill, add no line to the root `AGENTS.md` guidance block
   and require no context load.
   Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_essential_bundle.py`.
3. **Skills preset**: WHEN a project selects `essential:skills`, devkit MUST project the skills `kit-orchestrate`, `kit-moonshot`,
   `kit-decision-brief`, `kit-code-sweep`, `kit-review-triage`, `kit-polish-skill`, `kit-retro`, `kit-product-review`, `kit-skillify`, `kit-knowledge` and `kit-docs-enrich`, each with
   `invocation = "user"` and `context_prerequisite = false`. The default selection MUST NOT include them.
   Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_skills_preset.py`.
4. **Orchestration stance wording**: The orchestration stance document MUST name no skill and use no spec term (Unit,
   wave, envelope), and MUST contain the anchor phrases "keep the plan and decisions", "delegate exploration, edits,
   tests, research and review to subagents", "launch independent tasks together", "conclusions, not file dumps", "as
   finely as disjoint write scopes allow", "never share a file to modify" and "wait for its result".
   Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_essential_bundle.py`.
5. **Orchestration stance scope**: The orchestration stance document MUST state, before its stance, that an agent
   another agent started follows its assignment and contract, delegates only where they allow it, orchestrates only
   when they make it split and dispatch work and keeps their sequencing, scope, delegation and depth limits over the
   stance, and that an agent working with the user directly orchestrates the current task, and MUST contain the
   anchor phrases "If another agent started you", "follow your assignment and contract", "make you split and dispatch
   work", "their limits bind over this stance" and "If you work with the user directly, orchestrate the current
   task".
   Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_essential_bundle.py`.
6. **One stance source**: The `kit-orchestrate` and `kit-moonshot` skills MUST carry the shared orchestration stance.
   Where the manifest cannot deploy one source twice, tests MUST verify byte parity with the bundle stance
   and its linked patterns.
   Tests: `bundles/devkit-essential/tests/integration/bundles/essential/test_orchestrate_skill.py` and
   `bundles/devkit-essential/tests/integration/bundles/essential/test_skills_preset.py`.
7. **Orchestrate routing**: The `kit-orchestrate` skill MUST add to the stance a roster of the five generic subagents and
   routing by task type:
   - parallel read-only `scout` calls, one question each, for answers the coordinator needs to decide, split work or
     answer the user
   - one `implementer` for the investigation, fix and check of a defect whose cause is unknown
   - `implementer` instances on disjoint write scopes with local checks for a non-trivial change, after any shared
     interface is settled, and an `implementer` for each small or non-code edit
   - `role-worker` with the exact command and no source edits for standalone tests
   - `reviewer` with the material, its revision and the criteria for a requested review or independent verification
   - `moonshot-designer` with a repository-free brief on request or at a major design fork

   Each file has one owner at a time. Independent assignments use fresh contexts where supported and disclose shared
   context otherwise. Handoffs pass only permitted inputs, actions, boundaries, stop conditions and return
   requirements.
   Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_orchestrate_skill.py`.
8. **Code-reviewer role**: WHEN `kit-review-triage` delegates review, it MUST assign read-only reviewers independent
   of the author and keep fixes separate from evidence collection.
   Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_explicit_skills.py`.
9. **Missing generic subagent in orchestrate**: IF a generic subagent the `kit-orchestrate` skill routes to is not
   available on the host, THEN the skill MUST direct the agent to give the work to another available subagent under
   the same boundaries, to tell the user what changed and to claim no isolation or independence the replacement lacks.
   On a host without subagents it MUST direct the agent to work directly and say so.
   Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_orchestrate_skill.py`.
10. **Caller contract in descriptions**: Each generic subagent's `description` MUST state, in at most two sentences,
    when to select it and the brief inputs its caller supplies or withholds: `implementer` an assigned write scope and
    a verification command, `role-worker` a role file's absolute path or a multi-step assignment, `scout` and
    `reviewer` a read scope and evidence criteria, `moonshot-designer` no repository paths, code or rules.
    Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_generic_subagents.py`.
11. **Self-contained skills**: Each skill of `essential:skills` MUST resolve its references and roles relative to its
    own `SKILL.md` and MUST run in a repository without `.devkit/`.
    Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_explicit_skills.py`.
12. **Decision brief**: The `kit-decision-brief` skill MUST run only on explicit user invocation and MUST ship its
    `roles/challenger.md` as a skill-local role.
    Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_explicit_skills.py`.
13. **Review triage**: Only on explicit user invocation, `kit-review-triage` MUST deduplicate and independently grade
    supplied, directly reviewed or delegated findings from evidence regardless of incoming labels, reporting
    reachable defects and broken contracts as `P1`, correctness hazards or maintenance issues with a clear
    payoff and a low-complexity fix as `P2` and qualifying suggestions as optional `P3`.
    Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_explicit_skills.py`.
14. **Polish skill**: The `kit-polish-skill` skill MUST run only on explicit user invocation, create its scratch directory
    with `mktemp -d`, apply the repository's `authoring` rules when that bundle is installed, and, WHERE the target
    skill sits under `.devkit/managed/` or a projected skill root, edit nothing and point at its source bundle or
    `devkit override`.
    Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_explicit_skills.py`.
15. **One-sync upgrade**: WHEN a project synchronized with a `devkit-docs` release that shipped the generic subagents in
    `docs:core` syncs after upgrading to a release with `devkit-essential`, the first `devkit sync` MUST complete
    without a conflict error, project the former `moonshot` agent as `moonshot-designer`, keep the other
    subagents at their native paths and remove each unmodified superseded
    copy under `.devkit/managed/docs/subagents/` and `.devkit/managed/docs/skills/orchestration/` and the projected
    `orchestration` skill directories; a hand-modified
    copy stays in place with an `ORPHAN_LEFT` notice, and an override left at
    `.devkit/overrides/docs/subagents/<subagent>.md` no longer applies and sync reports `OVERRIDE_ORPHANED` naming
    `docs:<subagent>`.
    Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_one_sync_upgrade.py`.
16. **Global eligibility of the essential assets**: The `essential` bundle MUST declare `global_eligible = true` on the
    skills of `essential:skills` (including `kit-product-review`) and the five generic subagents of `essential:subagents`,
    and no such key on the stance or pattern documents. Each marked body MUST work without `.devkit/` or a
    project document (a conditional mention is allowed), so a user-global selection of either preset installs them
    (`bundles/devkit-essential/tests/integration/bundles/essential/test_global_eligibility.py`).
17. **Optional review evidence**: WHEN neither higher grade applies, `kit-review-triage` and its reviewers
    MUST admit `P3` only for a reachable use at `file:line` with code evidence of a local ambiguity or unnecessary
    step and a low-risk, behavior-preserving local fix, excluding speculative guards, unreachable cases, style,
    taste, formatter or linter checks and padding.
    Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_explicit_skills.py`.
18. **Reviewer return**: A delegated `kit-review-triage` reviewer MUST return each candidate with grade,
    `file:line`, trigger or evidence and a minimal fix, or report no findings.
    Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_explicit_skills.py`.
19. **Bounded review rework**: WHEN an initial `kit-review-triage` pass finds a verified `P1` and fixes a `P1` or
    `P2`, it MUST run one follow-up on the fixes, stopping after at most two rounds.
    Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_explicit_skills.py`.
20. **Remaining suggestions**: WHEN review ends, `kit-review-triage` MUST present each surviving `P3` once
    across rounds.
    Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_explicit_skills.py`.
21. **Triage follow-up**: WHEN re-reviewing fixes, `kit-review-triage` MUST account for each prior finding as
    resolved or unresolved with location evidence and, after independent grading, retain as open only unresolved
    prior findings and fix-introduced `P1` regressions, excluding new `P2`, new `P3` and unrelated findings.
    Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_explicit_skills.py`.
22. **Triage summary**: The `kit-review-triage` skill MUST open with
    `Summary: P1: <n>, P2: <m>, P3: <k> — <verdict>` counting only open findings including zeros, with nonempty
    sections in severity order, evidence for unresolved `P1` and verified fixes separate from filtered counts.
    Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_explicit_skills.py`.
23. **Triage verification**: WHEN checking a local improvement, a direct or delegated verifier MUST return
    evidence confirming or refuting the reachable ambiguity or unnecessary step without receiving or assigning
    a proposed grade, even when the code works correctly.
    Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_explicit_skills.py`.
24. **Direct replies**: The orchestration stance MUST limit its reply preference to agents working directly with
    the user and give explicit user instructions, required formats and artifact-only requests precedence over
    ordinary prose.
    Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_essential_bundle.py`.
25. **Reply content**: The orchestration stance MUST advise leading with the result or uncertainty, retaining
    necessary facts, conditions and risks, matching requested depth and cutting repetition without reducing work
    or verification, and reporting finished and remaining work, checks and limits in work reports with any
    pending user decision last.
    Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_essential_bundle.py`.
26. **Ordinary layout**: The orchestration stance MUST discourage long blocks of prose, allow short answers in
    plain sentences and favor short bullets for several distinct points without requiring a particular marker,
    bold text or a list in every reply.
    Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_essential_bundle.py`.
27. **Language scope**: The orchestration stance MUST preserve task and repository language requirements for
    deliverables without setting or inferring a conversation language or prompting the user to choose one.
    Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_essential_bundle.py`.

28. **Skill polish verification**: WHEN polishing a skill, the Host MUST compare affected obligations and
    callers with the snapshot, review execution and delegation costs, leave redesigns unapplied and select
    isolated checks by changed decision, reporting static, reused and missing evidence separately.
    Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_explicit_skills.py`.
29. **Skill inspection**: The polish skill MUST provide a read-only standalone check of Markdown sizes,
    trigger fields and local inline links with a manual path for unavailable or incomplete checks.
    Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_polish_check.py`.
30. **Task retrospective**: WHEN explicitly invoked, `kit-retro` MUST review the latest task or supplied focus
    inline, using visible evidence and keeping optional advance observations in conversation only. It MUST
    distinguish defects (P1), proportionate improvements with a clear benefit (P2) and minor friction (P3),
    recommend no change for P3 alone and stop without requesting a decision, writing files or starting work.
    Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_explicit_skills.py` checks the
    instructions. Review only: evidence selection and grading.
31. **Product review**: WHEN explicitly invoked, `kit-product-review` MUST support standalone review in the
    requested mode or the smallest mode that covers the request, without granting authority to delegate or
    implement changes. For broad improvement questions, `discover` is the default.
    - `discover` ranks opportunities and identifies gaps in the evidence.
    - `rethink` compares alternative structures and identifies who takes on displaced work.
    - `expand` identifies a capability worth testing and what it adds or replaces.
    - `validate` recommends accepting, revising or rejecting a supplied proposal and asks for it if missing.
    - `simplify` identifies the smallest coherent design that preserves a viable recovery path.
    - `full` recommends a direction and a reversible sequence of experiments and delivery decisions.

    Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_product_review_skill.py`.
32. **Coordinated product review**: WHILE `kit-orchestrate` coordinates a product review, WHEN the user requests
    alternatives or the review reaches a major design fork, the coordinator MUST test the assumptions of `moonshot-designer`
    alternatives against `scout` evidence, giving `moonshot-designer` only the goal, outcomes and constraints and reporting an
    unavailable role, its replacement and what the replacement lacks.
    Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_product_review_skill.py`.
33. **Product review decision**: WHEN conducting a full review, `kit-product-review` MUST compare the baseline,
    combined design and minimum option on the same typical task and consequential exception through recovery,
    distinguishing observations from assumptions and giving the recommendation, the strongest contrary evidence
    and a test that could reverse the decision.
    Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_product_review_skill.py` checks the
    instructions. Review only: the comparison and judgment.
34. **Review timing**: WHEN implementation finishes, `kit-orchestrate` MUST collect changes and check results
    without initiating code review or rework unless the user, the task or another invoked skill asks for it.
    Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_orchestrate_skill.py`.
35. **Triage fixes**: WHEN invoked without a report-only restriction, `kit-review-triage` MUST apply and verify scoped
    fixes for confirmed `P1` then `P2` in each pass, keeping blocked and unverified fixes open. It MUST then fix a
    confirmed `P3` only when the edit takes a few lines inside the target and alters no behavior, public name,
    contract, documented rule or test expectation, revert it when it makes a check fail or cannot be verified and
    leave every other `P3` unapplied (`ADR-review-triage`).
    Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_explicit_skills.py`.
36. **Triage stop**: WHEN a pass finds no `P1`, `kit-review-triage` MUST stop after any repairs and checks.
    Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_explicit_skills.py`.
37. **Selective pattern loading**: WHEN a coordinator needs a collaboration method, the stance and standalone
    skills MUST support a direct read of one named pattern or selection by decision, without requiring sibling
    patterns or passing the routing instructions to leaf workers.
    Tests: `bundles/devkit-essential/tests/integration/bundles/essential/test_essential_bundle.py` and
    `bundles/devkit-essential/tests/integration/bundles/essential/test_skills_preset.py` check deployed files,
    links and matching copies. Review covers selection and delegation.
38. **Active delegation**: `kit-orchestrate` MUST direct the coordinator to hand off every unit of exploration, edits,
    tests and research whatever its size, to hand off when in doubt and to keep only these actions for itself on a host with subagents
    (`ADR-active-orchestrate-delegation`):
    - the plan, decisions, integration of results and talking to the user
    - the quick lookups it needs to split the task
    - a single trivial action whose brief would take longer than the action, unless the workflow requires delegation or
      independent verification; several in a row are handed off together

    Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_orchestrate_skill.py`.
39. **Unit size**: `kit-orchestrate` MUST direct the coordinator to give dependent steps that need no decision of its
    own between them, such as finding a cause, fixing it and running its check, to one subagent as one unit, and
    to hand off the remaining steps of a chain in order.
    Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_orchestrate_skill.py`.
40. **Early dispatch**: WHEN a task starts, `kit-orchestrate` MUST direct the coordinator to split it before deeper reading
    into units, each one question or one change with its own finish condition, to state in one line what is starting and
    anything a limit removed, and to send all ready handoffs in one message up to the host's limit.
    Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_orchestrate_skill.py`.
41. **Coordination while subagents run**: WHILE subagents run, `kit-orchestrate` MUST direct the coordinator to
    prepare handoffs, integrate results and take on no hands-on unit. A dependent unit starts when its own inputs
    arrive, and conflicting results reach the user as both claims with their evidence.
    Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_orchestrate_skill.py`.
42. **Broader delegation on request**: WHEN the user asks for more active or broader delegation, `kit-orchestrate` MUST direct
    the coordinator to split independent work finer and start more subagents up to the host's limit, each with a distinct
    assignment unless a selected pattern needs competing attempts.
    Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_orchestrate_skill.py`.
43. **Plain invocation**: The `kit-orchestrate` skill MUST define no mode, level or argument syntax. IF no task is given or
    under discussion, THEN it MUST direct the coordinator to ask for one and start nothing.
    Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_orchestrate_skill.py`.
44. **Outside limits**: The `kit-orchestrate` skill MUST state that limits from a parent agent or the active workflow
    override its dispatch steps.
    Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_orchestrate_skill.py`.
45. **Batch comparison**: WHEN a batch of concurrent writers ends, `kit-orchestrate` MUST direct the coordinator to check
    the actual changes against the reported paths and assigned scopes, and SHOULD recommend one comparison of
    worktree, index and HEAD before and after the batch, above all for a writer whose subagent definition does not
    state `Host projection: native.` Readers need no comparison; WHEN something suggests that one wrote, the
    coordinator inspects the current state against the known edits. Uncertain attribution is reported, and a confirmed
    change outside a write scope is a failure.
    Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_orchestrate_skill.py`.
46. **Repair of failed checks**: IF a required check of a change fails, THEN `kit-orchestrate` MUST direct the coordinator
    to hand off a repair with the failure output and SHOULD recommend continuing while attempts make progress, then
    changing the approach, and stopping with a report of what stays broken when that makes no progress either. This
    repair is unfinished work, not the rework that **Review timing** limits.
    Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_orchestrate_skill.py`.
47. **Skill purpose check**: WHEN polishing a skill, the critic MUST state the result a user should observe from an
    ordinary request and report, as an unapplied proposal:
    - a missing trigger, when an agent can follow every line and miss that result
    - an exception to the purpose that covers many ordinary requests or is left to judgment, but not an explicit,
      bounded or deliberately stated one
    - work assigned to a subagent that the main agent keeps because no line says when to hand it off

    The report MUST say that the purpose is at risk while such a proposal stays open and otherwise that it is met, even
    for a clean outcome, or that it was not checked when the run ends before a critique.
    Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_explicit_skills.py` checks the
    instructions. Review only: the critic's judgment.
48. **Leads on request**: WHEN the user asks for leads, as in `with lead`, the orchestration stance MUST direct the
    coordinator to start one `role-worker` as the lead of each independent task, all together up to the host's limit.
    Without that request the coordinator assigns every task directly.
    Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_orchestrate_skill.py`.
49. **Lead depth**: The orchestration stance MUST direct a lead to return only to its coordinator, SHOULD recommend
    that it starts no other lead and that its subagents do not delegate unless deeper nesting clearly helps, and MUST
    let a tighter limit of the active workflow override the request.
    Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_orchestrate_skill.py`.
50. **Lead fallback**: IF a task has no parts worth separate subagents or the host cannot start a subagent from a
    subagent, THEN the stance MUST direct the coordinator to say so in one line and assign that work directly.
    Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_orchestrate_skill.py`.
51. **Lead attribution**: WHEN comparing a batch, `kit-orchestrate` MUST direct the coordinator to treat a lead and its
    subagents as one writer whose assigned paths are the lead's, and as not `native` when the lead may start a writer
    whose status is not `native`.
    Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_orchestrate_skill.py`.
52. **Lead dispatch bounds**: The orchestration stance MUST direct a lead to give subagents that run together disjoint
    write boundaries and to run overlapping parts in sequence, and SHOULD recommend the same course for the repair of
    a failed part as **Repair of failed checks**.
    Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_orchestrate_skill.py`.
53. **Moonshot skill**: WHEN a user selects `essential:skills`, devkit MUST project the globally eligible
    `kit-moonshot` skill for explicit invocation only, without a bundle context load. The skill MUST
    dispatch independent designs to the `moonshot-designer` subagent when available.
    Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_moonshot_skill.py`.
54. **Shared moonshot guidance**: The standalone skill MUST carry a byte-identical copy of the caller guidance
    in `essential:subagents` so workflows can commission a single design without starting a competition.
    Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_moonshot_subagent.py`.
55. **Moonshot brief**: WHEN commissioning a design, the caller MUST set a numeric or structural
    outcome beyond incremental tuning, retain binding constraints and omit the baseline, realistic thresholds
    and conventional solutions except where a fact is binding.
    Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_moonshot_subagent.py`.
56. **Protected experiment**: WHEN commissioning a design, the caller MUST reserve time within budget to test the designer's
    riskiest assumption independently, report blocked tests as unverified and preserve reusable discoveries even on failure.
    For the explicit competition, reserve enough of each experiment assignment to take a viable idea through
    implementation, measurement and revision or to trace and revise a read-only plan, even after another attempt succeeds.
    Tests: `bundles/devkit-essential/tests/integration/bundles/essential/test_moonshot_subagent.py` and
    `bundles/devkit-essential/tests/integration/bundles/essential/test_moonshot_skill.py`.
57. **Moonshot selection**: The skill MUST check for ways to improve the score without improving the outcome
    before locking the evaluation, compare tested attempts using the same fixed check or rubric, report
    incomplete coverage and apply only a complete, independently verified winner within existing authority.
    Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_moonshot_skill.py`.
58. **Moonshot isolation**: The skill MUST keep experiments out of the live workspace and the evaluation
    unchanged, using separate temporary directories with the necessary inputs for authorized edits and
    read-only checks when edit authority or safe isolation is missing.
59. **Moonshot application**: IF applying a verified winner would conflict with live changes or exceed authority,
    THEN the skill MUST leave it as a recommendation.
60. **Moonshot recovery**: WHEN the skill applies a winner, it MUST rerun the fixed evaluation and required
    project checks in place and, on failure, report it and undo only its own application where safe.
61. **Moonshot cleanup**: On every exit the skill MUST record verified partial gains and reproduction steps
    before cleanup, close its workers, remove only its own temporary materials within authority and report
    unfinished cleanup.
    Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_moonshot_skill.py`.
62. **Moonshot coordination**: WHEN a user invokes `/kit-moonshot` alone or with `/kit-orchestrate`, one coordinator
    MUST use the shared stance and design guidance for a single competition, giving Moonshot's roles,
    brief isolation, resource allocation, independent probes, scoring and stopping rules precedence
    over conflicting general advice within the caller's authority and budget.
    Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_moonshot_skill.py`.

### Repository skill capture

In the Skillify rules, “both skills” means `kit-skillify` and each repository skill it generates.
The repository provider owns the generated skill. The conditional setup rule also protects other Essential skills.

63. **Capture entry**: `kit-skillify` MUST start only on explicit user invocation.
    Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_explicit_skills.py`.
64. **Conditional setup**: Essential skills MUST name only tools, paths and skills provided by Essential
    or the host, except for conditional guidance in `kit-skillify` on devkit setup, repository bundle
    distribution and Knowledge use and in `kit-knowledge` on project docs support.
    Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_explicit_skills.py`.
65. **Capture timing**: WHILE the main task is in progress, both skills MUST keep observations
    in conversation until the main work and its checks finish.
66. **Repository procedure**: WHEN drafting from experience, requirements or both, `kit-skillify` MUST generalize
    only to supported repository cases, stating when heuristics apply and omitting one-off details, sensitive
    data and raw logs.
67. **Reuse**: WHEN a repository skill already covers the task, `kit-skillify` MUST reuse it or
    submit its extension for review in place without changing its activation.
68. **Repository setup**: WHEN setup is incomplete, `kit-skillify` MUST guide the developer through
    only the missing devkit, docs and repository content bundle setup within existing permissions.
69. **First capture**: WHEN no local skill matches and the destination is available within scope, `kit-skillify` MUST
    create a skill for explicit use at the repository bundle source from verified work, stated requirements or both.
70. **Required checks**: A generated skill MUST carry its mandatory verification steps in its own
    instructions independently of Knowledge retrieval.
    Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_explicit_skills.py`.

### Knowledge management criteria

71. **Finding eligibility**: WHERE docs support is available, both skills MUST use read-only `knowledge-usage`
    for lookup and the shared `knowledge-writing` criteria for authorized curation
    (`CAP-DOCS-docs-bundle#knowledge-placement`).
72. **Automatic additions**: WHERE authorized to record additions, both skills MUST automatically
    save and report verified nonconflicting additions and simple supplements at the owning source, skipping repeats.
73. **Review candidates**: Both skills MUST set aside conflicting evidence and changed judgments
    for review without automatically revising the affected claim.
74. **Evidence gap**: IF lookup or supporting evidence is insufficient, THEN both skills MUST
    leave the affected finding unsaved and report the gap.
75. **Finding verification**: WHEN a finding changes, both skills MUST verify retrieval of the
    supporting passage and resolution of the exact citation including affected references.
    Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_explicit_skills.py`.

### Applying findings and reviewing changes

76. **Active use**: WHERE Knowledge is available, both skills MUST consult applicable findings,
    including unlinked senses, before a context-dependent choice without saving observations during lookup.
77. **Procedure authority**: Both skills MUST use findings only within choices left open by
    the current procedure and project commitments.
78. **Independent review**: WHERE learning is on, the creator at capture and the independent skill on use
    MUST review actual work once in that session after checks, combining overlapping reviews and skipping review
    when no work ran.
79. **Quiet completion**: WHEN review finds no improvement or gap, both skills MUST finish
    without follow-up questions, commentary or edits about learning, including on repeated evidence alone.
80. **Experience topic**: WHEN enabled review finds a reusable experience with no matching sense, both skills MUST
    place an authorized new finding in the shared `skill-learning` topic.
81. **Simplification**: WHEN considering a safeguard, both skills MUST first consider removing
    obsolete steps or combining redundant ones while retaining mandatory checks.
82. **Review batch**: WHEN enabled review or requested maintenance leaves proposals after any work and checks, both skills
    MUST group evidence conflicts, changed judgments and proposed procedure changes in one request
    showing before and after, evidence, dependencies and cases covered, including simplifications.
83. **Approval**: Both skills MUST leave a proposed change unapplied without specific approval
    covering the current source and every required edit within scope.
84. **Source edits**: WHEN approved and still applicable, both skills MUST apply the authorized
    changes in that session at the owning source, never directly in managed files or projections.
85. **Skill verification**: WHEN a skill changes, both skills MUST verify it in that session
    through source validation, preset checks, sync, sync check, receipt and projection inspection and fresh
    invocation without the creator on an authorized safe fixture.
86. **Report**: WHEN a change is made or blocked, both skills MUST distinguish saved changes and distribution
    checks from evidence for each step, naming unsaved items, unverified results and what would close each gap.
    Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_explicit_skills.py`.

### Selective documentation review

87. **Documentation review entry**: Only on explicit invocation, `kit-docs-enrich` MUST start a selected focus
    immediately, limiting discovery to necessary sources and disclosing unchecked scope.
    Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_explicit_skills.py`.
   Entrypoints: `bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/kit-docs-enrich/SKILL.md`
88. **Reader evidence**: The skill MUST distinguish missing answers, discovery problems, stale guidance and
    unresolved evidence by checking the reader's entry, mode, filters and applicable sources.
    On the selected path it MUST flag untouched starter prompts only where the reader still lacks an answer.
    Intentional empty examples and optional sections alone warrant no finding. Rules 93 and 94 govern filling a gap.
89. **Human choices**: The skill MUST propose Intent only for an attributable human choice covering later cases
    after checking the original terms, replacements and whether a rule already answers the choice and cost.
90. **Reusable findings**: The skill MUST keep verified findings with their matching sense, evidence and limits,
    separate from raw observations and adoption decisions.
91. **Proposal challenge**: The skill MUST challenge concrete proposals with a separate read-only reviewer
    where permitted and available, otherwise disclosing the limitation and performing a second pass itself.
92. **Useful changes**: By default the skill MUST present up to five ranked groups in total, separating
    individually selectable verified fixes with destinations from open questions with each distinct option's
    scope and consequence and a recommendation where supported.
    Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_explicit_skills.py`.
   Entrypoints: `bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/kit-docs-enrich/SKILL.md`
93. **Edit authority**: The skill MUST leave files untouched without selection or prior authorization covering
    the change under the project workflow.
94. **Evidence refresh**: Before editing, the skill MUST recheck the sources, target and authority, preserving
    the governing contract when the implementation is wrong.
95. **Reader verification**: After editing, the skill MUST report checks and the outcome of repeating the lookup
    from the reader's entry with different wording and the original mode and filters.
96. **Unclear review focus**: WHEN invoked without a clear focus, the skill MUST wait for the user's choice
    after asking once in one line with a reasoned recommendation before deep discovery.
    Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_explicit_skills.py`.
   Entrypoints: `bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/kit-docs-enrich/SKILL.md`
97. **Review detail**: WHEN asked about an item, the skill MUST provide its reader question, lookup trace,
    risk, exact source locations and proposed wording within disclosure limits.
    Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_explicit_skills.py`.
   Entrypoints: `bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/kit-docs-enrich/SKILL.md`
98. **Empty documentation review**: WHEN nothing merits upkeep, the skill MUST stop after a brief result
    stating the checked scope and any material limitations.
    Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_explicit_skills.py`.
   Entrypoints: `bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/kit-docs-enrich/SKILL.md`

### Skill creation and learning

99. **Step evidence**: `kit-skillify` MUST distinguish observations, requests and inferred assumptions, marking
    a step verified only with its conditions, passing check and observed result, otherwise unverified with
    prerequisites, verification method and observable pass condition.
100. **Execution authority**: Both skills MUST leave untried work unexecuted without separate authority to run it.
101. **Learning choice**: WHEN creating a skill without a prior explicit choice, after any main work and checks
    and before writing, `kit-skillify` MUST ask once about review, possible Knowledge additions and proposals,
    stating the OFF default.
102. **Recommendation**: WHEN asking about a skill where heuristics, local judgment, trial and error, unverified
    steps or changing conditions make review useful, `kit-skillify` MUST briefly recommend ON with a specific reason.
103. **Saved choice**: `kit-skillify` MUST include review instructions and their call in a new skill only for
     explicit ON and omit them otherwise.
104. **Existing skills**: Upgrading `kit-skillify` MUST leave existing skills unchanged.
105. **Later choice**: Both skills MUST follow the existing skill's instructions without a learning prompt
     on reuse or execution, changing the choice only through an approved source edit.
106. **Learning off**: WHILE learning is off, both skills MUST skip automatic review, its Knowledge writes and
     its proposals at creation and use, including through ordinary curation, preserving requested maintenance.
107. **Skillify permissions**: Both skills MUST supply only read permissions to Knowledge lookup and only
     existing scoped curation authority to enabled review after work and checks.
108. **Unverified proposals**: Both skills MUST keep proposed steps and assumptions out of Knowledge
     until verified with supporting evidence.
     Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_explicit_skills.py`.

### Knowledge on request

109. **Knowledge entry**: Only on explicit invocation, `kit-knowledge` MUST use experience from the current
     conversation or user-designated Materials to curate findings under `CAP-DOCS-docs-bundle#knowledge-cue`
     within existing project authority, even when installed globally.
110. **Knowledge support**: IF docs support or citable evidence is missing, THEN `kit-knowledge` MUST report
     the gap without editing Knowledge.
     Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_explicit_skills.py`.

### Intent during documentation review

111. **Recurring choice discovery**: After checking relevant evidence and prior decisions within the selected
     focus, `kit-docs-enrich` MUST proactively ask about unresolved priorities that could materially change future
     work even when behavior is clear, skipping settled cases, minor details and Knowledge-only reviews.
112. **Intent interview**: Within the ranked review the skill MUST ask one question at a time, starting with
     the broadest consequential choice and pruning follow-ups after each reply.
113. **First round**: The skill SHOULD limit the first round to three questions including follow-ups.
114. **Decision context**: The skill MUST briefly explain the situation, stakes, each option's effect and who
     bears its cost, giving reasons for a supported recommendation or naming the missing grounds.
115. **Interview skips**: The skill MUST accept a free answer or a skip for an item, a topic or the whole
     interview, respecting that scope for the rest of the review.
116. **Answer boundaries**: The skill MUST use only explicit terms for future cases even from partial answers,
     treating silence, skips and discretion as settling no priority and an answer alone as granting no edit authority.

### Choice scope

Scope: all
Applies: global/intent/orchestration-purpose

Subject: delegation
Scope: explicit
Choice: #active-delegation
Choice: #unit-size
Basis: `ADR-active-orchestrate-delegation` governs explicit orchestration on a host with subagents.

Scope: explicit
Applies: global/intent/explicit-delegation

## 4. Interfaces and Data Contracts

Resolve `orchestration/<name>.md` relative to the stance or standalone skill. A named method takes priority even for
simple or sequential work. Skip loading when no method is named or needed for such work. Use `parallel-lanes` for independent work, `builder-verifier` for independent verification,
`best-of-n` for measurable competition, `council` for proposals requiring judgment and `review-lenses` for
distinct review concerns. The active workflow retains its permissions, roles and stopping conditions.

| Selection | Deploys |
| --- | --- |
| `essential:subagents` (default, auto-selected) | `role-worker`, `scout`, `reviewer`, `implementer`, `moonshot-designer`; `.devkit/managed/essential/orchestration.md` and the adjacent `orchestration/` directory, plus `.devkit/managed/essential/moonshot.md` |
| `essential:skills` (opt-in) | `kit-orchestrate`, `kit-moonshot`, `kit-decision-brief`, `kit-code-sweep`, `kit-review-triage`, `kit-polish-skill`, `kit-retro`, `kit-product-review`, `kit-skillify`, `kit-knowledge`, `kit-docs-enrich` |
| `essential:all` | both presets; `all` is the built-in selection, not a declared preset |

Invoke `/kit-knowledge` or `$kit-knowledge` in Codex with an optional focus or material ID.
The skill can create, supplement or correct a finding. Conversation alone supplies no citation.
Selecting the preset enables no automatic curation.

Invoke `/kit-docs-enrich [focus]` or `$kit-docs-enrich [focus]` in Codex.
Choose a kind such as Intent or Knowledge, drift, an area, path or question, or combine them.
A deliberate broad pass samples one consequential path. With no clear focus, choose once before the review starts.
The skill works without project documents or tools. Projects with devkit docs use the conditional lookup guide.
A Knowledge focus requests lookup only (`CAP-DOCS-docs-bundle#knowledge-cue`).

The reply gives scope and counts, short numbered fixes and questions requiring judgment.
An Intent interview counts each reader problem once, even with a fix. Further rounds wait for interest.
Pending decisions stay visible even when fixes rank higher. The reply notes omitted groups and material limits,
including what missing evidence prevents checking. Ask for details by item without authorizing edits.
“Apply all” selects only the displayed fixes. Include or exclude individual numbers even within a group.
Answering a question selects no fixes. A prior grant covers only matching edits under the project workflow.

Invoke `/kit-skillify` or `$kit-skillify` on Codex with the current task, a named focus, requirements or both
experience and additions. A global creator still writes only to the repository source.
Without verified work or stated requirements, the creator reports the missing input and saves no new skill.
The procedure includes its trigger, inputs, supported cases, steps with evidence, branches, required checks
and success criteria. A requested performance comparison can specify two timings under matching conditions
without claiming a speedup. A successful sync or fixture run cannot verify an untried real step.

An existing match includes unselected bundle sources. A refusal leaves that source in place.
For an approved edit to an unselected skill, verification uses an authorized isolated fixture, preserves
selection and reports the live projection gap. If no fixture is available, the skipped checks stay visible.
For a new skill the developer has an opportunity to answer. Silence, an unclear answer or a recommendation
alone leaves learning OFF. A setup retry retains the choice without repeating the question.
With ON and requirements alone the first review follows actual use. Adding or removing the review and
its call changes the saved choice. Verification covers local references, mandatory checks and an unaffected
case. Loading alone confirms only discovery and access. A retry resumes incomplete distribution checks.
A simple supplement adds evidence or a separately verified case while preserving existing claims, limits and actions.
A finding cites a supporting passage under `CAP-DOCS-document-model#evidence-coverage`.
A glossary citation includes the entry key. Inspect the affected incoming citations even when the page is searchable.
A developer can accept independent proposals separately. A declined or stale dependency blocks its dependents.
Skipped changes leave the completed work intact and trigger no second decision round.

With no argument, `/kit-moonshot` uses the current task or asks for one. By default, each round compares two distinct conventional
hypotheses with one independent design and a separate experiment. The default limit is two rounds.
Use the strongest selectable reasoning within budget for design and implementation regardless of the odds.
Select one compliant design per designer. The same experimenter tests its riskiest assumption, builds
a viable candidate in isolation and revises it against observations. For read-only work, trace cases,
seek counterexamples and replay the revised plan. Stop a disproved approach or noise-only tuning.
A verified refutation counts as a tested attempt. A positive assumption test alone establishes no winner.
A plan can win a design comparison only. A working fix needs a full evaluation.

Deeper exploration defaults to two conventional attempts and two designers for up to three rounds.
Each user-specified count replaces the corresponding default, even above the deeper preset.
Each designer gets a distinct challenge and a separate experimenter. Three conventional attempts and five
designers therefore require thirteen assignments per round. Start a designer in the first batch.
Queue work beyond the concurrency limit. Under a tighter total budget, reduce unspecified settings first,
preserving one probe per designer and independent scoring. If explicit requirements conflict, follow
the user's stated priority within binding limits or ask once before dispatch for a feasible choice.

Tighter budgets and permissions apply throughout. With no edit authority, compare cases read-only.
Report the baseline, evidence, differences and reusable mechanisms. A missing tested side prevents
declaring a winner. A maximum allows early stopping on verified success. An exact round count keeps
the search open to fresh hypotheses after success. Stop at the requested count, a binding limit or
exhaustion of useful evidence. Explain any shortfall and rank verified candidates across all rounds.
Break ties within noise by lower risk then lower cost. Leave unresolved ties unapplied.
At the cap, request a new budget only for a concrete experiment that could change the result. Include its cost.

The bundle ships no root `AGENTS.md`, instruction, guidance fragment or `context_documents` directory.
`[presets] essential = false` opts the bundle out; delegations that assign a generic subagent then stop with a report
(`CAP-DIST-agent-projections`), except in `kit-orchestrate` (`CAP-DIST-essential-bundle#missing-generic-subagent-in-orchestrate`).

Role keys and host-setting overrides of the generic subagents moved with them, with no alias:

| Before | Now |
| --- | --- |
| `[subagents.roles."docs:<subagent>"]` | `[subagents.roles."essential:<subagent>"]` |
| `.devkit/overrides/docs/subagents/<subagent>.md` | `.devkit/overrides/essential/subagents/<subagent>.md` |

A project that keeps the old role key fails `devkit sync` until it renames the key; an override left under the old
path is an orphan until moved.

For the designer, use `essential:moonshot-designer` and `subagents/moonshot-designer.md`.
The skill asset is `essential:kit-moonshot`.

Before selecting `essential:skills`, check for a user-global skill that can shadow the project copy.

1. For each host the project uses, look for a directory named after a skill of the preset in the host's user-global
   skill directory: `~/.claude/skills/` for Claude Code, `~/.agents/skills/` for Codex and
   `~/.gemini/config/skills/` for Antigravity (`CAP-DIST-global-scope`).
2. If one exists, name its path to the user, who removes it, renames it or accepts the shadowing.

The `GLOBAL_SKILL_OVERLAP` notice of `devkit sync` and `devkit status` covers only skills that the global receipt
records, so it does not replace this check.

### Skill polish evidence

For a listing change, compare a positive match and a near-miss. For an explicit-only skill, use supported
and out-of-scope invocations. Exercise changed execution branches in fresh contexts for each version,
including recovery when affected. Report uncovered decisions and distinguish dry runs from observations.
Wording alone permits static comparison when no other behavior check applies.

The bundled `scripts/inspect_skill.py` accepts a skill directory and emits stable Markdown sizes,
trigger field lengths and local link findings for supported input. Exit `0` indicates a clean inspection,
`1` indicates reported defects even alongside manual checks, and `2` indicates incomplete inspection
without reported defects. Resolve every manual check regardless of exit status. Inspect complex syntax
outside the helper's coverage by hand. These results cannot establish semantic equivalence.
