---
id: PLAN-adaptive-orchestration-kernel
spec: SPEC-adaptive-orchestration-kernel
---

# Technical Plan: `SPEC-adaptive-orchestration-kernel` Recast adaptive-dev as a thin orchestration kernel

## 1. Constitution & Invariant Review

- The accepted decisions `ADR-adaptive-kernel-recast`, `ADR-adaptive-extension-points` and `ADR-adaptive-check-tiers`
  carry every invariant this change alters; their partial supersessions of eight earlier ADRs are already recorded
  on both sides. `ADR-adaptive-assignment-commands`, `ADR-adaptive-assignment-ledger-storage` and
  `ADR-skill-local-swarm-roles` lose every decision clause and become `superseded` with `superseded_by:
  ADR-adaptive-kernel-recast`; the other five keep their partial pointers.
- `ADR-reject-adaptive-lifecycle-hooks` stays accepted (no hook gate is added); its citations of the assignment
  commands are repaired as reference repairs only.
- `ARCH-05-2-components`: the new features follow the feature layout; the edges `plan` → `extensions`, `plan` →
  `boundary`, `boundary` → `extensions`, `context` → `extensions`, `extensions` → `devkit_dist.features.project` and
  `plan` → `devkit_docs.features.documents` are declared in `.devkit/architecture.toml`. No `devkit_spec` import
  (`devkit-adaptive` must install without it, `CAP-DLV-adaptive-development#independent-installation`).
- `ARCH-04-2-delivery-policy` writer isolation is unchanged. `CAP-DIST-manifest-spec` is unchanged: the extension is
  an ordinary `document` asset.
- Rule renames follow `capability-writing`: changed rules land under their new bold names (new IDs) and every
  citation of a replaced ID is repaired in the same change; **Governing documents** keeps its ID.

## 2. Architecture Overview & Impact

| Area | Change |
| --- | --- |
| `packages/devkit-adaptive/src/devkit_adaptive/features/` | `assignment` trimmed into `boundary` (git move, then ledger, events, lock, close state, governing and parent logic removed); new `extensions`, `plan`, `context` |
| `packages/devkit-adaptive/src/devkit_adaptive/base/errors.py` | Ledger and assignment codes removed; kernel codes added (section 5) |
| `packages/devkit-adaptive/src/devkit_adaptive/cli.py` | Mounts `boundary`, `context`, `extensions`, `plan` |
| `packages/devkit-adaptive/src/devkit_adaptive/bundles/adaptive_dev/bundle/` | Rewritten: entry skill and references, `roles/` (five kernel role files), template, pointer, manifest with only `core` |
| `packages/devkit-adaptive/tests/` | Fixture domain bundle `tests/support/fixture_domain/`; feature tests; bundle guidance tests; installed-consumer e2e |
| `packages/devkit-docs/src/devkit_docs/features/documents/usecases/owners.py` | New public read use case for entrypoint owners; `list --file` calls it |
| `.devkit/architecture.toml` | `devkit_adaptive` features, edges, public module (extensions resolver); `devkit_docs` public module `owners` |
| Living Spec | `target-docs.md` sections 1-6 |
| Wiring | `tests/e2e/smoke.sh` (assignment call), guides and READMEs |

Planned boundaries resolved from the handoff (`unresolved=2`):

- `delivery/` is the Target Area, not a path: it resolves to `docs/capabilities/delivery/CAP-DLV-adaptive-development.md`,
  the new `docs/capabilities/delivery/CAP-DLV-adaptive-kernel.md`, and the retirement move of
  `docs/capabilities/delivery/CAP-DLV-adaptive-assignments.md` to `docs/_archive/capabilities/delivery/` (likewise
  `docs/_archive/operations/` and `docs/_archive/usecases/delivery/` for the other two retirements).
- "Release manifests" resolve to no file: `scripts/releases/pending.json` is the completed release baseline the
  release procedure writes (spec Non-Goals). `pyproject.toml`, `uv.lock` and `scripts/` need no change: no dependency
  is added (`devkit-adaptive` already requires devkit-docs and devkit-dist) and `scripts/_lib.sh` and
  `scripts/affected_tests.py` map the package, not its features. They stay in the planned boundary only if a check
  shows otherwise.
