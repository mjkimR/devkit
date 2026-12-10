---
id: SPEC-adaptive-orchestration-kernel
title: Recast adaptive-dev as a thin orchestration kernel
summary: 'Recast adaptive-dev as a thin orchestration kernel that domain bundles build on: lift the generic parts g-producer proved, remove the unused ledger, roles and templates, and tier verification and document sync.'
status: planned
created: 2026-12-10
related_capabilities: []
related_usecases: []
workflow: sdd-spec-feature
---
<!-- devkit:skeleton -->

# [SPEC-adaptive-orchestration-kernel] Recast adaptive-dev as a thin orchestration kernel

## 1. Problem Statement & Motivation

Handed off from proposal PROP-adaptive-orchestration-kernel on 2026-12-10.
- **Preserved Materials**: `docs/materials/2026-12/20261210-adaptive-orchestration-kernel`
- Target Docs Blueprint: `PROP-adaptive-orchestration-kernel-target` (Living Spec targets for this plan and reconcile.md)

### 1. Background & Hypothesis

The only adaptive-dev consumer found, `g-workshop-mercenary` (approach `adaptive-dev`), installs no `adaptive-dev`
bundle asset. Its delivery runs on the `g-producer` bundle of `g-foundation`, which replaces adaptive-dev's routing
and roles and was designed to work without adaptive CLI or role assets (its adaptive-production-entry decision record).
Observed on 2026-12-10, read-only:

- The `devkit adaptive assignment` ledger has no records in either repository; g-producer tracks dispatch with its
  own `wave_boundary.py` (dirty-at-assign record, write-path audit) and `check_handoff_links.py`.
- The swarm roles (planner, worker, verifier), the product roles (clarifier, researcher, usage-reviewer), the
  current-context template, `adaptive-import` and `agent-asset-conversion` are not installed anywhere reviewed.
- The consumer's `.devkit/adaptive-dev.md` was last updated 125 commits ago and names a deleted branch: a
  hand-maintained context file goes stale.
- Meanwhile the SDD path gained orchestrated mode (units in worktrees, waves of leaves, tiered wave checks), so
  "orchestration" no longer distinguishes adaptive-dev; "no per-change records" still does.

Hypothesis: adaptive-dev is most useful as a thin orchestration kernel that a domain bundle (such as g-producer)
builds on: the approach switch, doc-first direction, a tiered verification contract and a deterministic document-sync
step, plus the generic dispatch safeguards g-producer proved. Everything no consumer uses is removed. Breaking
changes on upgrade are accepted (user decision); the consumer is a pilot.

Settled by the user during Planning: g-producer is rebuilt in this round, so its current shape and its independence
decision (g-foundation's adaptive-production-entry decision record) constrain nothing; the kernel is designed first and
g-producer is its first consumer, rebuilt on top of it. Customization is a primary goal: a domain bundle plugs in its
own roles or overlays of generic ones, domain checks in the verification tiers, evidence tools, document-sync inputs
and routing without forking or overriding kernel text. Implementation in g-foundation stays that repository's
follow-up; its target shape belongs to this design.

## 2. User Stories

- **US-1**: As a developer/agent, I want to implement Recast adaptive-dev as a thin orchestration kernel so that system capabilities are extended.

## 3. Non-Goals

1. **Scope Excluded**: <what this change will not do>

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] <scenario>
- **Given** <precondition>
- **When** <action>
- **Then** <expected result>

## 5. Carried Proposal Notes

Sections of the proposal that did not map to a spec section. Trim or promote them while drafting; they are not contracts.

### 2. Technical Spike Questions

- **Q1 Identity**: should adaptive-dev stay a repository-level approach, become a kernel that domain bundles
  require, or be reduced to the approach value alone (with the bundle deleted)? Compare all three, with the
  per-task alternative (record-free batches inside an SDD repository) as an explicit option.
- **Q2 Lift**: which g-producer parts are domain-neutral (dispatch boundary and write-path audit, handoff link
  check, planner/implementation-worker/reviewer/documenter contracts) and what shape should they take in devkit
  (CLI, rule, role overlay)? Game-specific critics and probes stay in g-producer.
- **Q3 Remove**: confirm removal of the assignment ledger CLI (~1.1k LOC + tests), swarm and product roles,
  current-context template; decide where `adaptive-import` and `agent-asset-conversion` go (authoring bundle,
  own bundle, or deletion).
