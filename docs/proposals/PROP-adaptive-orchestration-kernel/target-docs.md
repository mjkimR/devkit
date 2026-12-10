---
id: PROP-adaptive-orchestration-kernel-target
title: Target Living Spec Structure for PROP-adaptive-orchestration-kernel
status: draft
proposal: PROP-adaptive-orchestration-kernel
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
  - file: docs/capabilities/harness/CAP-HARN-agent-guidance.md
  - file: docs/steering/glossary.md
  - file: docs/development/reference/adaptive.md
  - file: docs/architecture/ARCH-05-3-command-plugins.md
  - file: docs/architecture/ARCH-08-1-agent-output.md
  - file: docs/capabilities/advisory/CAP-ADV-agent-advisory-protocol.md
---

# [Blueprint] PROP-adaptive-orchestration-kernel: Target Living Spec Structure

Planning decisions D1 to D11 of `proposal.md` section 3 settle the design; open questions `q1` to `q6` may change the
marked parts. Drafts show the recommended options. Line numbers are at HEAD `c5cdc5a8c`.

## 1. System Capabilities Plan (docs/capabilities/)

### CAP-DLV-adaptive-development (rewritten in place)

Summary and section 1 describe the kernel: approach value, one entry, kernel role overlays, the current-context
template, four command groups (CAP-DLV-adaptive-kernel) and the extension model. `entrypoints` drop
`subagents/swarm-worker.md` and, under `q4` (a), the import skill and playbook; they add the kernel references.

#### Rule drafts

1. **Kernel selection**: Replaces **Explicit selection**. WHERE `adaptive-dev:core` is selected, sync MUST deploy the
   `adaptive-dev` entry skill with its references, the `planner`, `implementer`, `reviewer`, `documenter` and
   `clarifier` role overlays, the current-context template and the pointer guidance, and no subagent, context file or
   product document; no preset changes the approach or a caller's lifecycle authority.
2. **Hub-only collaboration**: WHEN the coordinator delegates, each role MUST return only to the Host and MUST NOT
   delegate or address another role; a role that needs another task's output returns `needs_input`.
3. **Assignment brief**: Replaces **Assignment handoff**. WHEN delegating a writing task, the coordinator MUST name one
   owner, its literal write scope, dependency or none, the task-tier checks, completion evidence and the expected
   integration, and MUST record a boundary snapshot (CAP-DLV-adaptive-kernel) before dispatch.
4. **Kernel roles**: Replaces **Role checks**. WHERE a kernel role is used, it MUST run on a docs-bundle generic
   subagent with its kernel overlay followed by every extension overlay that extends it; no overlay expands tool, write
   or Git authority beyond the assignment.
5. **Current context record**: Replaces **Current context ownership**. WHEN a batch lands or work pauses, the Host
   MUST update `.devkit/adaptive-dev.md` with the kernel headings, the extension headings and a `Source:` line naming
   the last work commit it describes; roles return evidence or drafts and never edit it.
6. **Governing documents in briefs**: Replaces **Governing documents**. WHEN the coordinator partitions a
   multi-writer build, it MUST find the documents that govern the goal and name them in each assignment by ID, by
   absolute path where a document has no ID, or as `none`; an assignee treats them as constraints and returns a
   conflict with one to the Host instead of resolving it (`UC-advance-an-idea` 5b6).
7. **Extension use**: WHEN the entry starts product work, the coordinator MUST resolve the extensions with
   `devkit adaptive extensions show`, read every `entry.read` document and follow each `entry.routes` entry whose
   condition the work meets.
8. **Kernel text boundary**: Kernel assets MUST name no domain bundle; a domain bundle customizes adaptive
   development only through its extension file and its own assets.
9. **Task check tier**: WHEN a writing task returns, the Host MUST run the boundary audit, every task-tier check
   `devkit adaptive plan --tier task` lists for its changed paths and `devkit rules check` on its changed documents
   before the task joins the batch; a failing task returns for bounded repair.
10. **Batch check tier**: WHEN a batch is complete, the Host MUST run on the combined tree the project's complete
    verification, every batch-tier check `devkit adaptive plan --tier batch` lists, one independent review of the
    combined diff, the batch document step and `devkit adaptive context check`.
11. **Green batch landing**: IF a batch-tier check fails, THEN the Host MUST NOT land the batch until a bounded repair
    on the causing task's paths passes a rerun of the batch tier.
12. **Named gates**: WHERE an extension declares a gate, the Host MUST run it only when a route or its own judgment
    calls it, never per task.
13. **Batch document targets**: WHEN a batch is complete, the Host MUST give the `documenter` every document and
    uncovered path that `devkit adaptive plan --tier batch` lists, and MUST record each uncovered path the documenter
    leaves as `undocumented` in current context.

