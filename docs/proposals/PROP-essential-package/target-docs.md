---
id: PROP-essential-package-target
title: Target Living Spec Structure for PROP-essential-package
status: draft
proposal: PROP-essential-package
created_at: 2026-12-11
# The Living Spec files this proposal changes, one "- file: <workspace-relative path>" each;
# devkit spec scope collect reads them as future evidence once the proposal has a plan-* source.
targets:
  - file: docs/capabilities/distribution/CAP-DIST-essential-bundle.md
  - file: docs/capabilities/documents/CAP-DOCS-docs-bundle.md
  - file: docs/capabilities/distribution/CAP-DIST-agent-projections.md
  - file: docs/capabilities/distribution/CAP-DIST-content-packages.md
  - file: docs/capabilities/distribution/CAP-DIST-sync-and-transactions.md
  - file: docs/capabilities/distribution/CAP-DIST-context-and-playbooks.md
  - file: docs/capabilities/delivery/CAP-DLV-maintenance-sweep.md
  - file: docs/capabilities/delivery/CAP-DLV-delivery-roles.md
  - file: docs/capabilities/delivery/CAP-DLV-adaptive-development.md
  - file: docs/capabilities/delivery/CAP-DLV-proposal-planning.md
  - file: docs/capabilities/delivery/CAP-DLV-delivery-workflows.md
  - file: docs/capabilities/delivery/CAP-DLV-design-exploration.md
  - file: docs/capabilities/delivery/CAP-DLV-uiux-improvement.md
  - file: docs/capabilities/delivery/CAP-DLV-deep-research.md
  - file: docs/capabilities/delivery/CAP-DLV-idea-discovery.md
  - file: docs/capabilities/delivery/CAP-DLV-sdd-baseline-adoption.md
  - file: docs/capabilities/harness/CAP-HARN-agent-guidance.md
  - file: docs/capabilities/harness/CAP-HARN-command-design.md
  - file: docs/capabilities/traceability/CAP-TRACE-code-entrypoints.md
  - file: docs/capabilities/documents/CAP-DOCS-document-model.md
  - file: docs/usecases/governance/UC-run-a-maintenance-sweep.md
  - file: docs/usecases/governance/UC-keep-the-living-spec-consistent.md
  - file: docs/usecases/delivery/UC-plan-and-hand-off-a-proposal.md
  - file: docs/usecases/delivery/UC-extend-adaptive-development.md
  - file: docs/designs/delivery/DESIGN-adaptive-extension-schema/design.md
  - file: docs/architecture/ARCH-04-1-ecosystem-boundaries.md
  - file: docs/architecture/ARCH-04-delivery-strategy.md
  - file: docs/architecture/ARCH-05-1-containers.md
  - file: docs/architecture/ARCH-05-2-components.md
  - file: docs/architecture/ARCH-07-deployment.md
  - file: docs/development/reference/distribution.md
  - file: docs/development/reference/adaptive.md
---

# [Blueprint] PROP-essential-package: Target Living Spec Structure for Extract devkit-essential Subagents and Core Explicit Workflow Skills

This document defines the target blueprint of the Living Spec changes proposal PROP-essential-package makes if it is
accepted, its capability rule drafts included. It represents a hypothesis plan subject to adjustment during
implementation. Upon handoff, it is copied into specs/ to serve as a baseline for plan.md boundaries and reconcile.md
targets.

Drafts marked "pending q<N>" change with the answer to that question of the first Planning turn's `worker` envelope.

---

## 1. System Capabilities Plan (docs/capabilities/)

### New Essential Bundle capability (docs/capabilities/distribution/CAP-DIST-essential-bundle.md)

A new active capability, title "Essential Bundle", owning the `essential` bundle of the `devkit-essential` wheel:
its presets, the five generic subagents' placement, the orchestration stance document and the five user-invoked
skills. Generic subagent projection and contract rules stay in `CAP-DIST-agent-projections`; the sweep's behavior
stays in `CAP-DLV-maintenance-sweep`. Entrypoints: `packages/devkit-essential/src/devkit_essential/bundles/essential/bundle/`.