- **Q4 Verification**: tiered contract — cheap deterministic checks per returned task, expensive checks (e2e,
  full suite, review) once per batch — aligned with ADR-wave-check-tiers; this changes CAP-DLV-adaptive-development
  rule 9 and needs an ADR.
- **Q5 Document sync**: replace the hand-maintained context file with a deterministic step at batch end (changed
  paths → `devkit docs list --file` → documents to review), and decide what, if anything, of the context file stays.
- **Q6 Consumer migration**: what g-foundation/g-producer must change to build on the kernel (out of this
  repository; record as a follow-up for that repository, not work here).
- **Q7 Extension model**: which extension points the kernel offers (roles and overlays, tier checks, evidence
  tools, document-sync inputs, routing), in what form (bundle asset kinds, config, role overlays, entry points), how a
  domain bundle's extension stays testable without forking kernel text, and the g-producer rebuild as the reference
  consumer (what it keeps as domain-specific, what it drops in favor of the kernel).

### 3. Proposed Design & Impact

Evidence: `docs/materials/2026-12/20261210-adaptive-orchestration-kernel/20261210-adaptive-orchestration-kernel-evidence.md` (scouts historical Git `df85a79977d40449ac4bbc399a53718182e03bb9:docs/proposals/PROP-adaptive-orchestration-kernel/envelopes/scout-01.yaml` to
`scout-03.yaml`), `docs/materials/2026-12/20261210-adaptive-orchestration-kernel/20261210-adaptive-orchestration-kernel-moonshot.md`, the reference consumer in
`docs/materials/2026-12/20261210-adaptive-orchestration-kernel/20261210-adaptive-orchestration-kernel-g-producer-rebuild.md`, and challenger round 1
(historical Git `df85a79977d40449ac4bbc399a53718182e03bb9:docs/proposals/PROP-adaptive-orchestration-kernel/envelopes/challenger-01.yaml`, folded below). The user answered `q1` to `q6` (historical Git `df85a79977d40449ac4bbc399a53718182e03bb9:docs/proposals/PROP-adaptive-orchestration-kernel/envelopes/answer-01.yaml`), choosing
each recommended option; the design below is settled.

#### Design

`adaptive-dev` stays a repository-level approach value. The `adaptive-dev` bundle becomes an orchestration kernel:
one entry skill, kernel references, five kernel role overlays, a current-context template and four small deterministic
command groups (`devkit adaptive extensions`, `plan`, `boundary`, `context`). A domain bundle selected beside it
extends the kernel through one declared extension file and its own assets, never by editing or overriding kernel text.
Everything else the bundle and CLI ship today is removed.

- The project selects `adaptive-dev` and one or more domain bundles; each domain bundle ships
  `adaptive/extension.toml` plus its own overlays, roles, references and check scripts.
- At start the entry resolves the extensions (`extensions show`) into merged roles, checks, gates, document inputs and
  routes.
- Per task: `boundary snapshot` records scope and authority, the Host dispatches, and on return the task tier runs
  `boundary audit` and the `plan --tier task` checks.
- Per batch: the batch tier runs the `plan --tier batch` checks, one combined-diff review, the document step and
  `context check`; named gates run on demand; after landing the existing post-landing verification runs.

#### Planning decisions

- **D1 (Q1, identity; user, `q1` (a) and `q6` (a))**: the approach value stays (`configuration.development.approach = "adaptive-dev"`), and
  the bundle becomes the kernel domain bundles build on. A bundle-level `requires` does not exist
  (`CAP-DIST-manifest-spec`), so "building on" means the project selects both bundles and the domain extension names
  the kernel schema version it targets; a domain wheel MAY require `devkit-adaptive`. The user chose the kernel with its extension model and the
  g-producer rebuild on it (`q1` (a)); reducing to the approach value alone and trimming only were declined.
  `/adaptive-dev` stays adaptive-dev-only (user, `q6` (a)): it serves no SDD `session`-depth work, so the approach
  check rules (**Approach inspection**, **Inactive entry**) are unchanged. The kernel commands stay
  approach-independent; SDD adoption of them is a separate later proposal when a need is observed.
- **D2 (Q7, single entry; user, `q2` (a))**: `/adaptive-dev` is the only orchestration entry; a domain bundle ships no
  entry skill for ordinary work. It resolves the extensions at
  start, reads each `entry.read` document and follows an `entry.routes` entry when the work meets its condition.
  Domain text lives in the domain bundle's own documents, so the kernel skill keeps one budget and a domain bundle
  edits no kernel file. Evidence: g-producer's skill at its 12 KiB cap with domain and orchestration text in one file
  (open feedback `producer-skill-budget-exhausted`, 16 commits).
