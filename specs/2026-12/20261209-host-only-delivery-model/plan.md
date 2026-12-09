---
id: PLAN-host-only-delivery-model
spec: SPEC-host-only-delivery-model
---

# Technical Plan: `SPEC-host-only-delivery-model` Retire the Host-less pipeline topology

- Target Docs Blueprint: `PROP-host-only-delivery-model-target` (Living Spec targets for this plan and reconcile.md)

## 1. Constitution & Invariant Review

- `ARCH-04-delivery-strategy` and `ARCH-04-2-delivery-policy` §1 state the mode taxonomy as a MUST; the change is
  authorized by `ADR-retire-host-less-topology` (accepted, promoted at handoff), which supersedes
  `ADR-orchestration-workers` and `ADR-proposal-acceptance` in part.
- The strict receipt reader and the render dimension are fixed by `ADR-configuration-language-and-rendering`;
  `ADR-remove-execution-render-dimension` (accepted) supersedes its Execution-aware rendering clauses in part.
- `CAP-DLV-proposal-planning` rules **Approval is explicit and recorded** and **One writer of an acceptance** change
  their writer names and `[FIX]` text only; rule names, and so rule IDs, stay. The same holds for every rule draft in
  `PROP-host-only-delivery-model-target`.
- No other conflict. `ARCH-05-1-containers`, `ARCH-05-2-components` and `ARCH-07-deployment` carry no retired text and are not
  edited (a concurrent unit owns them).

## 2. Architecture Overview & Impact

| Component | Change | Requirement |
| --- | --- | --- |
| devkit-dist `features/distribution` (templates, inventory, local render, sync, status, commands, results, CLI selection) | Drop the `environment` render input, the `--cloud/--local` options and the status/sync environment reporting; templates render with `vars` only | AC-02, AC-04, AC-05 |
| devkit-dist `features/project` (receipt model and repository, local config, configuration use case) | The receipt model loses `execution_environment`; the reader accepts `local`/`cloud` and drops the value; `RUNTIME_TABLES` and the shared `FIELDS` lose `execution`; `ExecutionEnvironment` and `resolve_execution_environment` go | AC-01, AC-03, AC-04 |
| devkit-spec `features/delivery/usecases/native_plan_accept.py` | The approval digest drops `environment`; the stale message names source, base and configuration | AC-06 |
| devkit-spec `features/delivery/cli/proposals.py`, `features/proposals/usecases/accept.py`, `scaffold.py`, `base/errors.py` | `accept` without `--direct` is `SPEC_PROPOSAL_ACCEPT_REFUSED` with an `accept-plan` fix; the use case keeps its planning form for `accept-plan` | AC-07 |
| spec bundle | 9 branched `.jinja` files become plain Markdown with the local text; runner, Cloud Agent and Hub-invocation text removed; mode renamed; acceptance text names `accept-plan` | AC-05, AC-08, AC-10 |
| catalog playbooks | Drop "external runner" wording; the unattended boundary stays | AC-08 |
| Living Spec, guides, development docs | Edits listed in `PROP-host-only-delivery-model-target` | AC-08, AC-09 |

No new dependency, feature edge or package.

## 3. Component & Interface Design

- `render_template(data, variables, context) -> bytes`: the `environment` keyword goes; the Jinja context is
  `vars=<resolved variables>` only, so `{{ execution.environment }}` raises the existing undefined-input `BundleError`.
- Receipt reader: `execution_environment` is removed from the model; the reader admits the key in its optional set,
  validates the value is `"local"` or `"cloud"` (else `RECEIPT_INVALID`) and discards it. The writer never emits it.
- Local render evidence (`local-render.json`) and the runtime-receipt guard drop the environment from their digests.
- Test support `distsupport.bundle_text.BundleReader.raw/text(path, environment="local")`: the argument stays accepted
  and is ignored (spec Assumption 3).
- CLI `devkit spec proposal accept <slug> --by user|policy --direct --note <reason> [--check]`: without `--direct`
  the CLI raises `ProposalAcceptRefusedError` before reading state for writing; its `[FIX]` names
  `devkit spec proposal accept-plan <slug> --by <actor> --mode accept_only` for a proposal in review and
  `--direct --note <reason>` for a draft.

## 4. Storage & State Management

- Persisted format: `.devkit/installation.json` loses `execution_environment` on the next write. Owner:
  `CAP-DIST-sync-and-transactions` receipt field list. Each consumer receipt changes once at its next sync.
- `local-render.json` digests change value (no environment input); existing personal evidence is stale until the
  next sync, which already rewrites it.
- The `accept-plan` approval digest changes value; an approval report taken before the upgrade is reported stale
  and is retaken, as for any configuration change.

## 5. Error Handling & Edge Cases

- `execution_environment` with any value other than `local`/`cloud` stays `RECEIPT_INVALID`.
- `[execution]` in the local file: `CONFIG_LOCAL_KEY_FORBIDDEN`; in the shared file: `CONFIG_INVALID` (unknown
  top-level key).
- `--cloud`/`--local`: Click's unknown-option error, exit `2`.
- `accept` without `--direct`: `SPEC_PROPOSAL_ACCEPT_REFUSED` (`INPUT_ERROR`, exit `2`), nothing written.

## 6. Verification & Test Plan

- Per task: the `_Exit-Check:` commands in `TASKS-host-only-delivery-model`.
- AC-01: an integration test reads receipts with `execution_environment` `local` and `cloud` through sync, status
  and context, and asserts the rewritten receipt has no key.
- AC-02 to AC-04: integration tests in `packages/devkit-dist/tests/integration/features/distribution/` and
  `.../project/`; the generic template tests are re-fixtured with `vars`.
- AC-05, AC-08, AC-10: the `rg`/`git grep` commands in the criteria and `wc -w` on the managed workflows after
  `uv run devkit sync`, recorded in the final change report.
- AC-06, AC-07: `packages/devkit-spec/tests/integration/features/proposals/test_proposal_accept.py`, the native plan
  acceptance tests and `tests/e2e/features/delivery/test_plan_accept_cli.py`.
- AC-09: `uv run devkit rules check`, `uv run devkit docs list --strict`, `uv run devkit generated check`.
- Final: ruff, `just check`, `just test-affected` (with its `mode=full` fallback), `uv run devkit sync --check`.
- Review audits the reworded guidance once against invariants 1 and 2 of `ADR-retire-host-less-topology`.
