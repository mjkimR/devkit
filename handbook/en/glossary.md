---
generated: true
---
# Glossary

<!-- handbook:provenance -->
> Snapshot of devkit `v0.4.0` at source commit `dcbf48eec3e8`, generated 2026-12-30. The Living Spec under `docs/` prevails on any conflict; this page is not updated between refreshes.
<!-- /handbook:provenance -->

<!-- handbook:generated page -->
The terms of devkit as its documents use them, from the Living Spec glossary.

### 1. Distribution and Packaging

| Term | Definition | Owner |
| :--- | :--- | :--- |
| **Release version** | One human-selected X.Y.Z assigned to changed distributions and their exact-pin dependents; excludes unchanged package and bundle identities. | `ADR-selective-package-versions` |
| **Package version** | A distribution's actual static version, retained when its shipped payload is unchanged; excludes the newest release number. | `ADR-selective-package-versions` |
| **Release inventory** | Completed artifact provenance and compatible actual package versions for one release; excludes an unpublished preparation plan. | `ARCH-07-deployment` |
| **devkit bundle** | devkit's unit of distributable agent assets, declared in `bundle.toml`. Bundles ship instructions, playbooks, rules, workflows, subagents, gates, and guidance fragments. | `CAP-DIST-manifest-spec` |
| **Bundle source snapshot** | Repository-committed source copy of a complete supported content provider, with provenance and explicit refresh through an ordinary local package; excludes governance Snapshot run evaluation and runtime-package vendoring. | `CAP-DIST-in-repo-bundles` |
| **Subagent model level** | Distribution-owned preset (minimal, compact, lean, standard, deep or maximal) selecting native model family and supported effort for a common role contract, with inherit as the default; excludes delivery activity-effort and runtime model routing. | `CAP-DIST-agent-projections` |
| **Preset** | A named asset selection of a bundle (e.g. `core`, `default`). | `CAP-DIST-manifest-spec` |
| **Managed files** | Pristine synchronized copies under `.devkit/managed/<bundle>/`; never edited by hand. | `CAP-DIST-workspace-ownership` |
| **Projections** | Native agent files projected into `.agents/skills/`, `.claude/skills/`, `.claude/agents/`, `.codex/agents/` and `.agents/agents/`. | `CAP-DIST-agent-projections` |
| **Receipt** | `.devkit/installation.json`: records every deployed file, checksum, and origin bundle in one transaction. | `CAP-DIST-sync-and-transactions` |
| **User-global scope** | The installation devkit-dist manages under `~/.config/devkit/` and the hosts' user asset directories with `--global`; excludes a workspace and host settings. | `CAP-DIST-global-scope` |
| **Project override** | Local adaptation of an upstream asset placed under `.devkit/overrides/`, tracked against an upstream baseline. | `CAP-DIST-workspace-ownership` |
| **Alias** | A previous or alternate identifier of a document (`aliases` in its frontmatter) or of a playbook (a previous asset ID in its header's `aliases`). It resolves to the canonical document or playbook and counts as a declaration; it is identity, not a reference. | `CAP-DOCS-document-model` |

### 2. Governance and Verification

| Term | Definition | Owner |
| :--- | :--- | :--- |
| **Governance rule** | A deterministic invariant evaluated by `devkit rules check` with optional automatic repair (`devkit rules fix`). | `CAP-GOV-rules-engine` |
| **Per-file rule facts** | Immutable rule-owned syntax extracted from one logical Python path; persistent reuse is keyed by cached source bytes, explicit extraction context and executing-source fingerprint. Excludes shared AST objects and cross-file judgments. | `CAP-GOV-rule-authoring` |
| **Contract marker** | The optional `contract` pytest marker linking a test to the rules of capability and invariant documents (`<document ID>#<slug>`) it checks; warned about at collection when invalid (a collection error only under strict validation) and collected as rule evidence. Excludes test results and rule phases. | `CAP-DOCS-contract-evidence` |
| **Rule status** | The computed state of a rule of a capability or invariant document (`linked`, `unlinked`, `planned`, `partial`) derived on each call from its in-text marker and its collected contract marker tests; `linked` proves only that a counted test names the rule. A rule an unavailable evidence source could alone link has no status (uncollected, `status=-`). Excludes the document's lifecycle `status`, test results and `covered`/`uncovered` (counted tests only). | `CAP-DOCS-contract-evidence` |
| **Planned rule** | A rule of a capability or invariant document marked with a bare `[planned]`: direction not built yet, implemented only when a task scopes it in; it names no work item. Excludes a `status: planned` document (document-level direction) and a `[partial]` rule (current behavior within a stated limit). | `CAP-DOCS-document-model` |
| **Doc-first authoring** | Writing direction into `docs/` before its code exists, as `[planned]` rules or `status: planned` documents, read as intended and never as live behavior; SDD sessions and adaptive development may do it without a work unit. Excludes drafts held in a proposal's or spec's own records and any statement of unbuilt behavior in an `active` document body. | `ADR-living-spec-lifecycle-status` |
| **Docs-root archive** | The `_archive/` directory of a docs root (`docs/` or a registered `docs/packages/<name>/`) holding retired Living Spec documents and done or dropped milestones under their grouped kind directories (`behavior/capabilities/`, `behavior/usecases/`, `behavior/ux/`, `system/architecture/`, `system/designs/`, `system/domain/`, `reference/operations/`, `direction/invariants/`, `work/roadmap/`); authors move files in and out with `git mv` in the change that sets the status. Excludes the legacy `roadmap/_archive/`, an archive under a kind directory and any move made by `devkit rules fix`. | `CAP-DOCS-document-model` |
| **Logical path** | A document's physical path with its docs-root `_archive/` segment removed when it lies under an archivable directory, otherwise the path itself; Living Spec kind, area, bundle and entrypoint judgments use it, while reads, reported locations and milestone placement use the physical path. Excludes the namespace mapping, which `living_path` composes with it. | `CAP-DOCS-document-model` |
| **Invariant document** | A document that owns every behavior rule of one subject: which states, results and changes are allowed. Excludes the interface of a feature (capability) and what a state means (domain document). | `CAP-DOCS-documentation-ownership` |
| **Model run record** | The file a complete passing run of a TLA+ model writes, with a digest of each input. It proves that the model passed for that text, neither that model and rules agree nor that code follows them. | `CAP-DOCS-invariant-models` |
| **Rule phase** | Execution category of a rule: `linter` or `hygiene`. A run executes one phase: `linter` (the default) runs only linter rules, `hygiene` runs every rule except change-scoped ones. | `CAP-GOV-rules-engine` |
| **Snapshot run** | Rule execution against an exact Git snapshot: staged tree (`devkit rules check --staged`) or base commit comparison (`--ci --base <ref>`). | `CAP-GOV-rules-engine` |
| **Steering value** | A governing priority with scope, precedence and a responsible decision maker, kept in `direction/steering/`. A glossary entry or a directory grants no authority. | `ADR-human-decision-authority`, `ADR-purpose-grouped-docs` |
| **Intent record** | An ID-free original or sourced summary of one recurring human choice, with its scope, priority, reason, accepted cost and freedoms as stated. Excludes contract rules and the agreed intent of one task. | `CAP-DOCS-documentation-ownership` |
| **Settled decision** | A value, accepted cost, freedom or commitment that the responsible person decided and that still holds, wherever it is recorded. Excludes an agent's inference and a choice that only a gate policy accepted. | `CAP-HARN-agent-guidance` |
| **Knowledge** | A supporting document that organizes verified, reusable findings or terms by topic, with evidence and limits from internal or external sources. | `CAP-DOCS-document-model` |
| **Background document** | An ID-free Markdown file directly in `docs/reference/background/` (project-wide background: the glossary, product, style) or in a registered namespace's `docs/packages/<name>/reference/background/` (package background), one per topic, with only `title` and `summary` frontmatter; `devkit get-context docs` lists the root ones in each agent context and a namespace's when the working directory is inside that package, and an agent reads a body when a decision concerns its summary. Excludes contracts (capabilities, use cases, architecture, decisions), evidence (materials) and package glossaries. | `ADR-steering-documents`, `ADR-namespace-steering-directories` |
| **UX document** | A Living Spec document (`UX-<slug>`, kind `ux`) describing one interface element a person sees and operates, a screen, modal or panel, by purpose, content tree, states and interactions; use case steps cite it and each interaction names the step it serves. Excludes visual style and the wireframe medium. | `ADR-ux-screens` |
| **UX object register** | The background file `docs/reference/background/ux-objects.md` listing each object's representations and calls to action per role, for the objects the use cases with UX documents touch; created with a project's first UX document, never seeded. | `ADR-ux-screens` |
| **Volatile remark** | A non-actionable situational fact about current behaviour kept as one id-less file under a docs root's `remarks/<area>/`; not feedback, not a `[partial]` rule, not an operations document and not adaptive-dev current context. | `CAP-DOCS-volatile-remarks` |

### 3. Delivery Workflows and Tasks

| Term | Definition | Owner |
| :--- | :--- | :--- |
| **Development approach** | A choice of `sdd` or `adaptive-dev`. The shared project value supplies the default. A task inherits it or takes an explicit choice for one request through completion, including retries, batches and delegation across checkouts. A Unit or batch does not identify the request. The choice grants no publication authority. | `CAP-DIST-sync-and-transactions` |
| **Neutral request** | A queued proposal with no delivery task or selected approach. | `INV-request-ownership` |
| **Adaptive workspace** | A dated spec anchor and optional notes for one Adaptive attempt, distinct from the project checkpoint. | `CAP-DLV-adaptive-development` |
| **Pickup evidence** | The retained origin, source revision, task and file destinations that connect a request to its new owner. | `DESIGN-proposal-handoff` |
| **Adaptive development** | The development approach (`adaptive-dev`) that iterates a product through clarification, research, implementation and usage verification without per-change SDD records, and may remain a project's approach; SDD adoption is the explicit `sdd-baseline` procedure. Excludes SDD Units, envelopes and immutable experiment history. | `CAP-DLV-adaptive-development` |
| **Adaptive-dev current context** | Mutable current product facts the Host writes to resume adaptive development, under a `Source:` line naming the last work commit described and the fixed headings Goal and intended usage, Retained decisions and current choices, Documents, Run and verify, In flight, Open questions and limitations and Next useful action, followed by extension headings; excludes SDD Units/envelopes, transcripts and immutable experiment history. | `CAP-DLV-adaptive-development` |
| **Adaptive extension** | What a selected domain bundle's extension file and the project's `[tool.devkit-adaptive]` table add to the adaptive-dev kernel: domain roles, kernel role overlays, tier checks, named gates, Host-only paths, ignored document paths, entry routes and current-context headings; excludes edits to kernel assets. | `CAP-DLV-adaptive-kernel` |
| **Task tier** | The checks that extensions declare for the changed paths of one adaptive-dev task, which pass before the work lands; excludes the project's complete verification. | `CAP-DLV-adaptive-development` |
| **Batch sequence** | A series of adaptive-dev landings for one goal too large to land in one go, each in a working state, with one in-place In flight pointer and a check of the goal's results at the end; excludes SDD task waves, their handoff journal and `wave check`. | `CAP-DLV-adaptive-development` |
| **Batch tier** | The checks that extensions declare for adaptive-dev tasks that land together, which pass before landing, with roles and document targets the Host uses by judgment; excludes per-task checks, on-demand gates and post-landing verification. | `CAP-DLV-adaptive-development` |
| **Idea discovery** | An explicitly invoked conversation (`/discovery`) that refines a half-formed idea through minimum interviewing, bounded exploration and pressure-testing into concrete proposals and a next decision; excludes automatic delivery, mandatory research reports and implementation. | `CAP-DLV-idea-discovery` |
| **Deep research** | An explicitly invoked, approach-neutral team investigation (`/deep-research`) retained as one indexed material under `docs/reference/materials/` and cited by its `MAT-<slug>` ID; excludes product iteration, approach policy, delivery records and committing the result. | `CAP-DLV-deep-research` |
| **Work scope observation** | Invocation-local evidence from one snapshot, pinned branch tree or accessible worktree, with task attribution, provenance and missing layers; excludes a persistent registry revision or write authority. | `CAP-COLL-work-scope-registry` |
| **Workflow** | A multi-stage delivery procedure declared as data (`kind = "workflow"`): ordered stages with entry/exit checks, approval gates, and returns. | `CAP-DLV-workflow-orchestration` |
| **Proposal Planning** | The SDD activity that settles a proposal's direction on its `plan-<slug>` branch, from draft through the user's `plan-accept` to handoff to a spec bundle. Excludes Development and adaptive development. | `CAP-DLV-proposal-planning` |
| **Unit** | A directory driven by a workflow, tracked by its anchor file (e.g. `spec.md` or `proposal.md`). | `CAP-DLV-workflow-orchestration` |
| **Stage** | A discrete step in a workflow (`intent`, `specify`, `build-verify`, `handoff`); evaluates whether checks are met. | `CAP-DLV-workflow-definitions` |
| **Segment** | The execution span during which a Unit is bound to a single workflow definition; reset upon workflow handoff. | `CAP-DLV-workflow-orchestration` |
| **Gate** | A workflow stage that pauses for an explicit human or automated decision. | `CAP-DLV-workflow-definitions` |
| **Envelope** | A structured YAML file recording the findings, questions, problems, or resolution of a workflow stage. | `CAP-DLV-workflow-envelopes` |
| **Task worktree** | An isolated Git worktree created on an activity branch (`plan-<slug>`, `dev-<slug>`) for parallel task execution. | `CAP-WT-task-worktrees` |
| **Task wave** | A numbered group of tasks verified together within one spec. The independently scheduled activity owns the worktree shared by its waves. | `CAP-DLV-spec-bundles` |
| **Source feedback** | Explicit FB IDs whose observations and received scope an authorized task addresses; recorded in the proposal/spec body or session agreement. Excludes unrelated observations captured during the task. | `ADR-feedback-lifecycle-ledger` |
| **Direct acceptance** | The user's `plan-accept` of an eligible draft given on sight in Backlog and recorded on the base checkout, without a Planning run. Excludes any `activity-effort`, Planning `worker` envelope or acceptance without the user. | `ADR-proposal-acceptance` |
| **Session reclassification** | Deleting a queued draft without PADRs on the user's explicit decision at pickup, preserving its open feedback, to do the work as a `session` task under a new slug; the one lowering of depth besides a proposal's handoff. Excludes proposals in review or accepted and spec Units. | `ADR-delivery-classification` |
| **Feedback promotion** | Closing feedback by routing an observation to identified follow-up work, which owns subsequent tracking. Excludes any claim that the observation has been fixed or verified. | `ADR-feedback-lifecycle-ledger` |
| **Feedback resolution** | Closing an explicitly linked open observation through a direct verified fix without promotion, in a session or spec task. Excludes promoted sources, handoff alone, partial fixes and any claim of integration. | `ADR-feedback-lifecycle-ledger` |

### 4. Gates, Host and Integration

| Term | Definition | Owner |
| :--- | :--- | :--- |
| **Host** | The main agent of the user's session, local, remote or provider-hosted: it drives Backlog, inline Planning, scheduling, worker acceptance and lifecycle decisions, and carries the user's conversational decisions to Host-authorized CLI operations; in orchestrated mode it delegates exact lifecycle execution to git-operator. Excludes delegated workers and subagent roles, and the agent host product (Codex, Claude Code, Antigravity) that `--host` and host hooks name. | `ARCH-04-1-ecosystem-boundaries` |
| **git-operator** | Reusable lifecycle executor for one Host conversation and repository, operating exact current Host-authorized jobs through guarded CLI operations. Excludes production authoring, semantic decisions, approval grants, persistent services and global locking. | `CAP-DLV-delivery-workflows` |
| **Commit gate** | Git hook wrapper installed by `devkit gate install` enforcing policy prior to commit. | `CAP-GATE-commit-gates` |
| **Consolidation** | Merging related closed records into one replacement that keeps every retired ID as an alias without changing any decision or outcome: the `adr-consolidation` and `feedback-consolidation` playbooks and the `FB-consolidated-<area>-<status>` records. Distinct from Compact output and from shortening a document. | `ADR-consolidation-terminology` |
| **Compact output** | Bounded command execution for AI agents (`devkit run`), capturing full logs to disk while streaming bounded summaries to stdout. | `CAP-CMP-bounded-execution` |
| **Shared symbol** | A function, class or component whose definition carries a marker with its topic, its use and its limits. Excludes code that several callers import without a marker. | `CAP-HARN-shared-code` |
| **Shared code map** | The view of the shared symbols by topic and of the unmarked functions of one package, read from the source on every call. | `CAP-HARN-shared-code` |
| **Agent advisory** | Structured error, warning, or notice adhering to the Agent Advisory Protocol (`[ERROR]`, `[WARN]`, `[NOTICE]`) with machine-actionable directives. | `CAP-ADV-agent-advisory-protocol` |
| **Lead** | A subagent that owns one independent task, one per task when the user asks for leads: it splits the task, dispatches the parts to its own subagents and returns one checked result to the agent that started it. Excludes the Host and SDD activity workers. | `CAP-DIST-essential-bundle` |
| **Host hook** | Mechanized execution resource registering an installed service at a native host event (`kind = "hook"`). | `CAP-HOST-lifecycle-observation` |
| **Scoped CLI integration** | The Host-authorized `devkit integration prepare` and `integrate` commands that land committed work through the local or pull-request route after revalidating policy, readiness, source identity and cleanup scope. | `CAP-INT-mcp-services` |
| **Source SHA** | The commit a report, review or acceptance is bound to; excludes content tree hashes. | `CAP-DLV-proposal-acceptance` |
<!-- /handbook:generated -->