- **D3 (Q7, extension form; settled by Planning)**: a domain bundle declares its extension in
  `adaptive/extension.toml`, an ordinary `document` asset; no new manifest asset kind. Deciding driver: the form must
  be checkable without a devkit-dist contract change, and a manifest asset kind stays an additive follow-up when a
  second kernel-like bundle needs build-time validation (no direction axis is at stake; challenger-01 finding 11).
  - Discovery reads each selected bundle's deployed extension through the installation receipt's asset paths, so a
    project override (`devkit override`) of the extension asset takes effect. The project adds entries, and a
    `disable = [<id>...]` list that removes domain entries by ID, under `[tool.devkit-adaptive]` in
    `.devkit/config.toml` (devkit-dist passes `[tool.*]` tables through unread).
  - Every path inside an extension (overlay role files, `entry.read` and route documents, check scripts) is relative
    to the bundle source root; the resolver maps it through the receipt's deployed asset paths, or through the source
    directory under `--bundle`, and prints project-relative paths.
  - Merge order: bundles by name, entries in file order, then project config. Two sources defining the same role ID,
    check ID or route condition is `ADAPTIVE_EXTENSION_CONFLICT`, never a silent override.
  - Schema 1 extension points, each used by the g-producer rebuild:
    - `roles`: either a domain role on the bundle's own subagent asset (play-critic, build-critic), or an overlay
      extending a kernel role (`extends` = `planner`, `implementer`, `reviewer`, `documenter` or `clarifier`). An
      extension overlay is a bundle role file (`roles/<id>.md`, `CAP-DIST-agent-projections` rule 5) that may only
      narrow authority. Adding a domain subagent means shipping it as an ordinary `subagent` asset plus one `roles`
      entry; the user enables it by selecting the bundle and syncing and disables it with `disable`
      (`ADR-adaptive-extension-points` section 4 gives the worked example).
    - `checks.task` and `checks.batch`: `{id, argv, paths, timeout}`; `paths` are literal whole-segment prefixes
      selecting when a check applies; task-tier entries are commands only. `plan --task <id>` (base from the boundary
      record) or `plan --base <rev>` writes the changed-path list under the common Git directory
      (`devkit-adaptive/plan/<task or batch key>.changed`) and prints each check's environment:
      `DEVKIT_ADAPTIVE_BASE` (the base commit) and `DEVKIT_ADAPTIVE_CHANGED` (that file, one path per line), so a check
      limits itself to touched files and added lines; `--paths` mode sets no base.
    - `gates.<name>`: on-demand checks and review roles (a playtest checkpoint, a milestone gate), run when a route or
      the Host calls them, never per task.
    - `boundary.hub_only`: paths only the Host edits; an audit reports a task change to one. Evidence:
      `FB-leaf-uv-run-relocks-reserved-lockfile`.
    - `docs.ignore`: prefixes the document step never reports as uncovered (generated files, art assets).
    - `entry.read` and `entry.routes` (`{when, read}` or `{when, skill}`).
    - `current_context.headings`: headings appended to the kernel's current-context headings.
  - Not in schema 1 (no consumer, challenger-01 findings 6-8): `docs.path_owners` (a second owner of the
    path-to-document fact; frontmatter `entrypoints` stay the only owner), `evidence` tools (domain overlays name their
    own tools), batch-tier review-role entries and added roles on a docs-bundle base.
