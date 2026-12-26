---
id: CAP-DLV-proposal-authoring
title: Proposal and PADR authoring
summary: "Proposal authoring creates proposal bundles and their preliminary decision records (PADRs) and checks whether Backlog may still change a proposal. Its commands validate slugs, milestones, namespaces and summaries before writing anything."
area: delivery
status: active
created_at: 2026-12-03
usecases:
  - UC-plan-and-hand-off-a-proposal
entrypoints:
  - packages/devkit-development/src/devkit_spec/features/delivery/cli/proposals.py
  - packages/devkit-development/src/devkit_spec/features/proposals/usecases/scaffold.py
---

# [CAP-DLV-proposal-authoring] Proposal and PADR authoring

## 1. Summary

`new` creates a proposal bundle bound to `sdd-proposal` or adds `target-docs.md` to an existing one, `padr` adds a
preliminary decision record (PADR) to it, and `check` answers, before any Backlog edit, split or delete, whether a
proposal may still change. Each command validates its arguments before its first write.

## 2. Scope & Boundary

- **In-Scope**: the `new`, `padr` and `check` command/library/output/error interfaces and the rejected-proposal
  hygiene warning.
- **Out-of-Scope**:
  - Acceptance, `accept-plan`, review briefings and decision boundaries: `CAP-DLV-proposal-acceptance`.
  - Handoff, the composed handoff and prune: `CAP-DLV-proposal-handoff`.
  - Planning, layout, eligibility and preservation policy: `CAP-DLV-proposal-planning`.
  - The SDD approach precondition (`SPEC_LIFECYCLE_INACTIVE`): `CAP-DLV-delivery-workflows`, Adaptive development
    applicability.
  - Workflow evaluation: `CAP-DLV-workflow-orchestration`; generic spec scaffolding: `CAP-DLV-spec-bundles`.
- **Non-Goals**: **Scope Excluded**: inferring approval, dispatching agents or granting publication authority.

## 3. Business Rules & Policies

1. **Planning policy**: Authoring operations MUST retain the approval, eligibility, preservation and retirement
   policies in `CAP-DLV-proposal-planning` §3; the interfaces below define their execution.

2. **Formal adoption**: WHEN adopting with `new --from-queue`, the command MUST require a matching SDD continuation and convert only the exact committed neutral proposal in place after normal creation checks. An unavailable formal workflow blocks adoption before mutation.
3. **Neutral protection**: IF any other formal mutation targets a neutral or contradictory anchor, THEN the command MUST refuse without modifying that anchor.
4. **Purpose prompt**: WHEN `new` scaffolds a proposal, the command MUST write the label `**Purpose.**` with its prompt
   between the H1 and the first H2. The annotated proposal template carries the same prompts for the purpose and
   sections 1 to 3.
   Evidence: `packages/devkit-development/tests/integration/features/proposals/test_proposal_scaffold.py`.

## 4. Interfaces & Data Contracts

Proposal and PADR creation and proposal extension accept the optional library keyword
`task_context: str | None = None`. The CLI takes the same continuation as `--task-context JSON`.
See `CAP-DLV-delivery-workflows`, Adaptive development applicability, for validation and preflight
refusals (`ARGUMENT_INVALID`, `TASK_APPROACH_UNRESOLVED`, `SPEC_LIFECYCLE_INACTIVE`, exit 2).
Omission keeps project behavior. Task selection grants no approval.

### 4.1 Commands and Options

`devkit spec proposal new <slug> --from-queue --task-kind feature|bugfix --task-context JSON` accepts the exact slug or full proposal ID.
Adopt from `docs/work/proposals/PROP-<slug>/proposal.md` at the project root, with namespace in metadata.
Exclude title, summary, area, milestone, namespace, effort, ancestry, decomposition and target-docs options.
`CreateProposalUseCase.execute` accepts `from_queue=True` with `task_kind` and `task_context`. Success keeps the ordinary proposal output,
preserves the body and supporting files, sets both efforts to medium and writes `materials/pickup.yaml` (`DESIGN-proposal-handoff`).
The resulting bound draft still needs publication before Planning. Existing argument, missing proposal, invalid source,
competition, collision and workflow errors apply. Check the published owner before retrying a refusal.


Every command takes `-w/--workspace-root`, `--format text|json`, `-q`, `-v` and `--strict` (`CAP-HARN-command-mount`).

