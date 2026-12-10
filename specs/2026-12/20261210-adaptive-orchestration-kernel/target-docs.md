---
id: PROP-adaptive-orchestration-kernel-target
title: Target Living Spec Structure for PROP-adaptive-orchestration-kernel
status: draft
proposal: SPEC-adaptive-orchestration-kernel
created_at: 2026-12-10
targets:
  - file: docs/capabilities/delivery/CAP-DLV-adaptive-development.md
  - file: docs/capabilities/delivery/CAP-DLV-adaptive-assignments.md
  - file: docs/operations/OPS-assignment-attention-routing.md
  - file: docs/usecases/delivery/UC-advance-an-idea.md
  - file: docs/usecases/delivery/UC-import-third-party-agent-assets.md
  - file: docs/architecture/ARCH-05-1-containers.md
  - file: docs/architecture/ARCH-05-2-components.md
  - file: docs/architecture/ARCH-07-deployment.md
  - file: docs/architecture/ARCH-05-3-command-plugins.md
  - file: docs/architecture/ARCH-08-1-agent-output.md
  - file: docs/capabilities/advisory/CAP-ADV-agent-advisory-protocol.md
  - file: docs/capabilities/documents/CAP-DOCS-document-lookup.md
  - file: docs/steering/glossary.md
  - file: docs/development/reference/adaptive.md
  - file: docs/decisions/2026-11/20261110-adaptive-assignment-commands.md
  - file: docs/decisions/2026-11/20261110-adaptive-assignment-ledger-storage.md
  - file: docs/decisions/2026-11/20261106-skill-local-swarm-roles.md
  - file: docs/decisions/2026-11/20261102-adaptive-development-and-research.md
  - file: docs/decisions/2026-12/20261210-cli-leaf-pruning.md
  - file: docs/decisions/2026-11/20261110-adaptive-requires-document-system.md
  - file: docs/decisions/2026-11/20261113-coordinator-led-adaptive-delegation.md
  - file: docs/decisions/2026-11/20261110-adaptive-dev-distribution.md
  - file: docs/decisions/2026-11/20261110-reject-adaptive-lifecycle-hooks.md
---

# [Blueprint] PROP-adaptive-orchestration-kernel: Target Living Spec Structure

Planning decisions D1 to D12 (carried in `PLAN-adaptive-orchestration-kernel` section 7) settle the design, with the user's answers to `q1` to `q6`
(historical Git `df85a79977d40449ac4bbc399a53718182e03bb9:docs/proposals/PROP-adaptive-orchestration-kernel/envelopes/answer-01.yaml`) folded. Drafts land under their own bold names (D12): Development repairs
every citation of a replaced rule ID in the same change; **Governing documents** is edited in place. Line numbers are at HEAD `c5cdc5a8c`.

## 1. System Capabilities Plan (docs/capabilities/)

### CAP-DLV-adaptive-development (rewritten in place)

Summary and section 1 describe the kernel: approach value, one entry, kernel role overlays, the current-context
template, the four command groups (CAP-DLV-adaptive-kernel) and the extension model, and drop "optional role leads"
and "three reusable execution archetypes". `entrypoints` drop `subagents/swarm-worker.md` and the import skill and
playbook (user, `q3` (a)); they add the kernel references and overlays.

#### Rule drafts

1. **Kernel selection**: Replaces **Explicit selection**. WHERE `adaptive-dev:core` is selected, sync MUST deploy the
   `adaptive-dev` entry skill with its references, the `planner`, `implementer`, `reviewer`, `documenter` and
   `clarifier` role overlays, the current-context template and the pointer guidance, and no subagent, context file or
   product document; no preset changes the approach or a caller's lifecycle authority.
2. **Hub-only collaboration**: WHEN the coordinator delegates, each role MUST return only to the Host and MUST NOT
   delegate or address another role; a role that needs another task's output returns `needs_input`.
3. **Assignment brief**: Replaces **Assignment handoff**. WHEN delegating a writing task, the coordinator MUST name one
   owner, its literal write scope, commit authority, dependency or none, the task-tier checks, completion evidence and
   the expected integration, MUST record them with `devkit adaptive boundary snapshot` before dispatch, and MUST clear
   the record with `devkit adaptive boundary clear` when the task joins the batch or is dropped.
