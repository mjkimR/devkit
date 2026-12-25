---
id: ADR-remove-execution-render-dimension
title: Remove the execution render dimension
summary: 'For bundle rendering, we remove execution.environment with its flags, config keys and receipt field and read an old receipt field as ignored, to stop maintaining two guidance variants no consumer renders, accepting one receipt rewrite per consumer and a permanent tolerated key.'
proposal: SPEC-host-only-delivery-model
supersedes: [ADR-configuration-language-and-rendering]
status: accepted
created_at: 2026-12-09
---

# [ADR-remove-execution-render-dimension] Remove the execution render dimension

## 1. Context & Problem Statement

Sync renders bundle templates for `local` or `cloud` through the reserved `execution.environment` input, selected by
`--cloud/--local`, the `[execution]` configuration keys and recorded in the receipt field `execution_environment`.
Only the spec bundle branches on it (15 branches in 9 files). Its reason, hiding MCP guidance from cloud agents,
ended with the MCP removal, and after `ADR-retire-host-less-topology` no delivery runs without a Host. No consumer
renders `cloud`: every committed receipt records `local`. The branches carry a recurring cost: 13 of 32 commits that
touched a branch region since 2026-10-21 edited both sides for changes unrelated to cloud, and one cloud test
assertion was rewritten five times in four days. The receipt reader is strict, so a removed key in a committed
receipt would fail every sync, including the sync that would repair it.

## 2. Decision Drivers

- Structural coherence: one guidance variant and no documented input without a render effect.
- Recurring cost: no dual-side edits of branches and cloud-parametrized tests.
- Reversibility: consumers' committed receipts must stay readable; re-adding an input stays a local change.
- Immediate cost: about 15 code files, 9 guidance files, test re-fixturing and about 10 documents.

## 3. Considered Options

- Keep the dimension: no change now; dual maintenance continues for a variant no consumer renders.
- Stop branching in the spec bundle and keep the selector, flags, keys and receipt field as a generic input: cheaper
  in code; leaves a documented dimension that changes no output (a no-op contract).
- Remove the dimension and keep writing a constant `"local"` receipt field: no consumer receipt churn; leaves a
  permanent dead field that every receipt still carries.
- Remove the dimension; the reader accepts and ignores the old field, the writer stops emitting it (selected).

## 4. Decision Outcome

Chosen: remove the dimension with a tolerant reader, because it is the only option that leaves no input, field or
rule describing a dimension that does not exist, and the one lasting artifact (one tolerated key in the reader) is
local and invisible to consumers.

- Bundle templates receive only the resolved `vars` mapping; `execution.environment` is no longer a reserved input. →
  `CAP-DIST-manifest-spec` "Markdown templates and bundle variables"
- Sync renders one variant; `--cloud`, `--local`, the `[execution]` configuration keys, the execution resolver and
  the `config show` `execution_environment` field are removed. → `CAP-DIST-sync-and-transactions` "Checkout-local
  configuration"
- The receipt writer no longer emits `execution_environment`, and the field leaves the local-render digest and the
  runtime-receipt guard. → `CAP-DIST-sync-and-transactions` receipt field list and "Personal rendering and evidence"
- The strict receipt reader accepts `execution_environment` with either old value and ignores it; it is the one
  tolerated legacy key. → `CAP-DIST-sync-and-transactions` receipt field list
- The generic template path (sandboxed Jinja, StrictUndefined, declared `vars`, variables digest and runtime-receipt
  guard) stays for bundle variables.

Supersedes in part `ADR-configuration-language-and-rendering`: "the independent explicit-root execution resolver in core"; the Execution-aware rendering clauses "Expose only `execution.environment` alongside `vars`", "The receipt stores the actual render environment" (including "There is no legacy reader, version dispatch or migration" for this field), the context clause "Context may read hash-validated canonical bytes without claiming a render mode" with "Personal evidence includes that render environment", the `--no-save` render-mode clause, "Cloud operational text provides only supported CLI paths" and "Installation guides distinguish cloud setup from optional local onboarding"; and the Confirmation item "tests cover both dimensions (execution environment and personal rendering)".

## 5. Consequences

- Positive: one guidance variant; the spec bundle's 9 templated files become plain Markdown; the cloud-parametrized
  tests go.
- Negative: each consumer's receipt changes once at its next pin bump; `devkit sync --locked` reports
  `RECEIPT_STALE` until the plain sync that a pin bump already needs is committed; personal render evidence is stale
  (`CONFIG_LOCAL_RENDER_STALE`) until that sync, and an `[execution]` table saved in `.devkit/config.local.toml` is
  refused like any unknown local key until the owner deletes it.
- Risk: a later strictness cleanup could drop the tolerated key and break consumers whose receipts still carry it;
  a test guards it.
- Follow-up: dropping the tolerance is a separate change, triggered when every consumer receipt has been rewritten;
  devkit tracks no consumer receipts, so the trigger is checked by hand.

## 6. Confirmation

An integration test reads a receipt carrying `execution_environment` (`local` and `cloud`) through sync, status and
context with no error; `rg -n 'execution\.environment|execution_environment' packages/*/src` matches only the
tolerant reader in `packages/devkit-dist/src/devkit_dist/features/project/repositories/receipt.py` and its tests
(rule tests under `src/` that use the field as a fixture are re-fixtured).