- The derived references `docs/development/reference/README.md` (its adaptive line) and
  `guides/install/new-repository.md`/`existing-repository.md` (unchanged links) are reviewed; only passages restating
  a removed command change.

## 3. Component & Interface Design

```text
/adaptive-dev (entry skill) ──reads──> extensions show ──> roles, checks, gates, docs, routes, headings
Host per task:  boundary snapshot ─dispatch─> role (hub only) ─return─> boundary audit + plan --tier task checks
Host per batch: plan --tier batch (checks, reviewer, documenter, document targets) ─> context update ─> context check
                         │                         │
                 extensions resolver       devkit_docs owners use case
```

### Extension schema 1 (`adaptive/extension.toml`; datasheet DESIGN-adaptive-extension-schema)

```toml
schema = 1                                   # required; any other value is ADAPTIVE_EXTENSION_INVALID

[[roles]]                                    # domain role on the bundle's own subagent asset
id = "play-critic"                           # [a-z0-9][a-z0-9-]{0,39}, unique across sources
subagent = "play-critic"                     # a subagent asset ID the same bundle ships
description = "..."                          # optional
[[roles]]                                    # overlay of a kernel role
id = "engine-implementer"
extends = "implementer"                      # planner | implementer | reviewer | documenter | clarifier
file = "roles/engine-implementer.md"         # bundle-source-relative role file (narrows authority only)

[[checks.task]]                              # commands only; keys exactly id, argv, paths, timeout
id = "engine-lint"
argv = ["python3", "bundle:scripts/engine_lint.py"]  # "bundle:" maps a bundle-source-relative path
paths = ["src/", "scenes/"]                 # literal whole-segment prefixes; omitted = always applies
timeout = 120                                # seconds, optional, default 600
[[checks.batch]]
id = "headless-smoke"
argv = ["python3", "bundle:scripts/smoke.py"]

[gates.playtest]                             # on demand only
description = "..."                          # optional
roles = ["play-critic"]                      # role IDs from any source
[[gates.playtest.checks]]                    # same check entry shape
id = "probe"
argv = ["python3", "bundle:scripts/probe.py"]

[boundary]
hub_only = ["project.godot", "uv.lock"]      # literal prefixes only the Host edits
[docs]
ignore = ["assets/"]                         # never reported as uncovered
[entry]
read = ["references/phases.md"]              # bundle-source-relative documents read at start
[[entry.routes]]
when = "observation work"                    # unique across sources
read = "references/play-evidence.md"         # or: skill = "<skill name>"
[current_context]
headings = ["Play evidence index"]           # appended after the kernel headings
```

Project table `[tool.devkit-adaptive]` in `.devkit/config.toml` takes the same keys except `schema` and `roles` entries
with `subagent` (project roles must `extends` a kernel role with a project-relative `file`), plus
`disable = ["<role, check or gate ID>"]`. Project paths are project-relative; `bundle:` is invalid there.

Kernel roles (code constant, never in a file): `planner` (`role-worker`), `implementer` (`implementer`), `reviewer`
(`reviewer`), `documenter` (`implementer`), `clarifier` (`role-worker`), each with role file
`roles/<id>.md` of the `adaptive-dev` bundle.

### Feature `extensions`

- `models/schema.py`: frozen dataclasses `Role(id, source, subagent, extends, file, description)`,
  `Check(id, source, tier, argv, paths, timeout)`, `Gate(name, source, description, roles, checks)`,
  `Route(when, source, read, skill)`, `Extensions(roles, task_checks, batch_checks, gates, hub_only, docs_ignore,
  entry_read, routes, headings, sources)`; `parse(data, source) -> (partial, findings)`.
- `repositories/sources.py`: receipt mode reads `devkit_dist.features.project` `load_receipt` and the selected bundle
  names, finds each bundle's `document` asset whose deployed path ends with `/adaptive/extension.toml`, maps
  bundle-relative paths through that bundle's deployed asset paths (`.devkit/managed/<bundle>/<rel>` or the override
  path); reads `[tool.devkit-adaptive]` with `tomllib`. Bundle mode (`--bundle <dir>`) reads `<dir>/bundle.toml` and
  `<dir>/adaptive/extension.toml` only and prints paths as `<dir>/<rel>`.