- **Essential bundle**: The `devkit-essential` wheel MUST register the `essential` bundle with `auto_select = true`
  and `default_preset = "subagents"`, and MUST declare no runtime dependency.
- **Subagents preset**: WHEN a project syncs `essential:subagents`, devkit MUST deploy the generic subagents
  `role-worker`, `scout`, `reviewer`, `implementer` and `moonshot` and the orchestration stance document at
  `.devkit/managed/essential/orchestration.md`, project no skill, add no line to the root `AGENTS.md` guidance block
  and require no context load.
- **Skills preset**: WHEN a project selects `essential:skills`, devkit MUST project the skills `orchestrate`,
  `decision-brief`, `code-sweep`, `review-triage` and `polish-skill`, each with `invocation = "user"` and
  `context_prerequisite = false`; the default selection MUST NOT include them.
- **Orchestration stance wording**: The orchestration stance document MUST name no skill and use no spec term (Unit,
  wave, envelope), and MUST contain the anchor phrases "keep the plan and decisions", "delegate exploration, edits,
  tests, research and review to subagents", "launch independent tasks together", "conclusions, not file dumps", "as
  finely as disjoint write scopes allow", "never share a file to modify" and "wait for its result".
- **Orchestration stance scope**: The orchestration stance document MUST state, before its stance, that an agent
  another agent started follows its assignment and contract, delegates only where they allow it, orchestrates only
  when they make it split and dispatch work and keeps their sequencing, scope, delegation and depth limits over the
  stance, and MUST contain the anchor phrases "If another agent started you", "follow your assignment and contract",
  "make you split and dispatch work" and "their limits bind over this stance".
- **One stance source**: The `orchestrate` skill MUST carry the orchestration stance from the same bundle source file
  as the stance document, or, where the manifest cannot deploy one source twice, a test MUST assert that both
  copies are byte-identical.
- **Orchestrate routing**: The `orchestrate` skill MUST add to the stance a roster of the five generic subagents,
  routing by task type (parallel read-only `scout` calls for investigation; `implementer` instances on disjoint
  write scopes followed by an independent `reviewer` with the skill-local `roles/code-reviewer.md` for a non-trivial
  change; `moonshot` with a repository-free brief on request or at a major design fork), and a before/after
  working-tree check of every writer on a host whose subagent status is not `native`.
- **Code-reviewer role**: The `orchestrate` skill's `roles/code-reviewer.md` MUST grade only a reachable defect or
  regression as `P1` and a maintainability change with a clear payoff as `P2`, drop speculative guards and style
  remarks, and end review at `P1=0` or after two rounds.
- **Missing generic subagent in orchestrate**: [pending q3] IF a generic subagent the `orchestrate` skill routes to
  is not available on the host, THEN the skill MUST direct the agent to use the host's general subagent with the same
  brief and role file path, compare the working tree before and after a read-only assignment, and name the
  substitution in its report.
- **Caller contract in descriptions**: Each generic subagent's `description` MUST state, in at most two sentences,
  when to select it and the brief inputs its caller supplies or withholds: `implementer` an assigned write scope and
  a verification command, `role-worker` a role file's absolute path or a multi-step assignment, `scout` and
  `reviewer` a read scope and evidence criteria, `moonshot` no repository paths, code or rules.
- **Self-contained skills**: Each skill of `essential:skills` MUST resolve its references and roles relative to its
  own `SKILL.md`, MUST run in a repository without `.devkit/` and MUST name no tool, path or skill that the
  `essential` bundle or the host does not provide.
- **Decision brief**: The `decision-brief` skill MUST run only on explicit user invocation and MUST ship its
  `roles/challenger.md` as a skill-local role.
- **Review triage**: The `review-triage` skill MUST run only on explicit user invocation.
- **Polish skill**: The `polish-skill` skill MUST run only on explicit user invocation, create its scratch directory
  with `mktemp -d`, and apply the repository's `authoring` rules when that bundle is installed.