- **D4 (Q2, lift)**: from g-producer the kernel lifts, in these forms:
  - `wave_boundary.py` and the assignment ledger's services become `devkit adaptive boundary`, built by trimming the
    `assignment` feature (its literal-scope, overlap, dirty-at-assign and changed-path services and tests) rather than
    rewriting them. `snapshot --task <id> --scope <prefix>... [--commit] [--worktree <path>]` records the task worktree, HEAD, scope,
    commit authority and dirty-at-assignment digests once under the common Git directory (`git rev-parse
    --git-common-dir`), written atomically (replace on write), so every worktree sees it; a corrupt record is reported
    as `ADAPTIVE_BOUNDARY_RECORD_INVALID`; `check` reports overlapping recorded scopes; `audit --task <id>` reads the record and reports
    changed paths outside the scope, changed `hub_only` paths, commits without authority and changed dirty-at-assign
    files; `list` prints recorded tasks with their worktree, HEAD and dirty state as the resume source;
    `clear --task <id>` removes one record, which the Host runs when the task joins the batch or is dropped. No event
    log, lock-held history or close state is kept. Before a Host-instructed base merge into a task, the Host runs
    `audit`; it merges only when the audit passes, then runs `snapshot --replace` at the merged HEAD, so a violation
    committed before the merge cannot drop out.
  - `check_handoff_links.py` becomes `devkit adaptive context check` (headings and staleness, D7); relative links in
    the record are checked by `RULE-markdown-link` (`devkit rules check .devkit/adaptive-dev.md`; explicit targets under
    `.devkit/` are walked except `managed/` and `overrides/`).
  - The planner, implementation-worker, implementation-reviewer, production-documenter and production-interviewer
    contracts become kernel role overlays `planner`, `implementer`, `reviewer`, `documenter` and `clarifier`. The
    Host names the kernel overlay as the role file of a docs-bundle generic subagent
    (`ADR-generic-subagents-in-docs-bundle`), and the kernel overlay instructs the child to read, in order, the
    extension overlays the brief lists; Godot items become g-producer overlays.
  - The slice, wave and checkpoint discipline of `references/development.md` becomes the tier contract (D6) and the
    kernel's delegation reference; the six-section resume record becomes the current context (D7).
  - Game-specific critics, play evidence, phase table, reframe and backlog hygiene stay in g-foundation.
- **D5 (Q3, remove)**: removed are the `devkit adaptive assignment` group (its event ledger, lock, `new`, `verify`,
  `close`, `list` and governing-ID validation), `CAP-DLV-adaptive-assignments`, `OPS-assignment-attention-routing`,
  the six subagents (swarm-planner, swarm-worker, swarm-verifier, product-clarifier, product-researcher,
  usage-reviewer), the skill-local architect, builder and qa-tester overlays (reviewer and documenter are rewritten as
  kernel overlays) and the `agents` preset; the current-context template is rewritten to the D7 headings. Governing
  documents stay named in each brief (`CAP-DLV-adaptive-development#governing-documents`, edited in place to drop its
  recording sentence) without command validation:
  the reviewer and Host check them, as before when recording failed. `adaptive-import` and `agent-asset-conversion`
  are deleted with their capability rules, the `import` preset and `UC-import-third-party-agent-assets` (user,
  `q3` (a)); git history keeps them.