4. **Kernel roles**: Replaces **Role checks**. WHERE a kernel role is used, the Host MUST name its kernel overlay as the
   role file of a docs-bundle generic subagent and list in the brief every extension overlay that extends it, which the
   child reads after the kernel overlay; no overlay expands tool, write or Git authority beyond the assignment.
5. **Current context record**: Replaces **Current context ownership**. WHEN a batch is complete (before it lands),
   work pauses or a failure checkpoint is taken, the Host MUST update `.devkit/adaptive-dev.md` with the kernel and extension headings and a
   `Source:` line naming the last work commit it describes; its In flight section MUST retain source identity, dirty
   or unmerged results, active ownership and the next recovery action. Roles return evidence or drafts and never edit
   it.
6. **Governing documents** (edited in place, ID kept): the sentence "Recording validates the same governing values
   through `CAP-DLV-adaptive-assignments`." is removed; the rest of the rule is unchanged.
7. **Extension use**: WHEN the entry starts product work, the coordinator MUST resolve the extensions with
   `devkit adaptive extensions show`, read every `entry.read` document and follow each `entry.routes` entry whose
   condition the work meets.
8. **Kernel text boundary**: Kernel assets MUST name no domain bundle; a domain bundle customizes adaptive
   development only through its extension file and its own assets. Test: a kernel-asset test in
   `packages/devkit-adaptive/tests/integration/bundles/`.
9. **Task check tier**: WHEN a writing task returns, the Host MUST run `devkit adaptive boundary audit`, every
   task-tier check `devkit adaptive plan --tier task` lists for the task's changed paths and `devkit rules check` on its
   changed documents before the task joins the batch; a failing task returns for bounded repair.
10. **Batch check tier**: WHEN a batch is complete, the Host MUST run on the combined tree, before landing and in this
    order, the project's complete verification and every batch-tier check `devkit adaptive plan --tier batch` lists,
    one independent `reviewer` pass over the combined diff, the batch document step (**Batch current-state
    documents**), the current-context update (**Current context record**), and then `devkit rules check` on changed
    documents, any project-defined document checks and `devkit adaptive context check`.
11. **Green batch landing**: IF a batch-tier check fails, THEN the Host MUST NOT land the batch until a bounded repair
    task scoped to the failure, under a new boundary snapshot, passes a rerun of the batch tier from its first step
    (or, for a repair confined to documents or the current-context record, of the document checks and
    `devkit adaptive context check`), unless the failure
    also reproduces on the batch base and the user authorizes landing with it recorded under "Open questions and
    limitations".
12. **Named gates**: WHERE an extension declares a gate, the Host MUST run it only when a route or its own judgment
    calls it, never per task.
13. **Batch recovery**: Replaces **Recovery**. On failure or interruption, the Host MUST stop or collect running roles
    before releasing ownership and preserve active, dirty or unmerged worktrees until their results are retained or
    removal has separate authority; failed batch checks follow **Green batch landing**.
14. **Batch current-state documents**: Replaces **Current-state documents** (whole rule). WHEN a batch is complete,
    before it lands, the Host MUST give a `documenter` task every document target and uncovered path
    `devkit adaptive plan --tier batch` lists, have it update the current-state documents the subject warrants,
    describing current state, linking rather than copying content and writing nothing for a discarded experiment, and
    map each retained behavior, structure or choice in current context to its document ID, to its path where the
    document has no ID, or to `undocumented` (`UC-advance-an-idea` 6c, 7c); a document check that could not run is
    reported as unverified. IF the project has no document yet, THEN the Host MUST record that fact in current
    context, MUST NOT seed a document tree and writes the first document only where a retained subject warrants one,
    in the document system's kinds. Document work adds no per-change record, SDD Unit, approval or envelope. Test:
    `packages/devkit-adaptive/tests/integration/bundles/test_adaptive_dev_documents.py`.

    The Host MUST assess warranted DOMAIN, DESIGN and OPS responsibilities against the described source identity:
    affected IDs/statements, sole owner, maintenance action and source/detail/artifact verification, or a bounded
    unaffected reason. It consumes shared core policy (`CAP-DOCS-document-model`, `CAP-DOCS-documentation-ownership`).
    Composed rename/root moves, splits, reclassification and retirement preserve canonical/artifact ownership,
    actual ordinary link destinations and existing source/action authority. Source changes invalidate affected
    evidence; missing required coverage remains `undocumented`. Tests:
    `packages/devkit-adaptive/tests/e2e/bundles/adaptive_dev/test_formal_document_lifecycle_scenarios.py`.

    Development repairs the inbound citations of `#current-state-documents` (`ADR-adaptive-requires-document-system`,
    `test_adaptive_dev_documents.py`) to the new rule ID.