- **One-sync upgrade**: WHEN a project synchronized with a `devkit-docs` release that shipped the generic subagents in
  `docs:core` syncs after upgrading to a release with `devkit-essential`, the first `devkit sync` MUST complete
  without a conflict error, keep each projected subagent at its native path and remove the superseded
  `.devkit/managed/docs/subagents/` and `.devkit/managed/docs/skills/orchestration/` copies.

### `CAP-DOCS-docs-bundle`

- Summary, §1, §2 and the §3.1 lead paragraph: the docs bundle no longer owns the orchestration skill or the generic
  subagents; it owns the `doc-writer` role file for `essential`'s `implementer`. The devkit-docs wheel depends on
  devkit-essential with an exact pin, so every devkit-docs installation also receives `essential:subagents`.
- Remove `CAP-DOCS-docs-bundle#orchestration-skill`, `CAP-DOCS-docs-bundle#orchestration-skill-wording` and
  `CAP-DOCS-docs-bundle#orchestration-skill-scope`; their successors are the Essential Bundle capability drafts
  **Subagents preset**, **Orchestration stance wording** and **Orchestration stance scope** above.
- Remove the `skills/orchestration/` entrypoint.
- **Doc-writer role** stays; its text names `implementer` without a bundle, which stays correct.

### `CAP-DIST-agent-projections`

- **Essential generic subagents**: Replaces **Generic subagents**. WHEN a project syncs the `essential` bundle's
  `subagents` preset, devkit MUST project `role-worker`, `scout`, `reviewer` and `implementer` for each selected
  agent with the status and native settings of the table above. `scout` keeps `level: compact`; the others author no
  `level`, model or effort field and follow §3.
  `packages/devkit-essential/tests/integration/bundles/essential/test_generic_subagents.py`.
- **Essential moonshot subagent**: Replaces **Moonshot subagent**. WHEN a project syncs the `essential` bundle's
  `subagents` preset, devkit MUST project `moonshot` for each selected agent with the status and native settings of
  the moonshot host table and `x-git-actions: [read]`, its contract directing the child to design only from the brief
  in its prompt, read no repository content, and return at least one ambitious alternative design and any further
  alternatives, variants or ideas, each with its assumptions, while modifying nothing.
  `packages/devkit-essential/tests/integration/bundles/essential/test_moonshot_subagent.py`.
- Non-rule text: lines naming the `docs` bundle's `core` preset (the generic subagent lead, the override path
  `.devkit/overrides/docs/subagents/<subagent>.md` becoming `.devkit/overrides/essential/subagents/<subagent>.md`,
  the "project without the `docs` bundle" sentence becoming "without the `essential` bundle", and the moonshot lead)
  and the `docs:reviewer` example become `essential`.

### `CAP-DIST-content-packages`

- Summary and §6: remove "Opt-in Maintenance" with the `maintenance` bundle [pending q4 for its retirement notice];
  add a §4-level paragraph naming `devkit-essential` as a content-only wheel with no runtime dependency that
  devkit-docs depends on, and citing the new Essential Bundle capability (`docs/capabilities/distribution/`).

### `CAP-DIST-sync-and-transactions`, `CAP-DIST-context-and-playbooks`

- The `[subagents.roles."docs:scout"]` example becomes `"essential:scout"`; the `maintenance/sweep` playbook example
  is removed or replaced by a remaining playbook. No rule changes.

### `CAP-DLV-maintenance-sweep`

The ID stays; the title becomes "Code Sweep" and the entrypoint becomes
`packages/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/code-sweep/SKILL.md`.

- **One code-sweep skill**: Replaces **One sweep playbook**. The `essential` bundle's `skills` preset MUST ship one
  directory-form `code-sweep` skill whose `SKILL.md` routes to one reference per area: `mcp-surface`, `cli-surface`,
  `cleanup`, `performance`, `tests`, `docs-drift`, `docs-compress` and `docs-split`.
  `packages/devkit-essential/tests/integration/bundles/essential/test_code_sweep.py`.
