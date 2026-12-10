---
id: PROP-adaptive-orchestration-kernel
title: Recast adaptive-dev as a thin orchestration kernel
summary: 'Recast adaptive-dev as a thin orchestration kernel that domain bundles build on: lift the generic parts g-producer proved, remove the unused ledger, roles and templates, and tier verification and document sync.'
status: reviewing                     # draft | reviewing | accepted
created_at: 2026-12-10
target_area: delivery/
priority: high                        # critical | high | medium | low
size: L                               # advisory estimate, gates nothing: S | M | L | XL (dependent waves)
planning_effort: high                 # low | medium | high (hint for Planning)
dev_effort: high                      # low | medium | high (hint for Development)
boundaries:
  owns:
    - delivery/
    - packages/devkit-adaptive/
    - docs/usecases/delivery/
    - docs/architecture/
    - docs/operations/
    - docs/designs/delivery/
    - docs/decisions/
    - docs/development/reference/adaptive.md
    - docs/steering/glossary.md
  excludes:
    - packages/devkit-spec/
    - packages/devkit-docs/
task_kind: feature                    # feature | bugfix: the spec follows sdd-spec-<task_kind>
workflow: sdd-proposal
---

# [PROP-adaptive-orchestration-kernel] Recast adaptive-dev as a thin orchestration kernel

## 1. Background & Hypothesis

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

## 2. Technical Spike Questions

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

## 3. Proposed Design & Impact

Evidence: `materials/20261210-adaptive-orchestration-kernel-evidence.md` (scouts `envelopes/scout-01.yaml` to
`scout-03.yaml`), `materials/20261210-adaptive-orchestration-kernel-moonshot.md`, and the reference consumer in
`materials/20261210-adaptive-orchestration-kernel-g-producer-rebuild.md`. Open questions `q1` to `q6` (one round)
decide the marked choices; the design below shows each recommended option.

### Recommended design

`adaptive-dev` stays a repository-level approach value. The `adaptive-dev` bundle becomes an orchestration kernel:
one entry skill, kernel references, kernel role overlays, a current-context template and four small deterministic
command groups. A domain bundle selected beside it extends the kernel through one declared extension file and its own
assets, never by editing or overriding kernel text. Everything else the bundle and CLI ship today is removed.

```text
project selects: adaptive-dev (kernel) + <domain bundle>(s)
  domain bundle ships: adaptive/extension.toml (document asset) + its overlays, roles, references, check scripts
  kernel resolves:     devkit adaptive extensions show|check  -> merged roles, checks, evidence, docs inputs, routes
  per task:            boundary snapshot -> dispatch -> boundary audit + plan --tier task checks   (task tier)
  per batch:           plan --tier batch checks + combined review + document step + context check  (batch tier)
  on demand:           named gates from extensions (e.g. playtest)                                  (gate tier)
  after landing:       existing post-merge verification                                             (landing)
```

### Planning decisions

- **D1 (Q1, identity; `q1`)**: the approach value stays (`configuration.development.approach = "adaptive-dev"`), and
  the bundle becomes the kernel domain bundles build on. A bundle-level `requires` does not exist
  (`CAP-DIST-manifest-spec`), so "building on" means the project selects both bundles and the domain bundle's
  extension names the kernel schema version it targets; a domain wheel MAY require `devkit-adaptive`. Per-task
  record-free batches inside an SDD repository stay out of scope: SDD orchestrated mode already runs waves, and a
  record-free task there would bypass SDD gates the approach exists to separate. Reducing to the approach value alone
  is `q1` option (b).
- **D2 (Q7, single entry; `q3`)**: `/adaptive-dev` is the only orchestration entry. It reads the resolved extensions
  at start, loads each extension's `entry.read` documents, and follows an `entry.routes` entry when the work matches it. Domain
  text lives in the domain bundle's own documents, so the kernel skill keeps one budget and a domain bundle edits no
  kernel file. Evidence for one entry: g-producer's skill at its 12 KiB cap with domain and orchestration text in one
  file (open feedback `producer-skill-budget-exhausted`, 16 commits).