On landing, Development gives each `Replaces` draft its replaced rule's name where the intent is unchanged
(**Explicit selection**, **Assignment handoff**, **Role checks**, **Current context ownership**,
**Governing documents**), so those rule IDs stay, and drops the `Replaces` sentences.

#### Removed rules

- **Reusable execution contracts** (no archetypes remain).
- Under `q4` (a): **Explicit import entry**, **Approach independence**, **Untrusted source**, **Header inventory**,
  **Fit recommendation**, **One selection round**, **Target form**, **Archetype mapping**, **Removed authority**,
  **Provenance and license**, **Project-owned placement**, **Validation and trial**, and the closing paragraph citing
  rules 33-41 and 43.

#### Unchanged rules

All other rules keep their text and IDs, including **Truthful verification** (applies to every tier),
**Coordinator-led delegation**, **Writer isolation**, **Recovery**, **Current-state documents**, **Context
preservation**, **One name**, **Planned direction documents** and **Planned direction upkeep**.

#### Non-rule edits

- Section 2 In-Scope drops import and reusable archetypes; adds extension resolution and tiered verification.
  Scope Excluded keeps "a runtime scheduler, agent bus" and adds "peer-to-peer role messaging".
- Section 4: the Optional roles and Reusable execution agents tables become one kernel-role table (role, base
  subagent, Git boundary); the Import section is removed under `q4` (a); Product notes and resume describes the
  current-context headings and `Source:` line; Integration keeps its text minus "the assignment ledger is explicit and
  untracked".

### CAP-DLV-adaptive-kernel (new, `status: active` when written)

Owner of the four command groups and the extension contract; entrypoints under
`packages/devkit-adaptive/src/devkit_adaptive/features/`. Rule drafts:

1. **Extension discovery**: `devkit adaptive extensions show` MUST read `adaptive/extension.toml` from the managed tree
   of each selected bundle in selection order, then `[adaptive]` of `.devkit/config.toml`, and print the merged result.
2. **Extension conflicts**: IF two sources define the same role ID, check ID or route condition, THEN the command MUST
   fail with `ADAPTIVE_EXTENSION_CONFLICT` naming both sources.
3. **Extension validation**: `devkit adaptive extensions check` MUST report every unknown schema version, missing
   referenced document, unknown role base, non-command task-tier entry and unresolvable `argv[0]` together with
   `ADAPTIVE_EXTENSION_INVALID`.
4. **Resolved plan**: `devkit adaptive plan --tier <tier>` MUST print, in a deterministic order, the checks whose
   `paths` cover a given or changed path, the roles the tier names and, for `batch`, the document targets.
5. **Uncovered paths**: WHEN the batch plan is computed, the command MUST list each changed path that no document's
   `entrypoints` and no `docs.path_owners` entry covers and no `docs.ignore` prefix covers.
6. **Boundary snapshot**: `devkit adaptive boundary snapshot --task <id>` MUST record HEAD and the digests of paths
   dirty at assignment under the Git directory and write no tracked file.
7. **Scope overlap**: `devkit adaptive boundary check` MUST report every pair of task scopes that overlap as literal
   path prefixes with `ADAPTIVE_SCOPE_OVERLAP`.
8. **Boundary audit**: `devkit adaptive boundary audit --task <id>` MUST report changed paths outside the scope,
   changed `boundary.hub_only` paths, commits without commit authority and changed dirty-at-assignment files, and exit
   `1` with `ADAPTIVE_BOUNDARY_VIOLATION` when any is found.
9. **Literal scope**: Scope comparison MUST use normalized literal path prefixes, with `.` covering the worktree.
10. **Context check**: `devkit adaptive context check` MUST fail with `ADAPTIVE_CONTEXT_INVALID` on a missing required
    heading or a missing or unresolvable `Source:` commit.
11. **Context staleness**: WHEN a commit after the `Source:` commit changes a path other than the record, the command
    MUST report `ADAPTIVE_CONTEXT_STALE` as a warning.
12. **Repository preservation**: The commands MUST leave tracked files, the index and every worktree's status
    unchanged.
13. **Approach independence**: The commands MUST require no approach value and no bundle selection, except that
    extension discovery reads only selected bundles.
14. **Independent installation**: The distribution MUST install the commands without devkit-spec.

### CAP-DLV-adaptive-assignments (retired)

Retired by the docs bundle's retirement procedure (`CAP-DOCS-document-model#archive-placement`); inbound references in
`UC-advance-an-idea`, `ARCH-05-3-command-plugins`, `ARCH-08-1-agent-output` and `CAP-ADV-agent-advisory-protocol` are
repaired to CAP-DLV-adaptive-kernel or removed.

### CAP-HARN-agent-guidance

- Line 309 "The `adaptive-dev:core` entry, its roles and current context" stays; no rule change.

## 2. Use Cases Plan (docs/usecases/)