- **Skill entry**: Replaces **Entry**. The skill MUST run only when the user invoked it, also after an agent's offer,
  and selection, an offer, invocation or a clean check MUST NOT authorize a change; WHEN no user answers the decision
  round, the run MUST stop there with nothing applied.
- **Managed files protected**: WHILE the repository has `.devkit/`, the sweep MUST treat `.devkit/managed/` and
  projected agent files as read-only and route a finding about them to the source bundle or `devkit override`.
- **Route or apply agreed findings**: [pending q2] Replaces **Route through the development workflow**. WHEN the user
  agrees a finding, the agent MUST route it through the repository's development workflow (`/spec` where the spec
  bundle is installed under `sdd`), except that WHERE the repository has no `.devkit/` development workflow bundle
  and the user chose direct application in the decision round, the agent MAY apply the agreed finding in the session
  with its preservation or regression evidence.
- **Compact and self-contained** is replaced by a per-file limit: Replaces **Compact and self-contained**. Each file of
  the skill MUST stay within the `RULE-skill-document-size` limit and MUST cite no document of this repository.
- **Area checklists**, **Native test checks**, **Docs drift without spec** and **CLI surface** keep their text with
  "playbook" read as "skill"; **Verified findings**, **Priorities** and **One decision round** stay unchanged.
- §2 Out-of-Scope: "applying changes" narrows by the q2 answer.

### `CAP-DLV-design-exploration`, `CAP-DLV-uiux-improvement`

- [pending q3] Under the recommended answer: **Local assignments fallback** (design-exploration): Replaces **Local
  assignments**, with the same text except that IF `role-worker` is unavailable, THEN the coordinator MUST give the
  assignment to the host's general subagent with the same role path and packet and name the substitution in its
  report, comparing the working tree before and after a read-only assignment. **Role packet fallback**
  (uiux-improvement): Replaces **Role packet**, the same change. Under "keep the rule", only the cited decision
  changes to `ADR-generic-subagents-in-docs-bundle`'s successor PADR. Under "catalog depends on essential", neither
  rule changes and `packages/devkit-catalog/pyproject.toml` declares the exact `devkit-essential` pin.
- `CAP-DLV-deep-research` and `CAP-DLV-idea-discovery` keep stop-and-report under every q3 answer: their roles forbid
  substituting another subagent type, so the fallback supersedes the stop clause only for `orchestrate`,
  design-explore and app-uiux-improve.
- `CAP-DLV-design-exploration` line 109: design-explore needs `devkit-essential`'s `role-worker` (or the q3
  fallback), not only dist and catalog.

### `CAP-DLV-deep-research`, `CAP-DLV-idea-discovery`, `CAP-DLV-delivery-roles`, `CAP-DLV-adaptive-development`, `CAP-DLV-proposal-planning`, `CAP-DLV-delivery-workflows`

- Text naming the `docs` bundle as the generic subagents' or orchestration stance's source becomes the `essential`
  bundle and its managed stance path; `docs:reviewer` becomes `essential:reviewer`. Rules that name only a subagent
  (`role-worker`, `reviewer`, `moonshot`) keep their text. `CAP-DLV-delivery-workflows` and
  `CAP-DLV-sdd-baseline-adoption` drop the `maintenance/sweep` playbook mentions in favor of the `code-sweep` skill.

### `CAP-HARN-agent-guidance`

- **Orchestration stance as base**: Replaces **Orchestration skill as base**. The `spec-orchestrate` and `spec-delegate`
  skills and the `planning-worker` and `development-worker` contracts MUST cite the `essential` bundle's
  orchestration stance document by its managed path `.devkit/managed/essential/orchestration.md` as their base stance
  for delegation, parallel launch, conclusion returns, disjoint write scopes and waiting for delegated results, MUST
  state that their own sequencing, scope and delegation rules bind over the base where they differ, and MUST NOT
  restate those generic points; the rest of the current rule's text stays.