- **D3 (Q7, extension form; `q2`)**: a domain bundle declares its extension in `adaptive/extension.toml`, shipped as
  an ordinary `document` asset (deployed to `.devkit/managed/<bundle>/adaptive/extension.toml`); no new manifest asset
  kind. The project adds its own entries under `[adaptive]` in `.devkit/config.toml` (for example its complete
  check command). Schema 1 extension points:
  - `roles`: add a role (`base` = a docs-bundle subagent `implementer`, `reviewer`, `scout` or `role-worker`, or the
    bundle's own subagent asset; `overlay` = a document asset path) or extend a kernel role (`extends` = `planner`,
    `implementer`, `reviewer`, `documenter` or `clarifier`; the overlay is appended after the kernel overlay and may
    only narrow authority).
  - `checks.task` and `checks.batch`: `{id, argv, paths, timeout}`; `paths` are literal prefixes selecting when a
    check applies. Task-tier checks are deterministic commands only; batch-tier entries may also name a review role.
  - `gates.<name>`: named on-demand checks and review roles (a playtest checkpoint, a release gate), run when a
    route or the Host calls them, never per task.
  - `evidence`: named tools `{id, argv, output}` a brief may grant a role; outputs go under the project's evidence
    root, outside any task worktree.
  - `boundary.hub_only`: paths only the Host edits (lockfiles, registries, engine project files); an audit flags a
    task change to one. Evidence: `FB-leaf-uv-run-relocks-reserved-lockfile`.
  - `docs.path_owners` and `docs.ignore`: extra path-prefix to document-ID mappings beside frontmatter
    `entrypoints`, and prefixes the document step never reports as uncovered.
  - `entry.read` and `entry.routes`: documents the entry reads at start (`entry.read`) or when the work matches a
    stated condition (`entry.routes`, each `{when, read}` or `{when, skill}`).
  - `current_context.headings`: headings appended to the kernel's current-context headings.
  Merge order is bundle selection order, then project config; two bundles defining the same role ID, check ID or
  route condition is an error reported by `extensions check`, never a silent override.
- **D4 (Q2, lift)**: from g-producer the kernel lifts, in these forms:
  - `wave_boundary.py` becomes `devkit adaptive boundary snapshot|check|audit`: `snapshot --task <id>` records HEAD
    and dirty-at-assign digests under `git rev-parse --git-path devkit-adaptive/<id>.json` (untracked, no ledger);
    `check` reports overlapping task scopes before dispatch; `audit --task <id> --scope <prefix>...` reports changed
    paths outside the scope, changed `hub_only` paths, commits when not granted, and changed dirty-at-assign files.
    Scopes are literal path prefixes (the `fnmatch` widening is not lifted). After a Host-instructed base merge into
    a task, the Host re-snapshots before the next audit.
  - `check_handoff_links.py` becomes `devkit adaptive context check` (headings and staleness, `q5`); relative links in
    the record are checked by `RULE-markdown-link` through `devkit rules check <record>`.
  - The planner, implementation-worker, implementation-reviewer, production-documenter and production-interviewer
    contracts become kernel role overlays `planner`, `implementer`, `reviewer`, `documenter` and `clarifier`, run on the
    docs-bundle subagents (`ADR-generic-subagents-in-docs-bundle`); their Godot items become g-producer overlays.
  - The slice, wave and checkpoint discipline of `references/development.md` becomes the tier contract (D6) and the
    kernel's delegation reference; the six-section resume record becomes the current context (D7).
  - Game-specific critics, play evidence, phase table, reframe and backlog hygiene stay in g-foundation.
- **D5 (Q3, remove)**: removed are the `devkit adaptive assignment` group and feature (937 source LOC, ~690 test
  LOC), `CAP-DLV-adaptive-assignments`, `OPS-assignment-attention-routing`, the six subagents (swarm-planner,
  swarm-worker, swarm-verifier, product-clarifier, product-researcher, usage-reviewer), the skill-local architect,
  builder and qa-tester overlays (reviewer and documenter are rewritten as kernel overlays) and the `agents` preset;
  the current-context template is rewritten to the D7 headings. `adaptive-import` and
  `agent-asset-conversion` follow `q4` (recommended: delete with the `import` preset and
  `UC-import-third-party-agent-assets`).
- **D6 (Q4, tiers; `q6`)**: the verification contract has four tiers.
  - Task tier, on each returned task before it joins the batch: boundary audit, every task-tier check whose `paths`
    match a changed path, and `devkit rules check` on changed documents. A failure returns the task for bounded repair;
    an unrepaired task never joins the batch.
  - Batch tier, once per batch on the combined tree before landing: the project's complete verification, every
    batch-tier check of the extensions, one independent review of the combined diff (plus any batch review roles),
    the document step (D8) and `context check`. A failure becomes a bounded repair on the causing task's paths, then
    the batch tier runs again; a batch lands only green.
  - Gate tier: named gates on demand (D3).
  - Landing tier: the existing post-landing verification (`ADR-post-merge-verification`).
  A batch is the set of tasks that land together; its size is the Host's judgment (one batch per session is valid).
  No red handoff exists: without `tasks.md` there is no place to declare one, and every batch lands green.
  `CAP-DLV-adaptive-development#truthful-verification` stays and applies to every tier. This mirrors
  `ADR-wave-check-tiers` without its declared-red ledger.
