---
generated: true
---
# 용어집

<!-- handbook:provenance -->
> 소스 커밋 `dcbf48eec3e8` 기준 devkit `v0.4.0` 스냅숏이며 2026-12-30에 생성되었습니다. 내용이 다르면 `docs/`의 Living Spec이 우선하며, 이 페이지는 다음 갱신 전까지 바뀌지 않습니다.
<!-- /handbook:provenance -->

<!-- handbook:generated page -->
devkit 문서가 쓰는 용어이며 Living Spec 용어집에서 생성됩니다.

### 1. Distribution and Packaging

| 용어 | 번역어 | 정의 | 출처 |
| :--- | :--- | :--- | :--- |
| **Release version** | 릴리스 버전 | One human-selected X.Y.Z assigned to changed distributions and their exact-pin dependents; excludes unchanged package and bundle identities. | `ADR-selective-package-versions` |
| **Package version** | 패키지 버전 | A distribution's actual static version, retained when its shipped payload is unchanged; excludes the newest release number. | `ADR-selective-package-versions` |
| **Release inventory** | 릴리스 인벤토리 | Completed artifact provenance and compatible actual package versions for one release; excludes an unpublished preparation plan. | `ARCH-07-deployment` |
| **devkit bundle** | devkit 번들 | devkit's unit of distributable agent assets, declared in `bundle.toml`. Bundles ship instructions, playbooks, rules, workflows, subagents, gates, and guidance fragments. | `CAP-DIST-manifest-spec` |
| **Bundle source snapshot** | 번들 소스 스냅샷 | Repository-committed source copy of a complete supported content provider, with provenance and explicit refresh through an ordinary local package; excludes governance Snapshot run evaluation and runtime-package vendoring. | `CAP-DIST-in-repo-bundles` |
| **Subagent model level** | 서브에이전트 모델 수준 | Distribution-owned preset (minimal, compact, lean, standard, deep or maximal) selecting native model family and supported effort for a common role contract, with inherit as the default; excludes delivery activity-effort and runtime model routing. | `CAP-DIST-agent-projections` |
| **Preset** | 프리셋 | A named asset selection of a bundle (e.g. `core`, `default`). | `CAP-DIST-manifest-spec` |
| **Managed files** | 관리 파일 | Pristine synchronized copies under `.devkit/managed/<bundle>/`; never edited by hand. | `CAP-DIST-workspace-ownership` |
| **Projections** | 프로젝션 | Native agent files projected into `.agents/skills/`, `.claude/skills/`, `.claude/agents/`, `.codex/agents/` and `.agents/agents/`. | `CAP-DIST-agent-projections` |
| **Receipt** | 설치 기록 | `.devkit/installation.json`: records every deployed file, checksum, and origin bundle in one transaction. | `CAP-DIST-sync-and-transactions` |
| **User-global scope** | 사용자 전역 범위 | The installation devkit-dist manages under `~/.config/devkit/` and the hosts' user asset directories with `--global`; excludes a workspace and host settings. | `CAP-DIST-global-scope` |
| **Project override** | 프로젝트 오버라이드 | Local adaptation of an upstream asset placed under `.devkit/overrides/`, tracked against an upstream baseline. | `CAP-DIST-workspace-ownership` |
| **Alias** | 별칭 | A previous or alternate identifier of a document (`aliases` in its frontmatter) or of a playbook (a previous asset ID in its header's `aliases`). It resolves to the canonical document or playbook and counts as a declaration; it is identity, not a reference. | `CAP-DOCS-document-model` |

### 2. Governance and Verification

| 용어 | 번역어 | 정의 | 출처 |
| :--- | :--- | :--- | :--- |
| **Governance rule** | 거버넌스 규칙 | A deterministic invariant evaluated by `devkit rules check` with optional automatic repair (`devkit rules fix`). | `CAP-GOV-rules-engine` |
| **Per-file rule facts** | 파일별 규칙 팩트 | Immutable rule-owned syntax extracted from one logical Python path; persistent reuse is keyed by cached source bytes, explicit extraction context and executing-source fingerprint. Excludes shared AST objects and cross-file judgments. | `CAP-GOV-rule-authoring` |
| **Contract marker** | 계약 마커 | The optional `contract` pytest marker linking a test to the rules of capability and invariant documents (`<document ID>#<slug>`) it checks; warned about at collection when invalid (a collection error only under strict validation) and collected as rule evidence. Excludes test results and rule phases. | `CAP-DOCS-contract-evidence` |
| **Rule status** | 규칙 상태 | The computed state of a rule of a capability or invariant document (`linked`, `unlinked`, `planned`, `partial`) derived on each call from its in-text marker and its collected contract marker tests; `linked` proves only that a counted test names the rule. A rule an unavailable evidence source could alone link has no status (uncollected, `status=-`). Excludes the document's lifecycle `status`, test results and `covered`/`uncovered` (counted tests only). | `CAP-DOCS-contract-evidence` |
| **Planned rule** | 계획된 규칙 | A rule of a capability or invariant document marked with a bare `[planned]`: direction not built yet, implemented only when a task scopes it in; it names no work item. Excludes a `status: planned` document (document-level direction) and a `[partial]` rule (current behavior within a stated limit). | `CAP-DOCS-document-model` |
| **Doc-first authoring** | 문서 우선 작성 | Writing direction into `docs/` before its code exists, as `[planned]` rules or `status: planned` documents, read as intended and never as live behavior; SDD sessions and adaptive development may do it without a work unit. Excludes drafts held in a proposal's or spec's own records and any statement of unbuilt behavior in an `active` document body. | `ADR-living-spec-lifecycle-status` |
| **Docs-root archive** | 문서 루트 보관소 | The `_archive/` directory of a docs root (`docs/` or a registered `docs/packages/<name>/`) holding retired Living Spec documents and done or dropped milestones under their grouped kind directories (`behavior/capabilities/`, `behavior/usecases/`, `behavior/ux/`, `system/architecture/`, `system/designs/`, `system/domain/`, `reference/operations/`, `direction/invariants/`, `work/roadmap/`); authors move files in and out with `git mv` in the change that sets the status. Excludes the legacy `roadmap/_archive/`, an archive under a kind directory and any move made by `devkit rules fix`. | `CAP-DOCS-document-model` |
| **Logical path** | 논리 경로 | A document's physical path with its docs-root `_archive/` segment removed when it lies under an archivable directory, otherwise the path itself; Living Spec kind, area, bundle and entrypoint judgments use it, while reads, reported locations and milestone placement use the physical path. Excludes the namespace mapping, which `living_path` composes with it. | `CAP-DOCS-document-model` |
| **Invariant document** | 불변 조건 문서 | A document that owns every behavior rule of one subject: which states, results and changes are allowed. Excludes the interface of a feature (capability) and what a state means (domain document). | `CAP-DOCS-documentation-ownership` |
| **Model run record** | 모델 실행 기록 | The file a complete passing run of a TLA+ model writes, with a digest of each input. It proves that the model passed for that text, neither that model and rules agree nor that code follows them. | `CAP-DOCS-invariant-models` |
| **Rule phase** | 규칙 페이즈 | Execution category of a rule: `linter` or `hygiene`. A run executes one phase: `linter` (the default) runs only linter rules, `hygiene` runs every rule except change-scoped ones. | `CAP-GOV-rules-engine` |
| **Snapshot run** | 스냅샷 실행 | Rule execution against an exact Git snapshot: staged tree (`devkit rules check --staged`) or base commit comparison (`--ci --base <ref>`). | `CAP-GOV-rules-engine` |
| **Steering value** | 프로젝트 지향 가치 | A governing priority with scope, precedence and a responsible decision maker, kept in `direction/steering/`. A glossary entry or a directory grants no authority. | `ADR-human-decision-authority`, `ADR-purpose-grouped-docs` |
| **Intent record** | 의도 기록 | An ID-free original or sourced summary of one recurring human choice, with its scope, priority, reason, accepted cost and freedoms as stated. Excludes contract rules and the agreed intent of one task. | `CAP-DOCS-documentation-ownership` |
| **Settled decision** | 확정된 결정 | A value, accepted cost, freedom or commitment that the responsible person decided and that still holds, wherever it is recorded. Excludes an agent's inference and a choice that only a gate policy accepted. | `CAP-HARN-agent-guidance` |
| **Knowledge** | 지식 | A supporting document that organizes verified, reusable findings or terms by topic, with evidence and limits from internal or external sources. | `CAP-DOCS-document-model` |
| **Background document** | 배경 문서 | An ID-free Markdown file directly in `docs/reference/background/` (project-wide background: the glossary, product, style) or in a registered namespace's `docs/packages/<name>/reference/background/` (package background), one per topic, with only `title` and `summary` frontmatter; `devkit get-context docs` lists the root ones in each agent context and a namespace's when the working directory is inside that package, and an agent reads a body when a decision concerns its summary. Excludes contracts (capabilities, use cases, architecture, decisions), evidence (materials) and package glossaries. | `ADR-steering-documents`, `ADR-namespace-steering-directories` |
| **UX document** | UX 문서 | A Living Spec document (`UX-<slug>`, kind `ux`) describing one interface element a person sees and operates, a screen, modal or panel, by purpose, content tree, states and interactions; use case steps cite it and each interaction names the step it serves. Excludes visual style and the wireframe medium. | `ADR-ux-screens` |
| **UX object register** | UX 객체 목록 | The background file `docs/reference/background/ux-objects.md` listing each object's representations and calls to action per role, for the objects the use cases with UX documents touch; created with a project's first UX document, never seeded. | `ADR-ux-screens` |
| **Volatile remark** | 임시 메모 | A non-actionable situational fact about current behaviour kept as one id-less file under a docs root's `remarks/<area>/`; not feedback, not a `[partial]` rule, not an operations document and not adaptive-dev current context. | `CAP-DOCS-volatile-remarks` |

### 3. Delivery Workflows and Tasks

| 용어 | 번역어 | 정의 | 출처 |
| :--- | :--- | :--- | :--- |
| **Development approach** | 개발 방식 | A choice of `sdd` or `adaptive-dev`. The shared project value supplies the default. A task inherits it or takes an explicit choice for one request through completion, including retries, batches and delegation across checkouts. A Unit or batch does not identify the request. The choice grants no publication authority. | `CAP-DIST-sync-and-transactions` |
| **Neutral request** | 중립 요청 | A queued proposal with no delivery task or selected approach. | `INV-request-ownership` |
| **Adaptive workspace** | 적응형 작업 공간 | A dated spec anchor and optional notes for one Adaptive attempt, distinct from the project checkpoint. | `CAP-DLV-adaptive-development` |
| **Pickup evidence** | 인수 근거 | The retained origin, source revision, task and file destinations that connect a request to its new owner. | `DESIGN-proposal-handoff` |
| **Adaptive development** | 적응형 개발 | The development approach (`adaptive-dev`) that iterates a product through clarification, research, implementation and usage verification without per-change SDD records, and may remain a project's approach; SDD adoption is the explicit `sdd-baseline` procedure. Excludes SDD Units, envelopes and immutable experiment history. | `CAP-DLV-adaptive-development` |
| **Adaptive-dev current context** | 적응형 개발 현재 컨텍스트 | Mutable current product facts the Host writes to resume adaptive development, under a `Source:` line naming the last work commit described and the fixed headings Goal and intended usage, Retained decisions and current choices, Documents, Run and verify, In flight, Open questions and limitations and Next useful action, followed by extension headings; excludes SDD Units/envelopes, transcripts and immutable experiment history. | `CAP-DLV-adaptive-development` |
| **Adaptive extension** | 적응형 확장 | What a selected domain bundle's extension file and the project's `[tool.devkit-adaptive]` table add to the adaptive-dev kernel: domain roles, kernel role overlays, tier checks, named gates, Host-only paths, ignored document paths, entry routes and current-context headings; excludes edits to kernel assets. | `CAP-DLV-adaptive-kernel` |
| **Task tier** | 작업 단위 검사 | The checks that extensions declare for the changed paths of one adaptive-dev task, which pass before the work lands; excludes the project's complete verification. | `CAP-DLV-adaptive-development` |
| **Batch sequence** | 배치 시퀀스 | A series of adaptive-dev landings for one goal too large to land in one go, each in a working state, with one in-place In flight pointer and a check of the goal's results at the end; excludes SDD task waves, their handoff journal and `wave check`. | `CAP-DLV-adaptive-development` |
| **Batch tier** | 일괄 검사 | The checks that extensions declare for adaptive-dev tasks that land together, which pass before landing, with roles and document targets the Host uses by judgment; excludes per-task checks, on-demand gates and post-landing verification. | `CAP-DLV-adaptive-development` |
| **Idea discovery** | 아이디어 발굴 | An explicitly invoked conversation (`/discovery`) that refines a half-formed idea through minimum interviewing, bounded exploration and pressure-testing into concrete proposals and a next decision; excludes automatic delivery, mandatory research reports and implementation. | `CAP-DLV-idea-discovery` |
| **Deep research** | 심층 조사 | An explicitly invoked, approach-neutral team investigation (`/deep-research`) retained as one indexed material under `docs/reference/materials/` and cited by its `MAT-<slug>` ID; excludes product iteration, approach policy, delivery records and committing the result. | `CAP-DLV-deep-research` |
| **Work scope observation** | 작업 범위 관찰 | Invocation-local evidence from one snapshot, pinned branch tree or accessible worktree, with task attribution, provenance and missing layers; excludes a persistent registry revision or write authority. | `CAP-COLL-work-scope-registry` |
| **Workflow** | 워크플로 | A multi-stage delivery procedure declared as data (`kind = "workflow"`): ordered stages with entry/exit checks, approval gates, and returns. | `CAP-DLV-workflow-orchestration` |
| **Proposal Planning** | 제안 계획 | The SDD activity that settles a proposal's direction on its `plan-<slug>` branch, from draft through the user's `plan-accept` to handoff to a spec bundle. Excludes Development and adaptive development. | `CAP-DLV-proposal-planning` |
| **Unit** | 유닛 | A directory driven by a workflow, tracked by its anchor file (e.g. `spec.md` or `proposal.md`). | `CAP-DLV-workflow-orchestration` |
| **Stage** | 단계 | A discrete step in a workflow (`intent`, `specify`, `build-verify`, `handoff`); evaluates whether checks are met. | `CAP-DLV-workflow-definitions` |
| **Segment** | 세그먼트 | The execution span during which a Unit is bound to a single workflow definition; reset upon workflow handoff. | `CAP-DLV-workflow-orchestration` |
| **Gate** | 게이트 | A workflow stage that pauses for an explicit human or automated decision. | `CAP-DLV-workflow-definitions` |
| **Envelope** | 엔벨로프 | A structured YAML file recording the findings, questions, problems, or resolution of a workflow stage. | `CAP-DLV-workflow-envelopes` |
| **Task worktree** | 작업 워크트리 | An isolated Git worktree created on an activity branch (`plan-<slug>`, `dev-<slug>`) for parallel task execution. | `CAP-WT-task-worktrees` |
| **Task wave** | 작업 묶음 | A numbered group of tasks verified together within one spec. The independently scheduled activity owns the worktree shared by its waves. | `CAP-DLV-spec-bundles` |
| **Source feedback** | 출처 피드백 | Explicit FB IDs whose observations and received scope an authorized task addresses; recorded in the proposal/spec body or session agreement. Excludes unrelated observations captured during the task. | `ADR-feedback-lifecycle-ledger` |
| **Direct acceptance** | 직접 수락 | The user's `plan-accept` of an eligible draft given on sight in Backlog and recorded on the base checkout, without a Planning run. Excludes any `activity-effort`, Planning `worker` envelope or acceptance without the user. | `ADR-proposal-acceptance` |
| **Session reclassification** | 세션 재분류 | Deleting a queued draft without PADRs on the user's explicit decision at pickup, preserving its open feedback, to do the work as a `session` task under a new slug; the one lowering of depth besides a proposal's handoff. Excludes proposals in review or accepted and spec Units. | `ADR-delivery-classification` |
| **Feedback promotion** | 피드백 승격 | Closing feedback by routing an observation to identified follow-up work, which owns subsequent tracking. Excludes any claim that the observation has been fixed or verified. | `ADR-feedback-lifecycle-ledger` |
| **Feedback resolution** | 피드백 해결 | Closing an explicitly linked open observation through a direct verified fix without promotion, in a session or spec task. Excludes promoted sources, handoff alone, partial fixes and any claim of integration. | `ADR-feedback-lifecycle-ledger` |

### 4. Gates, Host and Integration

| 용어 | 번역어 | 정의 | 출처 |
| :--- | :--- | :--- | :--- |
| **Host** | Host | The main agent of the user's session, local, remote or provider-hosted: it drives Backlog, inline Planning, scheduling, worker acceptance and lifecycle decisions, and carries the user's conversational decisions to Host-authorized CLI operations; in orchestrated mode it delegates exact lifecycle execution to git-operator. Excludes delegated workers and subagent roles, and the agent host product (Codex, Claude Code, Antigravity) that `--host` and host hooks name. | `ARCH-04-1-ecosystem-boundaries` |
| **git-operator** | Git 작업 실행자 | Reusable lifecycle executor for one Host conversation and repository, operating exact current Host-authorized jobs through guarded CLI operations. Excludes production authoring, semantic decisions, approval grants, persistent services and global locking. | `CAP-DLV-delivery-workflows` |
| **Commit gate** | 커밋 게이트 | Git hook wrapper installed by `devkit gate install` enforcing policy prior to commit. | `CAP-GATE-commit-gates` |
| **Consolidation** | 통합 정리 | Merging related closed records into one replacement that keeps every retired ID as an alias without changing any decision or outcome: the `adr-consolidation` and `feedback-consolidation` playbooks and the `FB-consolidated-<area>-<status>` records. Distinct from Compact output and from shortening a document. | `ADR-consolidation-terminology` |
| **Compact output** | 컴팩트 출력 | Bounded command execution for AI agents (`devkit run`), capturing full logs to disk while streaming bounded summaries to stdout. | `CAP-CMP-bounded-execution` |
| **Shared symbol** | 공유 심벌 | A function, class or component whose definition carries a marker with its topic, its use and its limits. Excludes code that several callers import without a marker. | `CAP-HARN-shared-code` |
| **Shared code map** | 공유 코드 지도 | The view of the shared symbols by topic and of the unmarked functions of one package, read from the source on every call. | `CAP-HARN-shared-code` |
| **Agent advisory** | 에이전트 어드바이저리 | Structured error, warning, or notice adhering to the Agent Advisory Protocol (`[ERROR]`, `[WARN]`, `[NOTICE]`) with machine-actionable directives. | `CAP-ADV-agent-advisory-protocol` |
| **Lead** | 리드 | A subagent that owns one independent task, one per task when the user asks for leads: it splits the task, dispatches the parts to its own subagents and returns one checked result to the agent that started it. Excludes the Host and SDD activity workers. | `CAP-DIST-essential-bundle` |
| **Host hook** | 호스트 훅 | Mechanized execution resource registering an installed service at a native host event (`kind = "hook"`). | `CAP-HOST-lifecycle-observation` |
| **Scoped CLI integration** | 범위 지정 CLI 통합 | The Host-authorized `devkit integration prepare` and `integrate` commands that land committed work through the local or pull-request route after revalidating policy, readiness, source identity and cleanup scope. | `CAP-INT-mcp-services` |
| **Source SHA** | 소스 SHA | The commit a report, review or acceptance is bound to; excludes content tree hashes. | `CAP-DLV-proposal-acceptance` |
<!-- /handbook:generated -->