#### Removed rules

- **Reusable execution contracts** (no archetypes remain).
- Import rules (user, `q3` (a)): **Explicit import entry**, **Approach independence**, **Untrusted source**, **Header inventory**,
  **Fit recommendation**, **One selection round**, **Target form**, **Archetype mapping**, **Removed authority**,
  **Provenance and license**, **Project-owned placement**, **Validation and trial**, and the closing paragraph citing
  rules 33-41 and 43.

#### Unchanged rules

All other rules keep their text and IDs, including **Truthful verification** (applies to every tier),
**Approach inspection** and **Inactive entry** (`/adaptive-dev` stays adaptive-dev-only, user `q6` (a)),
**Coordinator-led delegation**, **Writer isolation**, **Context preservation**, **One name**, **Independent
installation**, **Planned direction documents** and **Planned direction upkeep**.

#### Non-rule edits

- Section 2 In-Scope drops import, reusable archetypes and optional role leads; adds extension resolution and tiered
  verification. Scope Excluded keeps "a runtime scheduler, agent bus" and adds "peer-to-peer role messaging".
- Section 4: the Optional roles and Reusable execution agents tables become one kernel-role table (role, base
  subagent, Git boundary); the Import section is removed (user, `q3` (a)); Product notes and resume describes the
  current-context headings and the `Source:` line; Integration drops "the assignment ledger is explicit and
  untracked".

### CAP-DLV-adaptive-kernel (new, `status: active` when written)

Owner of the four command groups and the extension contract; entrypoints under
`packages/devkit-adaptive/src/devkit_adaptive/features/`. The field formats live in DESIGN-adaptive-extension-schema;
this capability owns the behavior. Rule drafts:

1. **Extension discovery**: `devkit adaptive extensions show` MUST read each selected bundle's `adaptive/extension.toml`
   through the installation receipt's deployed asset path (an override first), then `[tool.devkit-adaptive]` of
   `.devkit/config.toml`, merge them by bundle name, file order and then project config, drop the entries the
   project's `disable` list names, and print the result.
2. **Extension conflicts**: IF two sources define the same role ID, check ID or route condition, THEN the command MUST
   fail with `ADAPTIVE_EXTENSION_CONFLICT` naming both sources.
3. **Extension validation**: `devkit adaptive extensions check` MUST report every unknown schema version, missing
   referenced document, unknown role base or `extends` target, non-command task-tier entry and `disable` ID naming no
   entry together with `ADAPTIVE_EXTENSION_INVALID`.
4. **Command resolution**: WHERE `--resolve-commands` is given, `extensions check` MUST also report each check whose
   `argv[0]` does not resolve on the running machine.
5. **Unsynced bundle input**: WHERE `--bundle <source dir>` is given, `extensions show|check` and `plan` MUST read that
   bundle source's extension instead of the receipt, with no project required; extension paths are bundle-source
   relative in both modes and printed project-relative.
6. **Resolved plan**: `devkit adaptive plan --tier <tier>` MUST print, in a deterministic order, the checks whose
   `paths` cover a given or changed path, the roles the tier names and, for `batch`, the document targets.
7. **Check inputs**: WHERE `plan` is given `--task <id>` or `--base <rev>`, it MUST write the changed-path list under the
   common Git directory, keyed by task or batch, and print for each check the environment `DEVKIT_ADAPTIVE_BASE` and
   `DEVKIT_ADAPTIVE_CHANGED` (that file); with `--paths` it MUST set no base.
8. **Project check warning**: WHEN `plan --tier batch` finds no project-level batch check, it MUST warn
    `ADAPTIVE_PROJECT_CHECK_MISSING`.
9. **Uncovered paths**: WHEN the batch plan is computed, the command MUST list each changed path that no current
   document of the selected namespace covers through `entrypoints` and no `docs.ignore` prefix covers.
10. **Boundary snapshot**: `devkit adaptive boundary snapshot --task <id> --scope <prefix>... [--commit] [--worktree
   <path>]` MUST record the task worktree, HEAD, scope, commit authority and the digests of paths dirty at assignment
   under the common Git directory by atomic replace, refuse an existing task ID unless `--replace` is given, and write
   no tracked file.