- `services/merge.py`: merge by bundle name, file order, then project; conflicts collected as
  `ADAPTIVE_EXTENSION_CONFLICT` (both sources named); `disable` applied last.
- `services/validate.py`: every `ADAPTIVE_EXTENSION_INVALID` finding of AC-05 in one pass; `--resolve-commands`
  checks `argv[0]` with `shutil.which` (a `bundle:` path must exist) and reports `ADAPTIVE_COMMAND_UNRESOLVED`.
- `usecases/resolve.py` (public module, `ResolveExtensionsUseCase.execute(root, bundle=None) -> Extensions`) and
  `usecases/check.py`.
- `cli/commands.py`: group `extensions` with `show` and `check` (`--bundle`, `--resolve-commands` on check,
  `-w/--workspace`, `--format text|json`). Text lines: `[ROLE: <id> source=… base=… file=…]`,
  `[CHECK: <id> tier=… source=… paths=…]`, `[GATE: …]`, `[ROUTE: …]`, `[HEADING: …]`, `[HUB_ONLY: …]`,
  `[DOCS_IGNORE: …]`, `[ENTRY_READ: …]`.

### Feature `boundary` (trimmed from `assignment`)

- Record `<git-common-dir>/devkit-adaptive/boundary/<task>.json`, schema 1: `{schema, task, worktree, head, scope,
  commit, dirty_at_assign: {path: sha256 | null}, recorded_at}`; written to a temporary file then `os.replace`.
- `snapshot --task ID --scope P... [--commit] [--worktree PATH] [--replace]`, `check`, `audit --task ID`, `list`,
  `clear --task ID`. Task IDs match `[a-z0-9][a-z0-9-]{0,39}`; scope by the existing literal-prefix validation
  (`devkit_docs.utils.paths.covers`).
- Audit facts: committed `head..HEAD` paths plus uncommitted paths of the task worktree; findings with `kind`
  `outside-scope`, `hub-only`, `commit-not-granted`, `dirty-at-assign-changed` (digest differs), `head-not-descendant`;
  any finding exits `1` with `ADAPTIVE_BOUNDARY_VIOLATION`. `hub_only` comes from the extensions resolver.
- Removed: `ledger.py`, events and fold, `governing.py`, `close`, `verify`, parent chains, `depends_on`, observation
  attention codes.

### Feature `plan`

- `devkit adaptive plan --tier task|batch|gate:<name> (--paths P... | --base REV | --task ID) [--bundle DIR]
  [-w] [--format text|json]`. Exactly one input mode.