- **D7 (Q5, current context; `q5`)**: `.devkit/adaptive-dev.md` stays the project-owned current context, written only by
  the Host at batch end and on pause. Kernel headings (generic form of g-producer's six): Goal and intended usage;
  Retained decisions and current choices; Documents; Run and verify; Open questions and limitations; Next useful
  action; plus extension headings. Its first line after the title is `Source: <commit>`, the last work commit it
  describes. `devkit adaptive context check` fails on a missing heading or a missing or unresolvable source, and reports
  the record stale when a commit after the source changes any path other than the record. Resume reruns
  `context check` and treats a stale record as a hint, never as current state.
- **D8 (Q5, document step)**: at batch end the Host runs `devkit adaptive plan --tier batch --base <batch base>`,
  which lists the checks to run and the document targets: for each changed path, the documents whose `entrypoints`
  cover it (the `devkit_docs.features.documents` lookup behind `devkit docs list --file`) plus extension
  `docs.path_owners`, and every changed path with no owner that no `docs.ignore` prefix covers. The Host dispatches the
  `documenter` with that list; it updates the warranted current-state documents or returns `undocumented` per path.
  The deterministic part is the target list and the checks; the judgment stays with the documenter and Host. The
  command lives in devkit-adaptive over the existing `devkit_docs.features.documents` edge, so no devkit-docs
  command changes.
- **D9 (from `moonshot`, consumer fixture)**: devkit tests the kernel with a fixture domain bundle under
  `packages/devkit-adaptive/tests/` that uses every extension point; its installed-consumer e2e test runs each
  command group against it. A kernel surface no fixture exercises fails that test's coverage list, so "nothing ships
  unused" stays checked.
- **D10 (testability)**: `devkit adaptive extensions check` validates schema version, unique IDs, that every overlay,
  context and route document exists in the managed tree, that role bases exist, that task-tier entries are commands,
  and that each `argv[0]` resolves; `devkit adaptive plan --tier task|batch|gate:<name> (--paths P... | --base REV)
  --format json` prints the resolved checks, roles and document targets deterministically, so a domain bundle pins its
  extension with snapshot tests in its own repository.
- **D11 (hub-only collaboration)**: roles never delegate, never address each other and return only to the Host; a
  role that needs another task's output returns `needs_input` and the Host re-dispatches. This drops the role leads
  and session-wide child budget of `ADR-skill-local-swarm-roles` (no consumer used them) and keeps
  `ADR-coordinator-led-adaptive-delegation` (the Host chooses what to delegate). Concurrent writers keep separate
  worktrees (`ADR-worktree-isolated-parallel-workers`).

### Change

- `packages/devkit-adaptive`: bundle rewritten (entry skill, references, five overlays, current-context template, pointer);
  feature `assignment` removed; features `extensions`, `plan`, `boundary`, `context` added (estimated 900-1,200 source
  LOC plus tests and the fixture bundle); `.devkit/architecture.toml` feature list, edges and public modules.
- Living Spec: `CAP-DLV-adaptive-development` rewritten in place, `CAP-DLV-adaptive-assignments` and
  `OPS-assignment-attention-routing` retired, a new capability CAP-DLV-adaptive-kernel and a new use case
  UC-extend-adaptive-development, a new design datasheet for the extension schema, ARCH and reference updates
  (`target-docs.md`).
- Decisions: PADRs `PADR-adaptive-kernel-recast`, `PADR-adaptive-extension-points`
  and `PADR-adaptive-check-tiers`.
- Repository wiring: `tests/e2e/smoke.sh`, `scripts/_lib.sh`, `scripts/affected_tests.py`, release manifests,
  guides and READMEs.
- Out of scope: the SDD spec path, devkit-docs commands, g-foundation and consumer sources (follow-up in g-foundation,
  `materials/20261210-adaptive-orchestration-kernel-g-producer-rebuild.md`).

### Alternatives compared

| Question | Option | Immediate cost | Later cost | Verdict |
| --- | --- | --- | --- | --- |
| Q1 | (a) Approach plus kernel with extension points | L | Low: one owner of orchestration; domain bundles carry data and domain text only | Recommended |
| Q1 | (b) Approach value only; bundle and CLI deleted | S | Each domain bundle re-implements boundary, tiers and records (g-producer already did once) | Option, user choice |
| Q1 | (c) Keep today's bundle, trim unused assets | S-M | Unused contracts linger; no extension model; g-producer keeps forking | Not recommended |
| Q1 | (d) Record-free batches inside SDD | M | Second lifecycle in SDD repositories | Out of scope |
| Q7 | (a) Extension file as a document asset plus resolver CLI | M | Schema is a published contract for domain bundles; versioned | Recommended |
| Q7 | (b) New manifest asset kind validated by `devkit bundle validate` | M+ (devkit-dist) | Validation at bundle build time | Later option if a second kernel-like consumer appears |
| Q7 | (c) Python entry-point plugins | M | Domain bundles need Python code; harder to read for agents | Not recommended |
| Q7 | (d) Prose convention only (today) | S | Untestable; budget pressure; forks | Not recommended |

### Size

`L`: removal across ~30 Living Spec and wiring surfaces, four new small command groups with a fixture bundle, a
rewritten bundle and capability, and three ADRs; two dependent waves (contracts and kernel CLI first, then bundle text
and documents). `dev_effort` is `high` for the breadth of the published extension contract.

### Risks

- The extension schema becomes a published contract for domain bundles; schema 1 is versioned and
  `extensions check` refuses an unknown version.
- One reference consumer may overfit the schema; D9's fixture and the g-producer rebuild test both sides.
- Removing the import skill (`q4` (a)) loses a user-invoked tool nobody has installed; git history keeps it.

## 4. Lifecycle & Retirement Criteria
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