11. **Corrupt record**: IF a boundary record cannot be parsed, THEN every boundary command MUST report
    `ADAPTIVE_BOUNDARY_RECORD_INVALID` naming the task and continue with the other records.
12. **Scope overlap**: `devkit adaptive boundary check` MUST report every pair of recorded task scopes that overlap with
    `ADAPTIVE_SCOPE_OVERLAP`.
13. **Boundary audit**: `devkit adaptive boundary audit --task <id>` MUST report, from the recorded snapshot, changed
    paths outside the scope, changed `boundary.hub_only` paths, commits without commit authority and changed
    dirty-at-assignment files, and exit `1` with `ADAPTIVE_BOUNDARY_VIOLATION` when any is found.
14. **Boundary listing**: `devkit adaptive boundary list` MUST print each recorded task with its scope, worktree, HEAD
    and dirty state and make no agent liveness claim; `clear --task <id>` removes one record.
15. **Literal scope**: Scope comparison MUST use normalized literal prefixes on whole path segments, with `.` covering
    the worktree.
16. **Context check**: `devkit adaptive context check` MUST fail with `ADAPTIVE_CONTEXT_INVALID` on a missing kernel or
    extension heading or a missing `Source:` line, with a fix naming the template headings.
17. **Context staleness**: WHEN a commit in `Source..HEAD` changes a path other than the record, or `Source` is
    unresolvable or not an ancestor of HEAD, the command MUST report `ADAPTIVE_CONTEXT_STALE` as a warning whose fix
    names the landed commit to record.
18. **Repository preservation**: The commands MUST leave tracked files, the index and every worktree's status
    unchanged.
19. **Approach independence**: The commands MUST require no approach value; only extension discovery reads the bundle
    selection.

Installation without devkit-spec stays `CAP-DLV-adaptive-development#independent-installation`.

### CAP-DOCS-document-lookup

1. **Entrypoint owner query**: The public read use case of `devkit_docs.features.documents` that the `--file` filter
   of `list` uses MUST return, for a set of workspace-relative paths, the current non-historical documents of the
   selected namespaces whose frontmatter `entrypoints` overlap each path, and the paths no document covers, with the
   same overlap rule as `list --file`.

### CAP-DLV-adaptive-assignments (retired)

Retired by the docs bundle's retirement procedure (`CAP-DOCS-document-model#archive-placement`); inbound references in
`UC-advance-an-idea`, `ARCH-05-3-command-plugins`, `ARCH-08-1-agent-output`, `CAP-ADV-agent-advisory-protocol` and
the ADRs of section 3 are repaired to CAP-DLV-adaptive-kernel or removed.

## 2. Use Cases Plan (docs/usecases/)

- `UC-advance-an-idea`: extensions 3a (resume reads current context, runs `context check` and `boundary list` instead
  of `assignment list`), 5b and 5b1 (no role leads; hub only), 5c and the scenario "Out-of-scope return" (boundary
  audit, `ADAPTIVE_BOUNDARY_VIOLATION`), 7c (batch document targets), "Resume from recorded assignments" becomes
  "Resume from current context"; `usecases` and `entrypoints` drop `CAP-DLV-adaptive-assignments` and the assignment
  CLI.
- New UC-extend-adaptive-development: a domain bundle author declares an extension, checks it with `extensions check
  --bundle`, pins `plan` output in tests, and a project selecting both runs a batch through the domain's roles, checks
  and gate. Its main scenario includes the worked example of `ADR-adaptive-extension-points` section 4: adding a
  domain subagent role, overlaying a kernel role, and the project enabling or disabling either.
- `UC-import-third-party-agent-assets`: retired (user, `q3` (a)).

## 3. Architecture & Decision Impact (docs/architecture/ & docs/decisions/)

- `ARCH-05-1-containers` line 167: "Owns the opt-in `adaptive-dev` bundle and `devkit adaptive assignment` commands"
  becomes "Owns the opt-in `adaptive-dev` kernel bundle and the `devkit adaptive` extensions, plan, boundary and
  context commands".
- `ARCH-05-2-components` lines 81-84: features `extensions`, `plan`, `boundary`, `context`; edges
  `devkit_dist.features.project` (receipt and selected bundles) and `devkit_docs.features.documents` (the new public
  entrypoint-owner use case) stay; intra-package edges `plan` → `extensions`, `plan` → `boundary`, `boundary` → `extensions`,
  `context` → `extensions`; the public read
  use case becomes the extensions resolver; the swarm-archetype and import sentences are removed. Line 155 is
  unchanged. The devkit_docs public module list gains the entrypoint-owner use case.