- **D6 (Q4, tiers; user, `q5` (a))**: the verification contract has four tiers.
  - Task tier, on each returned task before it joins the batch: `boundary audit`, every task-tier check whose `paths`
    match a changed path, and `devkit rules check` on changed documents. A failure returns the task for bounded repair;
    an unrepaired task never joins the batch.
  - Batch tier, once per batch on the combined tree before landing, in this order: the project's complete
    verification (the Host's obligation; a `[tool.devkit-adaptive]` batch check names it, and `plan --tier batch` warns
    `ADAPTIVE_PROJECT_CHECK_MISSING` when none is configured), every batch-tier check of the extensions and one
    independent `reviewer` pass over the combined diff; then the document step (D8) as a `documenter` task under its own
    boundary snapshot; then the current-context update (D7); then `devkit rules check` on changed documents, any
    project document checks and `context check`; then landing. A failure becomes a bounded repair task scoped to the
    failure (the causing task's paths, or any path the repair needs, under a new snapshot); a repair that changes
    non-document paths reruns the batch tier from its first step, and one confined to documents or the record reruns
    the document checks and `context check`.
    A batch lands only green, except that a failure which also reproduces on the batch base goes to the user, who either
    authorizes landing with the failure recorded under "Open questions and limitations" or orders a base-repair task
    first.
  - Gate tier: named gates on demand (D3).
  - Landing tier: the existing post-landing verification (`ADR-post-merge-verification`).
  A batch is the set of tasks that land together; its size is the Host's judgment (one batch per session is valid).
  No pre-declared red handoff exists as in `ADR-wave-check-tiers`: without `tasks.md` there is no place to declare
  one; the only red landing is the user-authorized base-reproducing failure above, recorded in current context. `CAP-DLV-adaptive-development#truthful-verification`
  stays and applies to every tier. This mirrors `ADR-wave-check-tiers` without its declared-red ledger.
- **D7 (Q5, current context; user, `q4` (a))**: `.devkit/adaptive-dev.md` stays the project-owned current context, written only
  by the Host when a batch is complete (before it lands), on pause and at a failure checkpoint. Kernel headings (generic form of g-producer's six
  plus one): Goal and intended usage; Retained decisions and current choices; Documents; Run and verify; In flight;
  Open questions and limitations; Next useful action; plus extension headings. `In flight` keeps the failure-checkpoint
  facts of today's rule (source identity, dirty or unmerged results, active ownership, next recovery action); `boundary
  list` is its mechanical cross-check. The line after the title is `Source: <commit>`, the last work commit the record
  describes; the Host commits the record after that commit. `devkit adaptive context check` fails with
  `ADAPTIVE_CONTEXT_INVALID` on a missing kernel or extension heading or a missing `Source:` line (its fix names the
  template headings), and warns `ADAPTIVE_CONTEXT_STALE` when a commit in `Source..HEAD` changes a path other than the
  record or when `Source` is unresolvable or not an ancestor of HEAD (squash landing, deleted branch), with a fix
  naming the landed commit to record. Resume reruns it and
  treats a stale record as a hint, never as current state.
- **D8 (Q5, document step)**: `devkit adaptive plan --tier batch --base <batch base>` lists, beside the batch checks,
  the document targets: for each changed path, the current documents of the selected namespace whose `entrypoints`
  cover it, and every changed path no document covers and no `docs.ignore` prefix covers. The owner lookup stays in
  devkit-docs: Development exposes the existing `devkit docs list --file` filter as a narrow public read use case of
  `devkit_docs.features.documents` (one `public_modules` entry), so `docs list --file` and the kernel share one
  statement of the lookup; `CAP-DOCS-document-lookup` gains the rule stating it (current, non-historical documents of
  the selected namespace, as `list --file` selects them). The Host dispatches the `documenter` with the targets; it updates the warranted
  current-state documents or returns `undocumented` per path, and the Host records those in current context.
- **D9 (from `moonshot`, consumer fixture)**: devkit tests the kernel with a fixture domain bundle under
  `packages/devkit-adaptive/tests/` built from the g-producer target extension (Godot commands stubbed), so fixture
  coverage means consumer use. The installed-consumer e2e test runs every command group against it, and a test derives
  the schema fields and command registry and fails when one is not exercised.
- **D10 (testability)**: `devkit adaptive extensions check` validates schema version, unique IDs, overlay, `entry.read`
  and route documents present, role bases and `extends` targets, command-only task checks and `disable` IDs that name
  an entry; `--resolve-commands` additionally checks each `argv[0]` on the running machine. `extensions check|show`
  and `plan --tier task|batch|gate:<name> (--paths P... | --base REV) --format json` accept `--bundle <source dir>` to
  read an unsynced bundle source, so a domain bundle pins its extension by snapshot tests in its own repository
  without a synced project. A kernel-asset test asserts kernel assets name no domain bundle.
- **D11 (hub-only collaboration)**: roles never delegate, never address each other and return only to the Host; a role
  that needs another task's output returns `needs_input` and the Host re-dispatches. This supersedes the role-lead and
  deeper-chain clauses of `ADR-skill-local-swarm-roles` and `ADR-coordinator-led-adaptive-delegation`; the Host still
  chooses what to delegate without a fixed team (the coordinator-led clause stays). Concurrent writers keep separate
  worktrees (`ADR-worktree-isolated-parallel-workers`).
- **D12 (rule names)**: changed rules with a changed intent land under their new bold names (new rule IDs) and
  Development repairs every citation of a replaced rule ID in the same change (challenger-01 finding 20); a rule that
  only loses a sentence (**Governing documents**) is edited in place and keeps its ID.

#### Change

- `packages/devkit-adaptive`: bundle rewritten (entry skill, references, five overlays, current-context template,
  pointer); feature `assignment` trimmed into `boundary`; features `extensions`, `plan`, `context` added; estimated net
  source change about +300 to +600 LOC (removal of the ledger, events, lock and close state offsets most of the new
  code) plus the fixture bundle; `.devkit/architecture.toml` features, edges and public modules.
- `packages/devkit-docs`: one public read use case for the entrypoint-owner filter that `devkit docs list --file`
  already uses, and its `public_modules` entry; no command change.
- Living Spec: `CAP-DLV-adaptive-development` rewritten in place, `CAP-DLV-adaptive-assignments` and
  `OPS-assignment-attention-routing` retired, a new capability CAP-DLV-adaptive-kernel, a new use case
  UC-extend-adaptive-development, a new design datasheet DESIGN-adaptive-extension-schema, ARCH, glossary and reference
  updates (`target-docs.md`).
- Decisions: PADRs `ADR-adaptive-kernel-recast`, `ADR-adaptive-extension-points` and `ADR-adaptive-check-tiers`.
- Repository wiring: `tests/e2e/smoke.sh`, `scripts/_lib.sh`, `scripts/affected_tests.py`, release manifests,
  `pyproject.toml`, `uv.lock`, `tools/devkit-dev/tests/integration/test_bundle_citations.py`, guides and READMEs.
- Out of scope: the SDD spec path, devkit-docs commands, g-foundation and consumer sources (follow-up in g-foundation,
  `docs/materials/2026-12/20261210-adaptive-orchestration-kernel/20261210-adaptive-orchestration-kernel-g-producer-rebuild.md`).

#### Alternatives compared

| Question | Option | Immediate cost | Later cost | Verdict |
| --- | --- | --- | --- | --- |
| Q1 | (a) Approach plus kernel with extension points | L | Low: one owner of orchestration; domain bundles carry data and domain text only | Chosen (user, `q1`) |
| Q1 | (b) Approach value only; bundle and CLI deleted | S | Each domain bundle re-implements boundary, tiers and records (g-producer already did once) | Declined (user, `q1`) |
| Q1 | (c) Keep today's bundle, trim unused assets | S-M | Unused contracts linger; no extension model; g-producer keeps forking | Declined (user, `q1`) |
| Q1 | (d) Kernel also serves SDD `session` orchestration | +S on (a) | A second entry condition in the approach check | Declined (user, `q6`); later proposal if needed |
| Q7 | (a) Extension file as a document asset plus resolver CLI | M | Schema 1 is a published contract, versioned | Planning decision D3 |
| Q7 | (b) New manifest asset kind | M+ (devkit-dist) | Build-time validation | Additive follow-up |
| Q7 | (c) Python entry-point plugins | M | Domain bundles need code; unreadable for agents | Rejected |
| Q7 | (d) Prose convention only (today) | S | Untestable; budget pressure; forks | Rejected |

#### Size

`L`: removal across ~30 Living Spec and wiring surfaces, the ledger trimmed into `boundary`, three new small command
groups with a fixture bundle, one devkit-docs public use case, a rewritten bundle and capability, and three ADRs; two
or three dependent waves (contracts and commands, then bundle text, then documents). `dev_effort` is `high` for the
breadth of the published extension contract. The ledger removal can land first if the Host wants a smaller first
step.

#### Risks

- Schema 1 is a published contract for domain bundles; `extensions check` refuses an unknown version.
- One reference consumer may overfit the schema; D9's fixture and the g-producer rebuild test both sides.
- Removing the import skill (user, `q3` (a)) loses a user-invoked tool nobody has installed; git history keeps it.
- Hosts that read only one role file per child: the kernel overlay carries the instruction to read the extension
  overlays, so a host that ignores it loses domain narrowing; the reviewer pass checks returns against them.

### 4. Lifecycle & Retirement Criteria

<!--
- Preliminary decisions: devkit spec proposal padr adaptive-orchestration-kernel "<title>" --summary "<Y-statement: For <context>, we <decision>, to <quality>, accepting <downside>.>" records a PADR in decisions/.
- Research: collect benchmarks and references in materials/ (created with its first file).
- On acceptance (plan-accept): devkit spec proposal accept-plan adaptive-orchestration-kernel --by user --mode accept_only, run from the base
  checkout, records gate:plan-accept and status: accepted and merges the Planning branch; an eligible draft may
  instead be accepted with devkit spec proposal accept adaptive-orchestration-kernel --by user --direct --note on the base, without Planning.
  Development starts with devkit spec proposal handoff adaptive-orchestration-kernel.
- On rejection: no worker runs and status: rejected is never written on the base. One base commit deletes this
  proposal and keeps what is still useful (the rejection ADR when the rejection is lasting, research, open feedback,
  the prerequisite disposition), with the user's decision and reason as a decision sentence in its message (no quote);
  then devkit worktree finish plan-adaptive-orchestration-kernel --discard deletes the Planning branch unmerged.
-->

