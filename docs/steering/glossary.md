---
title: Glossary
summary: Read before naming a domain concept, choosing user-facing or interface terms, or registering a term; defines devkit's terms with their owners, rejected synonyms and code identifiers.
---

# Glossary

The ubiquitous terms of devkit as its documents, commands and bundles use them. Each row gives the `Term`, its
`Definition`, the `Owner` (the capability or decision that defines the term's contract), the rejected synonyms to
`Avoid` and the matching `Code identifiers` (fields, types and paths). Search synonyms for these terms live in
[glossary.yaml](glossary.yaml).

## 1. Distribution and Packaging

For relationships among availability, requested selection, asset identity, destinations and evidence, read
`DOMAIN-bundle-selection-and-installation`.

| Term | Definition | Owner | Avoid | Code identifiers |
| :--- | :--- | :--- | :--- | :--- |
| **Release version** | One human-selected X.Y.Z assigned to changed distributions and their exact-pin dependents; excludes unchanged package and bundle identities. | `ADR-selective-package-versions` |  | `VERSION`, `release` |
| **Package version** | A distribution's actual static version, retained when its shipped payload is unchanged; excludes the newest release number. | `ADR-selective-package-versions` |  | `project.version`, `version` |
| **Release inventory** | Completed artifact provenance and compatible actual package versions for one release; excludes an unpublished preparation plan. | `ARCH-07-deployment` |  | `release-inventory.json` |
| **devkit bundle** | devkit's unit of distributable agent assets, declared in `bundle.toml`. Bundles ship instructions, playbooks, rules, workflows, subagents, gates, and guidance fragments. | `CAP-DIST-manifest-spec` |  | `bundle.toml` |
| **Bundle source snapshot** | Repository-committed source copy of a complete supported content provider, with provenance and explicit refresh through an ordinary local package; excludes governance Snapshot run evaluation and runtime-package vendoring. | `CAP-DIST-in-repo-bundles` |  | `snapshot.json`, `bundle snapshot`, `bundle refresh` |
| **Subagent model level** | Distribution-owned preset (minimal, compact, lean, standard, deep or maximal) selecting native model family and supported effort for a common role contract, with inherit as the default; excludes delivery activity-effort and runtime model routing. | `CAP-DIST-agent-projections` | model profile | `level`, `SubagentPolicy`, `ModelSettings`, `[subagents]` |
| **Preset** | A named asset selection of a bundle (e.g. `core`, `default`). | `CAP-DIST-manifest-spec` |  |  |
| **Managed files** | Pristine synchronized copies under `.devkit/managed/<bundle>/`; never edited by hand. | `CAP-DIST-workspace-ownership` |  | `.devkit/managed/<bundle>/` |
| **Projections** | Native agent files projected into `.agents/skills/`, `.claude/skills/`, `.claude/agents/`, `.codex/agents/` and `.agents/agents/`. | `CAP-DIST-agent-projections` |  | `.agents/skills/`, `.claude/skills/`, `.claude/agents/`, `.codex/agents/`, `.agents/agents/` |
| **Receipt** | `.devkit/installation.json`: records every deployed file, checksum, and origin bundle in one transaction. | `CAP-DIST-sync-and-transactions` |  | `.devkit/installation.json` |
| **Project override** | Local adaptation of an upstream asset placed under `.devkit/overrides/`, tracked against an upstream baseline. | `CAP-DIST-workspace-ownership` |  | `.devkit/overrides/` |
| **Alias** | A previous or alternate identifier of a document (`aliases` in its frontmatter) or of a playbook (a previous asset ID in its header's `aliases`). It resolves to the canonical document or playbook and counts as a declaration; it is identity, not a reference. | `CAP-DOCS-document-model` | search keyword | `aliases`, `DocumentIndex.canonical` |

## 2. Governance and Verification

| Term | Definition | Owner | Avoid | Code identifiers |
| :--- | :--- | :--- | :--- | :--- |
| **Governance rule** | A deterministic invariant evaluated by `devkit rules check` with optional automatic repair (`devkit rules fix`). | `CAP-GOV-rules-engine` |  |  |
| **Per-file rule facts** | Immutable rule-owned syntax extracted from one logical Python path; persistent reuse is keyed by cached source bytes, explicit extraction context and executing-source fingerprint. Excludes shared AST objects and cross-file judgments. | `CAP-GOV-rule-authoring` |  | `FileFactsDescriptor`, `WorkspaceCache.get_file_facts` |
| **Contract marker** | The optional `contract` pytest marker linking a test to the capability rules (`<CAP ID>#<slug>`) it checks; warned about at collection when invalid (a collection error only under strict validation) and collected as rule evidence. Excludes test results and rule phases. | `CAP-DOCS-contract-evidence` | evidence tag, rule tag | `pytest.mark.contract`, `--contract-index`, `devkit-contract` |
| **Rule status** | The computed state of a capability rule (`linked`, `unlinked`, `planned`, `partial`) derived on each call from its in-text marker and its collected contract marker tests; `linked` proves only that a counted test names the rule. A rule an unavailable evidence source could alone link has no status (uncollected, `status=-`). Excludes the capability's lifecycle `status`, test results and `covered`/`uncovered` (counted tests only). | `CAP-DOCS-contract-evidence` | rule state | `status` in `devkit docs evidence` and `devkit docs show` |
| **Planned rule** | A capability rule marked with a bare `[planned]`: direction not built yet, implemented only when a task scopes it in; it names no work item. Excludes a `status: planned` document (document-level direction) and a `[partial]` rule (current behavior within a stated limit). | `CAP-DOCS-document-model` | planned marker with a work ID | `[planned]`, `Rule.marker` |
| **Doc-first authoring** | Writing direction into `docs/` before its code exists, as `[planned]` capability rules or `status: planned` documents, read as intended and never as live behavior; SDD sessions and adaptive development may do it without a work unit. Excludes drafts held in a proposal's or spec's own records and any statement of unbuilt behavior in an `active` document body. | `ADR-living-spec-lifecycle-status` | design-ahead docs | `[planned]`, `status: planned` |
| **Docs-root archive** | The `_archive/` directory of a docs root (`docs/` or a registered `docs/packages/<name>/`) holding retired Living Spec documents and done or dropped milestones under their kind directories (`capabilities/`, `usecases/`, `ux/`, `architecture/`, `designs/`, `domain/`, `operations/`, `roadmap/`); authors move files in and out with `git mv` in the change that sets the status. Excludes the legacy `roadmap/_archive/`, an archive under a kind directory and any move made by `devkit rules fix`. | `CAP-DOCS-document-model` | flat archive, history folder | `_archive/`, `archivable_directories`, `archive_root` |
| **Logical path** | A document's physical path with its docs-root `_archive/` segment removed when it lies under an archivable directory, otherwise the path itself; Living Spec kind, area, bundle and entrypoint judgments use it, while reads, reported locations and milestone placement use the physical path. Excludes the namespace mapping, which `living_path` composes with it. | `CAP-DOCS-document-model` |  | `logical_path`, `living_path(..., logical=False)`, `localDocsPath` |
| **Rule phase** | Execution category of a rule: `linter` or `hygiene`. A run executes one phase: `linter` (the default) runs only linter rules, `hygiene` runs every rule except change-scoped ones. | `CAP-GOV-rules-engine` |  |  |
| **Snapshot run** | Rule execution against an exact Git snapshot: staged tree (`devkit rules check --staged`) or base commit comparison (`--ci --base <ref>`). | `CAP-GOV-rules-engine` |  |  |
| **Steering document** | An ID-free Markdown file directly in `docs/steering/` (project-wide background: the glossary, product, style) or in a registered namespace's `docs/packages/<name>/steering/` (package background), one per topic, with only `title` and `summary` frontmatter; `devkit get-context docs` lists the root ones in each agent context and a namespace's when the working directory is inside that package, and an agent reads a body when a decision concerns its summary. Excludes contracts (capabilities, use cases, architecture, decisions), evidence (materials) and package glossaries. | `ADR-steering-documents`, `ADR-namespace-steering-directories` | foundation, background | `docs/steering/`, `docs/packages/<name>/steering/`, `context_documents`, `devkit.context_documents`, `RULE-steering-documents` |
| **UX document** | A Living Spec document (`UX-<slug>`, kind `ux`) describing one interface element a person sees and operates, a screen, modal or panel, by purpose, content tree, states and interactions; use case steps cite it and each interaction names the step it serves. Excludes visual style and the wireframe medium. | `ADR-ux-screens` | screen spec, wireframe | `docs/ux/`, `element`, `RULE-ux-links`, `RULE-ux-coverage` |
| **UX object register** | The steering file `docs/steering/ux-objects.md` listing each object's representations and calls to action per role, for the objects the use cases with UX documents touch; created with a project's first UX document, never seeded. | `ADR-ux-screens` | object model | `docs/steering/ux-objects.md` |
| **Volatile remark** | A non-actionable situational fact about current behaviour kept as one id-less file under a docs root's `remarks/<area>/`; not feedback, not a `[partial]` rule, not an operations document and not adaptive-dev current context. | `CAP-DOCS-volatile-remarks` |  | `remarks/<area>/`, `devkit docs remarks` |

## 3. Delivery Workflows and Tasks

For proposal/spec identity and the difference between membership, prerequisite and provenance, read
`DOMAIN-delivery-relationships`.

| Term | Definition | Owner | Avoid | Code identifiers |
| :--- | :--- | :--- | :--- | :--- |
| **Development approach** | Shared project choice of `sdd` or `adaptive-dev`, independent of installed packages and selected assets; excludes publication authority. | `CAP-DIST-sync-and-transactions` | development mode | `[development] approach`, `DevelopmentApproach` |
| **Adaptive development** | The development approach (`adaptive-dev`) that iterates a product through clarification, research, implementation and usage verification without per-change SDD records, and may remain a project's approach; SDD adoption is the explicit `sdd-baseline` procedure. Excludes SDD Units, envelopes and immutable experiment history. | `CAP-DLV-adaptive-development` | incubation, idea incubation | `approach = "adaptive-dev"`, `adaptive-dev`, `/adaptive-dev` |
| **Adaptive-dev current context** | Mutable current product facts used to resume adaptive development: goal, retained choices versus assumptions, run/check evidence, uncertainty and next useful action; excludes SDD Units/envelopes, transcripts and immutable experiment history. | `CAP-DLV-adaptive-development` | incubation current context | `.devkit/adaptive-dev.md` |
| **Idea discovery** | An explicitly invoked conversation (`/discovery`) that refines a half-formed idea through minimum interviewing, bounded exploration and pressure-testing into concrete proposals and a next decision; excludes automatic delivery, mandatory research reports and implementation. | `CAP-DLV-idea-discovery` | | `discovery`, `deep-research:core` |
| **Deep research** | An explicitly invoked, approach-neutral team investigation (`/deep-research`) retained as one indexed material under `docs/materials/` and cited by its `MAT-<slug>` ID; excludes product iteration, approach policy, delivery records and committing the result. | `CAP-DLV-deep-research` |  | `deep-research`, `.devkit/transient/deep-research/` |
| **Work scope observation** | Invocation-local evidence from one snapshot, pinned branch tree or accessible worktree, with task attribution, provenance and missing layers; excludes a persistent registry revision or write authority. | `CAP-COLL-work-scope-registry` |  | `Observation`, `observation_id`, `task_key` |
| **Workflow** | A multi-stage delivery procedure declared as data (`kind = "workflow"`): ordered stages with entry/exit checks, approval gates, and returns. | `CAP-DLV-workflow-orchestration` |  | `kind = "workflow"` |
| **Proposal Planning** | The SDD activity that settles a proposal's direction on its `plan-<slug>` branch, from draft through the user's `plan-accept` to handoff to a spec bundle. Excludes Development and adaptive development. | `CAP-DLV-proposal-planning` | proposal incubation | `plan-<slug>`, `plan-accept`, `planning-worker`, `planning_effort` |
| **Unit** | A directory driven by a workflow, tracked by its anchor file (e.g. `spec.md` or `proposal.md`). | `CAP-DLV-workflow-orchestration` |  |  |
| **Stage** | A discrete step in a workflow (`intent`, `specify`, `build-verify`, `handoff`); evaluates whether checks are met. | `CAP-DLV-workflow-definitions` |  |  |
| **Segment** | The execution span during which a Unit is bound to a single workflow definition; reset upon workflow handoff. | `CAP-DLV-workflow-orchestration` |  |  |
| **Gate** | A workflow stage that pauses for an explicit human or automated decision. | `CAP-DLV-workflow-definitions` |  |  |
| **Envelope** | A structured YAML file recording the findings, questions, problems, or resolution of a workflow stage. | `CAP-DLV-workflow-envelopes` |  |  |
| **Shared artifact** | Immutable expiring report content shared by exact generation reference; excludes scope coordination and approval authority. | `CAP-COLL-shared-artifacts` | shared state, coordination record | `devkit_dist.features.shared`, `Artifact` |
| **Task worktree** | An isolated Git worktree created on an activity branch (`plan-<slug>`, `dev-<slug>`) for parallel task execution. | `CAP-WT-task-worktrees` |  |  |
| **Task wave** | A numbered group of tasks verified together within one spec. The independently scheduled activity owns the worktree shared by its waves. | `CAP-DLV-spec-bundles` |  | `## Wave N`, `_Depends-On:` |
| **Source feedback** | Explicit FB IDs whose observations and received scope an authorized task addresses; recorded in the proposal/spec body or session agreement. Excludes unrelated observations captured during the task. | `ADR-feedback-lifecycle-ledger` |  | `Source feedback`, `FB-<name>` |
| **Direct acceptance** | The user's `plan-accept` of an eligible draft given on sight in Backlog and recorded on the base checkout, without a Planning branch or run. Excludes any `activity-effort`, Planning `worker` envelope or acceptance without the user. | `ADR-proposal-acceptance` | skipping Planning by effort | `devkit spec proposal accept --direct`, `form=direct\|repair` |
| **Session reclassification** | Deleting a queued draft without PADRs on the user's explicit decision at pickup, preserving its open feedback, to do the work as a `session` task under a new slug; the one lowering of depth besides a proposal's handoff. Excludes proposals in review or accepted and spec Units. | `ADR-delivery-classification` |  | `depth proposal -> session` commit message |
| **Feedback promotion** | Closing feedback by routing an observation to identified follow-up work, which owns subsequent tracking. Excludes any claim that the observation has been fixed or verified. | `ADR-feedback-lifecycle-ledger` |  | feedback `status: promoted`, `Disposition` |
| **Feedback resolution** | Closing an explicitly linked open observation through a direct verified fix without promotion, in a session or spec task. Excludes promoted sources, handoff alone, partial fixes and any claim of integration. | `ADR-feedback-lifecycle-ledger` |  | feedback `status: resolved`, `Disposition` |

## 4. Gates, Host and Integration

| Term | Definition | Owner | Avoid | Code identifiers |
| :--- | :--- | :--- | :--- | :--- |
| **Host** | The main agent of the user's session, local, remote or provider-hosted: it drives Backlog, inline Planning, scheduling, worker acceptance and lifecycle decisions, and carries the user's conversational decisions to Host-authorized CLI operations; in orchestrated mode it delegates exact lifecycle execution to git-operator. Excludes delegated workers and subagent roles, and the agent host product (Codex, Claude Code, Antigravity) that `--host` and host hooks name. | `ARCH-04-1-ecosystem-boundaries` | main session |  |
| **git-operator** | Reusable lifecycle executor for one Host conversation and repository, operating exact current Host-authorized jobs through guarded CLI operations. Excludes production authoring, semantic decisions, approval grants, persistent services and global locking. | `CAP-DLV-delivery-workflows` | resource manager, lifecycle manager | `git-operator` |
| **Commit gate** | Git hook wrapper installed by `devkit gate install` enforcing policy prior to commit. | `CAP-GATE-commit-gates` |  |  |
| **Consolidation** | Merging related closed records into one replacement that keeps every retired ID as an alias without changing any decision or outcome: the `adr-consolidation` and `feedback-consolidation` playbooks and the `FB-consolidated-<area>-<status>` records. Distinct from Compact output and from shortening a document. | `ADR-consolidation-terminology` | compaction | `adr-consolidation`, `feedback-consolidation`, `FB-consolidated-<area>-<status>` |
| **Compact output** | Bounded command execution for AI agents (`devkit run`), capturing full logs to disk while streaming bounded summaries to stdout. | `CAP-CMP-bounded-execution` |  |  |
| **Agent advisory** | Structured error, warning, or notice adhering to the Agent Advisory Protocol (`[ERROR]`, `[WARN]`, `[NOTICE]`) with machine-actionable directives. | `CAP-ADV-agent-advisory-protocol` |  |  |
| **Host hook** | Mechanized execution resource registering an installed service at a native host event (`kind = "hook"`). | `CAP-HOST-lifecycle-observation` |  | `kind = "hook"` |
| **Scoped CLI integration** | The Host-authorized `devkit integration prepare` and `integrate` commands that land committed work through the local or pull-request route after revalidating policy, readiness, source identity and cleanup scope. | `CAP-INT-mcp-services` |  | `devkit integration` |

| **Playbook run** | One bounded maintenance playbook execution, independent of its report or publication. | `CAP-DLV-maintenance-history` | bare run | `run_id`, `playbook` |
| **Run record** | Canonical maintenance evidence, outcome and local publication metadata; excludes report bytes. | `CAP-DLV-maintenance-history` | receipt, artifact | `record.json` |
| **Publication destination** | Credential-free repository and dedicated history branch selected for run publication. | `CAP-DLV-maintenance-history` | bare destination | `destination`, `repository`, `branch` |
| **Source SHA** | HEAD commit inspected at intake; excludes content trees and history commit SHAs. | `CAP-DLV-maintenance-history` | revision | `source_sha` |