- `ARCH-07-deployment` lines 200-205: presets become `adaptive-dev:core` only (`adaptive-dev:import`
  is deleted, user `q3` (a)); the asset list drops archetypes.
- `ARCH-04-2-delivery-policy` line 51 is unchanged (writer isolation stays).
- `ARCH-05-3-command-plugins` and `ARCH-08-1-agent-output`: the assignment example becomes a kernel command example.
- Searched `docs/architecture/` for "adaptive", "assignment", "swarm", "ledger" and "current context"; the lines above
  are every normative hit.
- Decisions: PADRs `ADR-adaptive-kernel-recast`, `ADR-adaptive-extension-points`, `ADR-adaptive-check-tiers`.
  `ADR-adaptive-assignment-commands`, `ADR-adaptive-assignment-ledger-storage` and `ADR-skill-local-swarm-roles` become
  `superseded` with `superseded_by`; `ADR-adaptive-development-and-research`, `ADR-cli-leaf-pruning`,
  `ADR-adaptive-requires-document-system`, `ADR-coordinator-led-adaptive-delegation` and
  `ADR-adaptive-dev-distribution` gain their reciprocal "Superseded in part" lines repeating the PADR statements
  (for `ADR-adaptive-development-and-research`, also the product-researcher scope clause).
  `ADR-reject-adaptive-lifecycle-hooks` stays accepted (the kernel adds no hook gate); its two citations of the
  assignment commands are repaired as reference repairs only.

## 4. Development Conventions & Governance (docs/development/ & .devkit/)

- `docs/development/reference/adaptive.md`: rewritten for the four command groups, extension schema reference, check
  inputs and codes.
- `.devkit/architecture.toml` lines 100-115 (devkit_docs public modules) and 177-186 (devkit_adaptive features, edges,
  public modules).
- Not Living Spec, but Development changes them: `packages/devkit-adaptive/README.md`, `guides/INSTALL_GUIDE.md`,
  `guides/install/bundle-recommendations.md`, `guides/install/adaptive-dev-sdd-adoption.md`, `README.md`,
  `tests/e2e/smoke.sh` (lines 54, 227, 238, 317), `scripts/_lib.sh`, `scripts/affected_tests.py`, release manifests,
  `pyproject.toml`, `uv.lock`, `tools/devkit-dev/tests/integration/test_bundle_citations.py`.

## 5. System Before & After Comparison (Before & After)

| Concern | Before | After |
| --- | --- | --- |
| Dispatch boundary | Ledger with lock, events, 4 verbs (unused); g-producer script | `boundary snapshot|check|audit|list|clear`, per-task records, no ledger |
| Roles | 6 subagents, 5 skill-local overlays, role leads | 5 kernel overlays on docs-bundle subagents plus extension overlays; hub only |
| Domain customization | Fork the entry or ignore the bundle | `adaptive/extension.toml` resolved by `extensions`, project `[tool.devkit-adaptive]` |
| Verification | Truthful reporting only | Task, batch, gate and landing tiers |
| Document sync | Host judgment per retained item | `plan --tier batch` targets from `entrypoints`, documenter |
| Resume | Free-form current context, `assignment list` | Fixed headings with In flight, `Source:` commit, `context check`, `boundary list` |

## 6. Formal Responsibility Impact and Maintenance

| Responsibility | IDs / destination or unaffected reason | Source identity and statement owner | Action / evidence |
| --- | --- | --- | --- |
| Domain | `docs/steering/glossary.md` line 61 **Adaptive-dev current context** gains the fixed headings and `Source:` line; new terms **Adaptive extension**, **Task tier**, **Batch tier** | Glossary owns terms; CAP-DLV-adaptive-kernel owns behavior | Update glossary rows; `devkit rules check` |
| Design | New DESIGN-adaptive-extension-schema datasheet: schema 1 fields, check environment variables, record format of boundary snapshots; links kernel rules for behavior | `packages/devkit-adaptive/src/devkit_adaptive/features/extensions/` and `boundary/`; the design owns formats only | Create with the features; fixture tests |
| Operations | `OPS-assignment-attention-routing` retired with its subject; no new OPS document: boundary and context codes carry their remediation in the advisory output | `devkit-adaptive` `base/errors.py` | Retire; repair links |
