---
reconcile_id: REC-spec-wave-execution
status: resolved
targets:
  - file: docs/capabilities/delivery/CAP-DLV-delivery-workflows.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-delivery-roles.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-spec-bundles.md
    resolution: modified
  - file: docs/capabilities/harness/CAP-HARN-command-mount.md
    resolution: modified
  - file: docs/usecases/delivery/UC-drive-development-to-integration.md
    resolution: modified
  - file: docs/architecture/ARCH-04-delivery-strategy.md
    resolution: modified
  - file: docs/architecture/ARCH-04-1-ecosystem-boundaries.md
    resolution: modified
  - file: docs/architecture/ARCH-04-2-delivery-policy.md
    resolution: modified
  - file: docs/architecture/ARCH-05-2-components.md
    resolution: modified
  - file: docs/domain/delivery/DOMAIN-delivery-relationships.md
    resolution: modified
  - file: docs/designs/delivery/DESIGN-spec-wave-execution/design.md
    resolution: modified
  - file: docs/operations/OPS-spec-wave-recovery.md
    resolution: modified
  - file: docs/capabilities/traceability/CAP-TRACE-code-entrypoints.md
    resolution: modified
  - file: docs/steering/glossary.md
    resolution: modified
related_designs:
  - DESIGN-spec-wave-execution
related_domains:
  - DOMAIN-delivery-relationships
related_operations:
  - OPS-spec-wave-recovery
---

# Reconciliation of SPEC-spec-wave-execution

## Contract comparison

The Phase B implementation is committed at `49f15deb6`. Its technical code review, recorded at `659f4b928`, passed after four rounds. The reconciliation compares the Development handoff `bf58604be` through the Phase C working tree. The reflection covers all twelve targets in `PROP-spec-wave-execution-target` and two additional owners identified during reconcile review.

Round 1 of the independent reconcile review found an AC-03 mismatch in the Phase B reader. Inside the handoff tail it accepted active level-two wave headings indented by one to three spaces. The Phase C change in `packages/devkit-spec/src/devkit_spec/features/entrypoints/repositories/bundle.py` rejects those headings. The regressions in `packages/devkit-spec/tests/unit/features/entrypoints/test_wave_reader.py` produced six failures before the fix. All seven focused cases and all 77 combined reader, graph and CLI checks passed afterward. This evidence applies to the working-tree correction.

The Host approved the traceability capability and the project glossary as additional targets after Round 1.

| Living Spec owner | Delivered change and evidence |
| --- | --- |
| `CAP-DLV-spec-bundles` | The public command admits a sequential list or a validated graph. The capability owns the task grammar, handoff tail, ordinal preservation, literal reservations, output streams, exit classes and corrective actions. The shared entrypoints reader, worker graph/path services and `test_wave_check.py` establish parsing, canonical admission and the public interface. |
| `CAP-HARN-command-mount` | The command catalog, workspace and format options, and exit table agree with the `wave_group` mount in `devkit_spec/cli.py`. Mounted CLI tests invoke it from a subdirectory with both implicit and explicit roots. |
| `CAP-DLV-delivery-roles` | The core preset registers the optional editing leaf. Its source template and rendered contracts establish edit and read-only Git authority, the leaf brief, host-specific tools, the delegation limit and the use of available attribution. `test_role_contracts.py` checks the three projections. |
| `CAP-DLV-delivery-workflows` | The Git authority and effort-based review rules incorporate the leaf and the independent code review required after concurrent emulated-host writes. The activity owner admits literal and indirect outputs, checks the combined tree, records verified source with its handoff and retains blocked work. The worker and delegation guidance records independently verified tracked sync outputs outside leaf assignments. `test_wave_dispatch_guidance.py`, `test_effort_procedure.py` and `test_wave_recovery.py` exercise these boundaries. |
| `UC-drive-development-to-integration` | Two consumers share a verified prerequisite. A failed combined exit holds dependents until repair and a committed green handoff. Whole-spec code review and effort-based reconciliation have distinct evidence. The pilot and history fixtures exercise this route. |
| `ARCH-04-delivery-strategy` and `ARCH-04-1-ecosystem-boundaries` | The activity worker or direct Host owns the combined result. The Host retains lifecycle authority. The deepest chain is Host → activity worker → leaf. The strategy records the code-review exception separately from reconciliation. Compare the two worker templates and effort guidance. |
| `ARCH-04-2-delivery-policy` | Worktree allocation follows the independently scheduled activity. Its supervised leaves share the activity checkout. Independent adaptive writers retain the allocation in `ADR-worktree-isolated-parallel-workers`. |
| `ARCH-05-2-components` | The spec worker owns `CheckWaveUseCase`, its CLI and admission services. It calls the public entrypoints bundle reader across the existing worker-to-entrypoints dependency in `.devkit/architecture.toml`. The isolated-execution supervisor keeps its own responsibilities. |
| `CAP-TRACE-code-entrypoints` | The derivation contract distinguishes legacy boundary parsing from quoted graph literals and stops task metadata at the handoff delimiter. The shared reader preserves quoted punctuation for graph tasks. Entrypoint boundary and handoff-reader tests exercise both grammars and the metadata cutoff. |
| `docs/steering/glossary.md` | The glossary defines a task wave as a numbered group of tasks verified together within one spec and names `CAP-DLV-spec-bundles` as its owner. The domain document describes the dependency relationships. |