- `--task` reads the boundary record (base = recorded HEAD, changed = audit's changed paths); `--base` takes
  `REV..HEAD` plus uncommitted paths of the current worktree. Both write `<git-common-dir>/devkit-adaptive/plan/<key>.changed`
  (key = task ID or `batch-<base sha>`), one path per line, sorted.
- Output: checks in merge order whose `paths` cover a changed path (no `paths` = always), each with `argv` (mapped)
  and `env` (`DEVKIT_ADAPTIVE_BASE`, `DEVKIT_ADAPTIVE_CHANGED`; neither with `--paths`); roles (`task`: none;
  `batch`: `reviewer`, `documenter` and their overlays; `gate:<name>`: its roles); for `batch`, `documents`
  (`[{path, owners: [{id, path}]}]`) and `uncovered` (changed paths no owner and no `docs.ignore` prefix covers,
  excluding indexed documents and `.devkit/adaptive-dev.md`) through the devkit-docs owner use case; the warning
  `ADAPTIVE_PROJECT_CHECK_MISSING` when `batch` has no project-sourced check.
- Unknown gate: `ArgumentError` (exit 2).

### Feature `context`

- `devkit adaptive context check [--path .devkit/adaptive-dev.md] [-w] [--format]`. Kernel headings (H2, exact text):
  `Goal and intended usage`, `Retained decisions and current choices`, `Documents`, `Run and verify`, `In flight`,
  `Open questions and limitations`, `Next useful action`, then extension headings. The first non-blank line after
  the H1 title is `Source: <commit>`.
- Missing file, heading or `Source:` → `ADAPTIVE_CONTEXT_INVALID` (exit 1); stale → `ADAPTIVE_CONTEXT_STALE` warning
  naming `git rev-parse HEAD` (or the last commit touching anything but the record) as the commit to record.

### devkit-docs `owners` use case

`EntrypointOwnersUseCase().execute(root, paths, namespace=None, all_namespaces=False) -> OwnersResult(owners:
dict[str, list[Document]], uncovered: list[str])`: loads the index, selects current non-historical documents of the
selected namespaces with `NamespaceScope`, and applies the `entrypoints` overlap that `_overlaps` in `browse.py` uses
today; `ListDocumentsUseCase` `--file` calls the same predicate from this module.

### Kernel bundle

- `bundle.toml`: assets `adaptive-dev` (skill), `adaptive-dev-pointer` (guidance), `current-context-template`
  (document), `roles` (document, source `roles`); only `[presets.core]` with all four.
- `skills/adaptive-dev/SKILL.md` and `references/`: `extensions.md` (resolution, routes, gates), `delegation.md`
  (brief, boundary snapshot/clear, hub-only, kernel roles and overlays), `tiers.md` (task, batch, gate, landing,
  green landing, repair), `documents.md` (batch document step), `current-context.md` (headings, `Source:`, resume
  with `context check` and `boundary list`), keeping the evidence, discovery and SDD-adoption guidance that stays
  current.
- `roles/{planner,implementer,reviewer,documenter,clarifier}.md`: frontmatter `role`, `subagent`, `skill:
  adaptive-dev`; each tells the child to read, after itself, the extension overlays the brief lists, narrows
  authority, returns only to the Host and returns `needs_input` for another task's output.
- `templates/current-context.md`: title, `Source:` line, the seven kernel headings.

## 4. Storage & State Management

All kernel state is untracked under `git rev-parse --git-common-dir`: `devkit-adaptive/boundary/<task>.json` and
`devkit-adaptive/plan/<key>.changed`. Records are replaced atomically; no lock, event log or history. A corrupt record
is reported and skipped. Owners: the record format belongs to DESIGN-adaptive-extension-schema; behavior to
CAP-DLV-adaptive-kernel. The old ledger at `devkit/adaptive/ledger.jsonl` is left unread (no migration: no consumer
has records).

## 5. Error Handling & Edge Cases

| Code | Level / exit | When |
| --- | --- | --- |
| `ADAPTIVE_REPOSITORY_UNSUPPORTED` | error, 2 | workspace root is not a Git worktree (kept) |
| `ADAPTIVE_WORKTREE_UNAVAILABLE` | error, 2 | `--worktree` or a recorded worktree is missing (kept) |
| `ADAPTIVE_REVISION_UNRESOLVED` | error, 2 | `--base` does not resolve (kept) |
| `ADAPTIVE_SCOPE_OVERLAP` | finding, 1 | `boundary check` (kept code, now a finding) |
| `ADAPTIVE_EXTENSION_INVALID` | finding, 1 | `extensions check` items; `show`/`plan` refuse an invalid extension |
| `ADAPTIVE_EXTENSION_CONFLICT` | finding, 1 | duplicate role ID, check ID in one tier or gate, route condition |
| `ADAPTIVE_COMMAND_UNRESOLVED` | finding, 1 | `--resolve-commands`: `argv[0]` not found |
| `ADAPTIVE_BOUNDARY_EXISTS` | error, 1 | snapshot of a recorded task without `--replace` |
| `ADAPTIVE_BOUNDARY_UNKNOWN` | error, 1 | audit/clear/plan `--task` of an unrecorded task |
| `ADAPTIVE_BOUNDARY_RECORD_INVALID` | warning | unparseable record; the command continues |
| `ADAPTIVE_BOUNDARY_VIOLATION` | finding, 1 | audit findings |
| `ADAPTIVE_PROJECT_CHECK_MISSING` | warning | batch plan with no project-sourced batch check |
| `ADAPTIVE_CONTEXT_INVALID` | finding, 1 | context check structure |
| `ADAPTIVE_CONTEXT_STALE` | warning | context check staleness |

Removed codes: `ADAPTIVE_LEDGER_UNREADABLE`, `ADAPTIVE_LEDGER_UNWRITABLE`, `ADAPTIVE_ASSIGNMENT_UNKNOWN`,
`ADAPTIVE_ASSIGNMENT_EXISTS`, `ADAPTIVE_ASSIGNMENT_CLOSED`, `ADAPTIVE_ASSIGNMENT_NOT_RETURNED`,
`ADAPTIVE_GOVERNING_UNRESOLVED`, `ADAPTIVE_AUTHORITY_NOT_NARROWED`, `ADAPTIVE_CHILDREN_OUTSTANDING`,
`ADAPTIVE_RETURN_NOT_COMPLETED`, `ADAPTIVE_BASE_NOT_ANCESTOR`, `ADAPTIVE_HEAD_MOVED`, `ADAPTIVE_COMMIT_NOT_GRANTED`,
`ADAPTIVE_SCOPE_VIOLATION`, `ADAPTIVE_CHECK_OUTCOME_MISSING`, `ADAPTIVE_CHECK_NOT_PASSED`,
`ADAPTIVE_UNCOMMITTED_CHANGES`, `ADAPTIVE_CLOSED_UNVERIFIED`, `ADAPTIVE_LEDGER_FRAGMENT_IGNORED`,
`ADAPTIVE_PREEXISTING_DIRTY`. Warnings follow the shared `exit_on_warnings` convention of `devkit_dist.adapters.cli`.

Edge cases: a selected bundle without an extension contributes nothing; a missing receipt with no `--bundle` reads
only project config; a missing `[tool.devkit-adaptive]` is empty; `.` scope covers the worktree; renames count both
endpoints; an unborn HEAD in `--base` mode is `ADAPTIVE_REVISION_UNRESOLVED`.

### Design, domain and operations

- Design: new DESIGN-adaptive-extension-schema owns schema 1 fields, the `bundle:` mapping, check environment
  variables and the boundary record and plan file formats; source identity `features/extensions/` and
  `features/boundary/`; verification by fixture tests.
- Domain: `docs/steering/glossary.md` **Adaptive-dev current context** gains the fixed headings and `Source:` line;
  new terms **Adaptive extension**, **Task tier**, **Batch tier**. No DOMAIN document is affected: no document under
  `docs/domain/` mentions adaptive development, assignments or current context.
- Operations: `OPS-assignment-attention-routing` is retired with its subject; no new OPS document, because every kernel
  code carries its remediation in the advisory fix.

## 6. Verification & Test Plan

| AC | Proof |
| --- | --- |
| AC-01, AC-02, AC-17, AC-18 | `packages/devkit-adaptive/tests/integration/bundles/test_adaptive_dev.py`, `test_adaptive_dev_documents.py`, a kernel-asset test in `tests/integration/bundles/`; `devkit adaptive --help` in `tests/integration/package/test_runtime.py` |
| AC-03 to AC-06 | `tests/unit/features/extensions/`, `tests/integration/features/extensions/` against the fixture domain bundle (receipt and `--bundle` modes) |
| AC-07 to AC-09 | `tests/integration/features/plan/` (real Git, fixture extension, owner documents) |
| AC-10 to AC-13 | `tests/unit/features/boundary/`, `tests/integration/features/boundary/` (real Git worktrees) |
| AC-14 | `tests/integration/features/context/` |
| AC-15 | repository-preservation assertions in each feature's integration tests (`git status --porcelain` and index unchanged) |
| AC-16 | `packages/devkit-docs/tests/integration/features/documents/test_owners.py` plus the existing `list --file` tests |
| AC-19 | `tests/e2e/bundles/adaptive_dev/test_installed_consumer.py` (real wheels) and a schema/registry coverage test |
| AC-20 | `devkit rules check`, `devkit sync --check`, `tests/integration/package/test_documented_codes.py`, `just smoke` |

Between waves (`ADR-wave-check-tiers`): each task's exits, `just lint-check`, `just check`, `just test-affected` for the
unit and integration tests affected since the wave's start, changed e2e files, `devkit rules check`. Final wave:
`just lint-check`, `just check`, `just test-affected` (its full fallback is not suppressed),
`just test-e2e adaptive`, `just smoke`, `devkit rules check`, `devkit sync --check` and `git diff --check`.

## 7. Planning Decisions (carried from the accepted Planning)

The decisions below were settled in Planning (user answers `q1` to `q6`, all option (a)); Development implements them
as section 3 specifies. Development choices inside them are the spec's Assumptions.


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