```bash
uv run devkit spec proposal new fast-engine --title "Fast Engine" --target-area capabilities/governance/
uv run devkit spec proposal new fast-engine --milestone MS-foundation --with-target-docs
uv run devkit spec proposal new fast-engine --with-target-docs       # existing bundle: adds target-docs.md only
uv run devkit spec proposal new rate-limits --namespace api --task-kind bugfix --planning-effort low --dev-effort high
uv run devkit spec proposal new fast-engine-v2 --supersedes PROP-fast-engine        # close by supersede
uv run devkit spec proposal new fast-engine --summary "Replaces the regex rule engine with an AST parser."
uv run devkit spec proposal padr fast-engine "Use AST parser"        # decisions/PADR-use-ast-parser.md
uv run devkit spec proposal padr fast-engine "2024 roadmap" --slug roadmap-2024
uv run devkit spec proposal check fast-engine                        # before any Backlog edit, split or delete
```

| Option | Command | Meaning |
| --- | --- | --- |
| `--task-context JSON` | `new`, `padr` | Optional SDD continuation, including extension of an existing bundle. |
| `--title/-t` | `new` | Title (default: the slug). |
| `--target-area/-a` | `new` | Capability area the proposal targets (default `behavior/capabilities/<area>/`); also the owned boundary. |
| `--milestone/-m` | `new` | One existing MS ID at the global or a namespace roadmap root, or one of its aliases, written as the canonical ID; otherwise ARGUMENT_INVALID before writes, with a fix naming `devkit docs list milestone --all-namespaces`. Proposal membership only; not carried to `spec.md`. |
| `--decomposed-from` | `new` | Editable draft PROP ID; checks source existence, draft status and absence of a Planning branch before writing. |
| `--task-kind` | `new` | Write `task_kind: feature\|bugfix` (default `feature`); anything else is `ARGUMENT_INVALID`. |
| `--planning-effort` | `new` | Write `planning_effort: low\|medium\|high` (default `medium`); anything else is `ARGUMENT_INVALID`. |
| `--dev-effort` | `new` | Write `dev_effort: low\|medium\|high` (default `medium`); anything else is `ARGUMENT_INVALID`. |
| `--supersedes` | `new` | Write `supersedes: PROP-<old>`; a value that is not another proposal's ID is `ARGUMENT_INVALID`, a proposal that does not exist `SPEC_PROPOSAL_NOT_FOUND`, one that is not `accepted` `SPEC_PROPOSAL_NOT_APPROVED`; nothing written. |
| `--needs-decompose` | `new` | Write `needs_decompose: true`. |
| `--namespace` | `new` | Write `namespace: <name>`: `global` or registered in `[[tool.docs.namespaces]]`, else `ARGUMENT_INVALID` with the valid names in `[FIX]`. Omitted: the namespace the current directory lies in (`CAP-DOCS-namespaces`), else no field and the bundle is global. |
| `--slug` | `padr` | The PADR slug for its ID and file name (default: the title's slug); refused when its first segment has no letter. |
| `--summary` | `new`, `padr` | Write `summary: <text>`. After stripping surrounding whitespace, empty, longer than 300 characters, or with a letter outside the Latin script: `ARGUMENT_INVALID` (`[TARGET] --summary`), nothing written. A promoted ADR keeps its PADR's summary. |
| `--with-target-docs` | `new` | Also write `target-docs.md`. When `docs/work/proposals/PROP-<slug>/proposal.md` exists, write only `target-docs.md` (the creation template, titled from `proposal.md`'s `title`, else the slug) and leave every other bundle file unchanged; any other option of `new` except `-w`, `--format`, `-q`, `-v` and `--strict` is then `ARGUMENT_INVALID`, an existing `target-docs.md` `SPEC_PROPOSAL_EXISTS` and a `plan-<slug>` the checkout is not on `SPEC_PROPOSAL_IN_PLANNING`; nothing written. This add branch reports no notices (no `SPEC_PROPOSAL_UNBOUND` or `SPEC_PROPOSAL_MILESTONE_INACTIVE`) and reads `[tool.docs]` only when `proposal.md` has no `namespace` field. |

### 4.2 Output

```text
[PROPOSAL: PROP-fast-engine path=docs/work/proposals/PROP-fast-engine/proposal.md dir=docs/work/proposals/PROP-fast-engine target_docs=- workflow=sdd-proposal planning_effort=medium dev_effort=medium]
[NEXT_CMD: uv run devkit workflow next --unit docs/work/proposals/PROP-fast-engine]
[PADR: PADR-use-ast-parser path=docs/work/proposals/PROP-fast-engine/decisions/PADR-use-ast-parser.md proposal=PROP-fast-engine]
[PROPOSAL: PROP-fast-engine path=docs/work/proposals/PROP-fast-engine/proposal.md status=draft editable=yes]
```

- `new`: one `[PROPOSAL: ...]` line (`target_docs=-` without `--with-target-docs`, `workflow=-` when unbound, `planning_effort=<effort>`, `dev_effort=<effort>`; adding `target-docs.md` to an existing bundle, `target_docs=` names the new file and the other fields report the existing `proposal.md`), ending
  with `namespace=<name>` when the bundle reports a namespace: the field written, else `global` in a workspace that
  registers namespaces (none for a global bundle in a workspace without them); then `[NEXT_CMD: ...]` when
  `proposal.md` is bound to `sdd-proposal`. JSON: `id`, `dir`, `path`, `target_docs`, `workflow`, `planning_effort`, `dev_effort`, `namespace`
  (`null` when none is reported), `next_command`, `notices`.
- `padr`: one `[PADR: ...]` line. JSON: `id`, `path`, `proposal`.
- `check`: one `[PROPOSAL: ... status=draft editable=yes]` line. JSON: `id`, `path`, `status`, `editable`.

### 4.3 Library

```python
from devkit_spec.features.proposals import CreateProposalUseCase
from devkit_spec.features.proposals.usecases.scaffold import CreateProposalDecisionUseCase

created = CreateProposalUseCase().execute(root, "fast-engine", title="Fast Engine", with_target_docs=True)  # CreatedProposal
padr = CreateProposalDecisionUseCase()
padr.execute(root, "fast-engine", "Use AST parser", summary="Parses rules with an AST.")  # CreatedDecision
padr.execute(root, "fast-engine", "2024 roadmap", padr_slug="roadmap-2024")  # PADR-roadmap-2024
```

`CreateProposalUseCase().execute` also takes `target_area`, `milestone`, `task_kind`, `planning_effort`, `dev_effort`, `namespace`, `summary`, `supersedes`, `decomposed_from`,
`needs_decompose` and `cwd` (the
directory whose namespace applies when `namespace` is omitted). With `with_target_docs=True` and an existing bundle
`proposal.md`, it adds `target-docs.md` only, raises `ArgumentError` when any of those arguments except `cwd` is
given, and returns a `CreatedProposal` read from the existing `proposal.md`.

### 4.4 Codes

`0` success; `1` a negative answer (`check`: `SPEC_PROPOSAL_IN_PLANNING`); `2` refused or failed (nothing was
written).
Warnings and `--strict` follow `ARCH-08-1-agent-output`. Every command an advisory or
`[NEXT_CMD: ...]` names is written as the agent runs it, `uv run devkit ...`.

| Code | Level | Class | Condition |
| --- | --- | --- | --- |
| `SPEC_PROPOSAL_SLUG_INVALID` | `ERROR` (`INPUT_ERROR`) | `ProposalSlugError` | The slug, or a PADR title or `--slug`, keeps no letter or digit after normalization; a new proposal's or PADR's slug has no letter in its first segment (`[FIX]`: rename it, or pass `--slug` to `padr`). Also applies to `--from-queue` when the spelling differs from the exact slug or full ID. |
| `SPEC_PROPOSAL_EXISTS` | `ERROR` (`INPUT_ERROR`) | `ProposalExistsError` | `new`: the bundle or `PROP-<slug>.md` exists, or another document declares `PROP-<slug>` as an alias; `[TARGET]` lists it. `new --with-target-docs` on an existing bundle: its `target-docs.md` exists (`[TARGET]`); a bundle without `proposal.md` and a single-file proposal keep the first condition. Also applies to `--from-queue` when a package-local proposal occupies this slug. |
| `SPEC_PADR_EXISTS` | `ERROR` (`INPUT_ERROR`) | `ProposalDecisionExistsError` | `padr`: a document already declares the PADR ID; `[TARGET]` lists it. |
| `SPEC_PROPOSAL_SLUG_CONFLICT` | `ERROR` (`INTERACTION`) | `ProposalSlugConflictError` | `SPEC-<slug>` exists (`[TARGET]`); the user picks another slug or drops the duplicate. |
| `SPEC_PROPOSAL_NOT_FOUND` | `ERROR` (`INPUT_ERROR`) | `ProposalNotFoundError` | No bundle or single-file proposal has the slug (`padr`: no bundle); `new`: `--supersedes` names a proposal that does not exist. Also applies to `--from-queue` when the root proposal anchor is missing. |
| `SPEC_PROPOSAL_REJECTED_PENDING` | `WARNING` | `ProposalRejectedPendingWarning` | `rules check -p hygiene` (whole workspace): a proposal with `status: rejected` is on the base, merged before the rejection procedure or by mistake; `[FIX]` finds the commit that set the status and its reason, then applies the rejection procedure of `CAP-DLV-proposal-planning#rejection-discards-the-planning-branch` in one base commit (rejection ADR when lasting, feedback retirement, prerequisite disposition, deletion) and reverts what the merged Planning branch changed outside the proposal directory, planned rules included. |
| `SPEC_PROPOSAL_IN_PLANNING` | `ERROR` (`BLOCKED`) | `ProposalInPlanningError` | `check` (exit `1`, its negative answer): Backlog may not change the proposal, because its `plan-<slug>` exists (locally or fetched; `CAP-DLV-proposal-planning#backlog-changes-only-a-draft-not-in-planning`, whose one exception is the rejection procedure of `CAP-DLV-proposal-planning#rejection-discards-the-planning-branch`) or it is no longer `draft`. `padr`, `new --with-target-docs` on an existing bundle and `new --decomposed-from` (exit `2`): `plan-<slug>` exists and the checkout is not on it, or the parent left `draft`. Also applies to `--from-queue` when a local or known remote plan or development branch exists for the ID or an alias. |
| `SPEC_PROPOSAL_INVALID` | `ERROR` (`INPUT_ERROR`) | `ProposalInvalidError` | `[TARGET]` names the file. The proposal, its blueprint or a PADR cannot be read or its frontmatter does not parse; `new --with-target-docs` reads an existing bundle's `proposal.md`. Also applies to `--from-queue` when the bundle differs from its committed inventory, includes unsafe paths or pickup evidence, lacks verifiable neutral ownership or has incomplete history. |
| `SPEC_PROPOSAL_NOT_APPROVED` | `ERROR` (`INTERACTION`) | `ProposalNotApprovedError` | `new`: the proposal `--supersedes` names is not `accepted`; a supersede replaces an accepted proposal only. |
| `SPEC_PROPOSAL_MILESTONE_INACTIVE` | `NOTICE` | `ProposalMilestoneInactiveNotice` | `new --milestone`: the canonical milestone is done or dropped; creation succeeds and the notice names its ID and state and advises membership review. Milestone status and completion assertions are unchanged; no approval gate is added and `--strict` still exits `0` for this notice. |
| `WORKFLOW_NOT_BINDABLE` | `ERROR` (`INPUT_ERROR`) | `WorkflowNotBindableError` | The workflow excludes the projected draft. Check its anchor and binding exclusions. |
| `SPEC_PROPOSAL_WORKFLOW_INVALID` | `ERROR` | `ProposalWorkflowError` | With task context, `new` cannot bind the proposal workflow. Restore and validate it before retrying. Also applies to `--from-queue` when the required workflow is unavailable or invalid. |
| `SPEC_PROPOSAL_UNBOUND` | `NOTICE` | `ProposalUnboundNotice` | `new` without context: `sdd-proposal` is not available, `proposal.md` is unbound. The `[FIX]` is `devkit workflow bind --unit <dir> --workflow <id>`. |
| `ARGUMENT_INVALID` | `ERROR` (`INPUT_ERROR`) | devkit's `ArgumentError` | `new`: `--namespace` is neither `global` nor registered, `--task-kind` is not `feature` or `bugfix`, `--planning-effort` or `--dev-effort` is not `low`, `medium` or `high`, `--supersedes` names no other proposal. `new --with-target-docs` on an existing bundle: a creation option is given (`[TARGET]` lists each). `new`, `padr`: stripped `--summary` is empty, longer than 300 characters or not English. Also applies to `--from-queue` when creation options conflict or required task context or explicit task kind is absent. |
| `DOCS_CONFIG_INVALID` | `ERROR` (`INPUT_ERROR`) | `devkit_docs.base.errors.DocsConfigError` | `[tool.docs]` is malformed and the namespace registry must be read: `new` without `--namespace global` (`CAP-DOCS-namespaces`). |