- `UC-advance-an-idea`: extensions 3a (resume reads current context and runs `context check` instead of
  `assignment list`), 5b and 5b1 (no role leads; hub only), 5c and the scenario "Out-of-scope return" (boundary audit,
  `ADAPTIVE_BOUNDARY_VIOLATION`), 7c (batch document targets), "Resume from recorded assignments" becomes "Resume from
  current context"; `usecases` and `entrypoints` drop `CAP-DLV-adaptive-assignments` and the assignment CLI.
- New UC-extend-adaptive-development: a domain bundle author declares an extension, checks it with
  `extensions check`, pins `plan` output in tests, and a project selecting both runs a batch through the domain's
  roles, checks and gate.
- `UC-import-third-party-agent-assets`: retired under `q4` (a).

## 3. Architecture & Decision Impact (docs/architecture/ & docs/decisions/)

- `ARCH-05-1-containers` line 167: "Owns the opt-in `adaptive-dev` bundle and `devkit adaptive assignment` commands"
  becomes "Owns the opt-in `adaptive-dev` kernel bundle and the `devkit adaptive` extensions, plan, boundary and
  context commands".
- `ARCH-05-2-components` lines 81-84: features `extensions`, `plan`, `boundary`, `context`; edges
  `devkit_dist.features.project` (selected bundles) and `devkit_docs.features.documents` (entrypoint lookup) stay;
  intra-package edges `plan` → `extensions`, `boundary` → `extensions`; the public read use case becomes the
  extensions resolver; the swarm-archetype and import sentences are removed. Line 155 is unchanged.
- `ARCH-07-deployment` lines 200-205: presets become `adaptive-dev:core` only (plus `adaptive-dev:import` if `q4` keeps
  it); the asset list drops archetypes.
- `ARCH-04-2-delivery-policy` line 51 is unchanged (writer isolation stays).
- `ARCH-05-3-command-plugins` and `ARCH-08-1-agent-output`: the assignment example becomes a kernel command example.
- Searched `docs/architecture/` for "adaptive", "assignment", "swarm", "ledger" and "current context"; the lines above
  are every normative hit.
- Decisions: PADRs `PADR-adaptive-kernel-recast`, `PADR-adaptive-extension-points`, `PADR-adaptive-check-tiers`.
  `ADR-adaptive-assignment-commands`, `ADR-adaptive-assignment-ledger-storage` and `ADR-skill-local-swarm-roles` become
  `superseded`; `ADR-adaptive-development-and-research` gains its "Superseded in part" line.
  `ADR-reject-adaptive-lifecycle-hooks` stays accepted (the kernel adds no hook gate either).

## 4. Development Conventions & Governance (docs/development/ & .devkit/)

- `docs/development/reference/adaptive.md`: rewritten for the four command groups, extension schema reference and
  codes.
- `.devkit/architecture.toml` lines 177-186: `features`, `feature_dependencies`, `public_modules`.
- Not Living Spec, but Development changes them: `packages/devkit-adaptive/README.md`, `guides/INSTALL_GUIDE.md`,
  `guides/install/bundle-recommendations.md`, `guides/install/adaptive-dev-sdd-adoption.md`, `README.md`,
  `tests/e2e/smoke.sh` (lines 54, 227, 238, 317), `scripts/_lib.sh`, `scripts/affected_tests.py`, release manifests.

## 5. System Before & After Comparison (Before & After)

| Concern | Before | After |
| --- | --- | --- |
| Dispatch boundary | Ledger with lock, events, 4 verbs (unused); g-producer script | `boundary snapshot|check|audit`, no ledger |
| Roles | 6 subagents, 5 skill-local overlays | 5 kernel overlays on docs-bundle subagents, extension overlays |
| Domain customization | Fork the entry or ignore the bundle | `adaptive/extension.toml` resolved by `extensions` |
| Verification | Truthful reporting only | Task, batch, gate and landing tiers |
| Document sync | Host judgment per retained item | `plan --tier batch` targets plus documenter |
| Resume | Free-form current context | Fixed headings, `Source:` commit, `context check` |

## 6. Formal Responsibility Impact and Maintenance

| Responsibility | IDs / destination or unaffected reason | Source identity and statement owner | Action / evidence |
| --- | --- | --- | --- |
| Domain | `docs/steering/glossary.md` line 61 **Adaptive-dev current context** gains the `Source:` line and fixed headings; new terms **Adaptive extension**, **Task tier**, **Batch tier** | Glossary owns terms; CAP-DLV-adaptive-kernel owns behavior | Update glossary rows; `devkit rules check` |
| Design | New DESIGN-adaptive-extension-schema datasheet (schema 1 fields, merge order, plan output) | `packages/devkit-adaptive/src/devkit_adaptive/features/extensions/`; the design owns the format | Create with the feature; fixture tests |
| Operations | `OPS-assignment-attention-routing` retired with its subject; no new OPS document: boundary and context codes route to the Host through their advisory remediation | `devkit-adaptive` `base/errors.py` | Retire; repair links |