- **Milestone code-sweep offer**: Replaces **Milestone anti-rot review**. WHEN an agent prepares a milestone
  completion candidate, the `spec` skill's milestone completion reference MUST have it run
  `devkit rules check -p hygiene` and review the planned inventory it reports, and, WHERE the `code-sweep` skill is
  projected, offer the user to invoke it for its docs drift area.
  `packages/devkit-spec/tests/integration/bundles/spec/test_milestone_completion_guidance.py`.
- The docs:core ownership sentences keep their meaning for instructions; generic subagent mentions move to
  `essential`.

### `CAP-HARN-command-design`, `CAP-TRACE-code-entrypoints`, `CAP-DOCS-document-model`

- Mentions of the `maintenance` bundle or the docs-bundle subagents are repointed; no rule changes.

## 2. Use cases (docs/usecases/)

- `UC-run-a-maintenance-sweep`: the actor invokes the `code-sweep` skill (`essential:skills`) instead of selecting
  `maintenance`; the flow adds the direct-application branch under the q2 answer. The ID stays.
- `UC-keep-the-living-spec-consistent`, `UC-plan-and-hand-off-a-proposal`, `UC-extend-adaptive-development`: source
  bundle and managed path mentions move to `essential`.

## 3. Architecture and designs

- `ARCH-05-1-containers`: add the `devkit-essential` content package node and list entry.
- `ARCH-05-2-components`: add the `devkit_essential/bundles/essential/bundle` ownership row; remove the generic
  subagents and orchestration skill from the docs bundle row; drop `maintenance` from the catalog row.
- `ARCH-07-deployment`: add `devkit-essential` to the release inventory and the bundle wheel deployment list; the
  consumer install example notes that devkit-docs brings devkit-essential.
- `ARCH-04-1-ecosystem-boundaries`, `ARCH-04-delivery-strategy`: repoint the docs-bundle subagent and maintenance
  mentions.
- `DESIGN-adaptive-extension-schema`: the kernel role to generic subagent table keeps the subagent names and changes
  the source bundle to `essential`.
- Architecture search for the changed mechanism (`orchestration`, `generic subagent`, `maintenance`, `docs:core`)
  under `docs/architecture/` found the files above; no other normative line names the moved assets.

## 4. Reference pages, guides and READMEs (non-Living-Spec, kept in step)

- `docs/development/reference/distribution.md` and `adaptive.md`: role key and managed path examples.
- `guides/install/bundle-recommendations.md`, `guides/INSTALL_GUIDE.md`, root `README.md`, `packages/devkit-docs/README.md`,
  `packages/devkit-spec/README.md`, `packages/devkit-adaptive/README.md`, `packages/devkit-catalog/README.md` and a
  new `packages/devkit-essential/README.md`.

## 5. Decisions

- `PADR-essential-delegation-package` (this proposal's `decisions/`) supersedes in part
  `ADR-generic-subagents-in-docs-bundle`, `ADR-orchestration-stance-as-docs-skill` and
  `ADR-brief-only-moonshot-subagent` (placement clauses only); promoted at handoff.
- `PADR-essential-delegation-package` also supersedes `ADR-maintenance-sweep` in part (playbook to skill, playbook ID
  and bundle removal, entry); [pending q2] its routing clause is superseded only when the answer allows direct
  application.
- [pending q3] the q3 answer, when it allows a fallback, is a clause of `PADR-essential-delegation-package` that
  supersedes the stop-and-report clause of `ADR-generic-subagents-in-docs-bundle` for `orchestrate`, design-explore
  and app-uiux-improve only.
- [pending q5] the stance-reach answer: under "model-invocable stance skill", the **Subagents preset**, **One stance
  source** and **Orchestration stance as base** drafts name `.devkit/managed/essential/skills/orchestration/SKILL.md`
  and an `auto` `orchestration` skill instead of the document.