The package README exposes the command next to its spec mounts. The spec bundle sources carry the task, dispatch, recovery and review procedures into the managed assets and host projections through sync. The implementation receipt is `.devkit/installation.json`.

### Planned direction and decision

The four capability drafts in the target blueprint now have current statements in their owning capabilities. Two replacements update the existing workflow rules for worker Git authority and effort-based review. The other targets acquire the associated interaction, architecture and formal documentation. The pre-existing targets had no pending wave rule or planned frontmatter to clear. The workflow capability's references to planned-rule syntax describe the general Doc-first procedure.

`ADR-spec-worktree-orchestrator` remains accepted. Its confirmation cases are covered by the CLI, role, dispatch, pilot and recovery fixtures and the recorded Wave 3 pilot. The four Decision Outcome clauses point to the delivery roles, delivery workflows, ecosystem boundaries and strategy sections updated here.

## Formal document impact

| Role and action | Source identity, ownership and verification |
| --- | --- |
| Create `DESIGN-spec-wave-execution` | The design owns the mechanism connecting the shared Markdown reader, canonical path checks, combined exits and committed journal. Compare `features/entrypoints/repositories/bundle.py`, the worker use case/services and `spec-orchestrate/references/recovery.md` in the spec package and bundle. The CLI tests check admission. The history fixture tests a fenced future heading, held and stale waves, rewrites and first-parent introduction. |
| Extend `DOMAIN-delivery-relationships` | A task ID belongs to one Unit. An edge names a prerequisite in a strictly earlier wave of the same Unit. The worked relationship example distinguishes these edges from Unit prerequisites, including two Units each declaring T-01. The worker's graph validator builds the dependency map from a single Unit's tasks. |
| Create `OPS-spec-wave-recovery` | Operations routes interrupted writers, changed prerequisites and unexplained paths to the activity owner or the Host retaining the worktree. The recovery procedure and `features/worker/usecases/inspect.py` supply first-parent, index, worktree and committed-range evidence. The pilot and worker integration fixtures exercise the release and blocked routes. |

The new formal documents carry their own supporting detail. No separate diagram, generated artifact or support file was created, removed or replaced.

## Pilot and review evidence

Wave 3 attempt 1 in this Unit's `tasks.md` records paired execution times, prior-diff reloads and output hashes for the same existing S/M/L Units in serial and wave runs. The two disjoint consumers produced identical bytes in each pair. Independent review of the low-effort pilot found zero defects in those outputs, and the orchestrator separately verified their reconciliation. Live invocation was observed on Codex. Claude Code and Antigravity were checked through their projections. The shared checkout could establish the union of edits but could not attribute a sibling-file edit to an individual writer.

The first-parent exercises use temporary Git histories, including a repaired earlier wave invalidating an existing later green. This Unit's Phase B work used Host-authorized combined-tree checks between waves and a single implementation commit. The code review envelope records 2,016 affected tests and 537 targeted tests passing on that implementation.

## Deferred work and source feedback

`PROP-execution-size-xl-screening` owns S/M/L/XL classification, decomposition screening, attach eligibility, late-XL holds and the third-wave reassessment. Its draft remains available to consume the recorded S/M/L results. This Unit has no linked open source feedback and no deferred acceptance criterion.

## Entrypoints

`devkit spec entrypoints derive` derived candidates from the task boundaries and eligible reconciliation targets. The following seven new document–path pairs provide reading starts in `packages/devkit-spec/src/devkit_spec/`.

| Document | New entrypoint relative to that package |
| --- | --- |
| `CAP-DLV-spec-bundles` | `features/worker/cli/wave.py` mounts the command interface. |
| `CAP-DLV-delivery-roles` | `bundles/spec/bundle/subagents/implementer.md.jinja` defines the leaf role. |
| `CAP-DLV-delivery-workflows`, `UC-drive-development-to-integration` | Each points to `bundles/spec/bundle/skills/spec-orchestrate/SKILL.md.jinja` for activity orchestration. |
| `DESIGN-spec-wave-execution` | `features/entrypoints/repositories/bundle.py` reads task and handoff records. `features/worker/usecases/check_wave.py` runs static admission. `bundles/spec/bundle/skills/spec-orchestrate/references/recovery.md` reconstructs the committed inputs. |

`CAP-HARN-command-mount` already points to `devkit_spec/cli.py`, where the spec group registers the wave group. `CAP-TRACE-code-entrypoints` already declares the entrypoints feature and its derivation command in `features/entrypoints/cli/commands.py`. Its existing reading starts cover the updated task reader. Tests remain verification evidence, and the package README and generated projections are discoverable from their owners. The capability and use case entrypoints lead to the public command or the procedure an actor runs. The glossary and the architecture, domain and operations files are outside the entrypoint-bearing document kinds.
