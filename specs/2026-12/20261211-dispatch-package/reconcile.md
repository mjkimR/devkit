---
reconcile_id: REC-dispatch-package
status: resolved
targets:
  - file: docs/capabilities/delivery/CAP-DLV-codex-dispatch.md
    resolution: modified
  - file: docs/capabilities/distribution/CAP-DIST-essential-bundle.md
    resolution: modified
  - file: docs/architecture/ARCH-05-1-containers.md
    resolution: modified
  - file: docs/architecture/ARCH-05-2-components.md
    resolution: modified
  - file: docs/architecture/ARCH-05-3-command-plugins.md
    resolution: modified
  - file: docs/architecture/ARCH-07-deployment.md
    resolution: modified
  - file: docs/architecture/ARCH-08-1-agent-output.md
    resolution: modified
  - file: docs/decisions/2026-12/20261211-global-tool-dispatch-invocation.md
    resolution: modified
  - file: docs/decisions/2026-12/20261211-dist-global-scope-root.md
    resolution: modified
  - file: docs/development/reference/dispatch.md
    resolution: modified
  - file: docs/development/reference/README.md
    resolution: modified
formal_docs:
  design: "none: the codex feature's state directory, lock and fingerprint formats are a datasheet in docs/development/reference/dispatch.md as target-docs.md section 3 plans; searched docs/designs for codex, dispatch, uv tool and essential: only DESIGN-adaptive-extension-schema names the essential bundle as the subagents' source, which this change leaves unchanged"
  domain: "none: no domain term or entity changes; searched docs/domain and docs/steering/glossary.md for codex, dispatch and global tool, and the existing Projections and bundle terms cover the orchestrate-codex bundle"
  operations: "none: no operational procedure of this repository changes; the agentkit cutover is a user checklist outside devkit (plan.md section 7), and OPS-distribution-sync and OPS-host-hook-dispatch-routing describe sync and host hooks, which this change does not touch"
---

# Reconcile: `SPEC-dispatch-package`

## Targets

- `CAP-DLV-codex-dispatch` (new, `status: active`): rule drafts 1-19 of `target-docs.md` written as current rules 1
  and 3-20, plus one Development addition, rule 2 **Extra writable roots**, which states AC-02 (the drafts listed
  `--add-dir` only in the interfaces). Review additions that match the implementation: rule 6 also refuses a cache
  without a models list and runs a concrete slug without a cache (AC-06); rule 8 holds the lock exactly as long as its
  devkit process lives and stops the Codex session on `SIGTERM` or `SIGHUP` first (review-01 #3, review-02 #1-#3); rule 12 names `error` and
  `turn.failed` as the failing events and keeps a failed command item inside a completed turn from failing the run
  (review-01 #1). The interface table lists every code, `CODEX_STATE_INVALID` included, the run, status and
  fingerprint fields, the environment overrides and the bundle keys. Sources: `features/codex/cli/app.py`,
  `usecases/run.py`, `services/{arguments,models_cache,stream}.py`, `repositories/{process,state,fingerprint,
  models_cache,raw_log}.py`, `models/{errors,run,status}.py`, the `orchestrate-codex` `SKILL.md`.
- `docs/development/reference/dispatch.md` (new) and its `README.md` row: options, the Codex command line, the text
  sentinels and JSON fields, the code table with fixes, the quota and authentication wording, the state directory
  layout and lock lifetime, the status order, the alias tie-break and the fingerprint inputs (review-01 #7, #14, #15).
- `ARCH-05-1-containers`: `PkgDispatch` container and edges, section 2.7 `devkit-dispatch`; the content packages
  section renumbered to 2.8 (no document cites the old number outside historical materials).
- `ARCH-05-2-components` (added by review-01 #19; `target-docs.md` section 4 records the additions): the application package list, the component diagram edge and the
  module table row for `devkit_dispatch.features.codex`.
- `ARCH-05-3-command-plugins` §2: the global-tool sentence the target draft gives.
- `ARCH-07-deployment`: the `tool` closure form; the essential-root sentence (only `tool` names `devkit-essential` as
  a root, review-01 #6); a paragraph on the `codex` command and the never auto-selected `orchestrate-codex` bundle.
- `ARCH-08-1-agent-output` §3 (added by review-01 #14): the Codex final message after `[CODEX_FINAL_MESSAGE: - lines=<n>]`
  joins the listed free-text exceptions.
- `CAP-DIST-essential-bundle` (added by review-01 #6): the stale "project only / proposes" scope exclusion replaced
  by an Out-of-Scope pointer to `CAP-DIST-global-scope`, and rule 16 **Global eligibility of the essential assets**
  (AC-16, D11), which `target-docs.md` had left outside the Living Spec.
- `ADR-global-tool-dispatch-invocation`: reference repair only; "CAP-DLV-codex-dispatch (planned)" became
  `CAP-DLV-codex-dispatch#global-tool-invocation` and `CAP-DLV-codex-dispatch#no-project-bound-suggestions`. No
  decision text changed.
- `ADR-dist-global-scope-root`: Host-granted reference repair only (T-03 scope extension); the draft citations
  ("`CAP-DIST-global-scope` (planned)", the **Receipt path base** edit, the **Global scope reuse** draft) became the
  written `CAP-DIST-global-scope`, `CAP-DIST-sync-and-transactions` and `ARCH-05-4-distribution-components` IDs. No
  decision text changed.
- Review additions after reconcile-check-01: rule 6 states the concrete-slug refusals (unlisted slug, unreadable
  cache) and rule 11 covers the `fingerprint` command, while rule 12 gives a run failure precedence over
  `CODEX_GIT_FAILED`. After reconcile-check-02, rule 11 also states the pre-session `CODEX_GIT_FAILED` refusal of
  `run` and `resume` when the Git work-tree check fails, and rule 6 matches a concrete slug against any cache entry; after reconcile-check-03, rule 6 also refuses an alias
  whose family a readable cache does not list.

## Unaffected

- `CAP-DIST-context-and-playbooks`, `CAP-DIST-content-packages`, `CAP-DIST-manifest-spec`, `CAP-DIST-global-scope`:
  the bundle uses the existing keys and global eligibility unchanged; `devkit codex` fixes name no devkit command
  (`packages/devkit/tests/integration/package/test_agent_output_contract.py` now scans `devkit_dispatch`). The
  generic `uv tool install ... --with <content package requirement>` forms in `CAP-DIST-content-packages` and the
  distribution reference stay true.
- `CAP-DLV-delivery-roles`, `CAP-DLV-delivery-workflows`, `CAP-DLV-human-interaction`, `CAP-WT-task-worktrees`,
  `CAP-DLV-project-policy`, `ARCH-05-4-distribution-components`, `ARCH-04-1-ecosystem-boundaries`,
  `ARCH-04-2-delivery-policy`: no SDD, projection or delivery contract changed, as `target-docs.md` section 1 and 2
  reason; the Codex run is the session's one `direct`-mode Host.
- `CAP-CLI-agent-cli-toolkit`, `CAP-ADV-agent-advisory-protocol`: the plugin uses the boundary and codes unchanged.
- Planned direction: the targets hold no `[planned]` rule or `status: planned` frontmatter; the new capability is
  written `active`.

## Deferred work and source feedback

- `FB-global-scope-adr-follow-up`: this unit performed item 1 (the `ADR-dist-global-scope-root` reference repair
  above); the feedback file lies outside this unit's write scope, so the Host records that item 1 is done. Item 2 (the
  user-global advisory exception to `ADR-keep-uv-run-as-the-agent-facing-devkit-invocation`) stays open.
- `FB-dispatch-adr-global-advisory-exception` (new, open): `ADR-global-tool-dispatch-invocation` does not record the
  bare `devkit ... --global` advisory exception of `CAP-DIST-global-scope#global-advisory-commands`, and its sentences
  "every other agent-facing devkit invocation keeps `uv run devkit`" and "The replaced clause continues to hold ..."
  read against that rule. The conflict existed at the accepted handoff; this unit may only repair references in the
  ADR, so the feedback carries the decision-text change beside `FB-global-scope-adr-follow-up` item 2.
- The post-landing agentkit cutover (`plan.md` section 7) is a user checklist outside devkit workers (non-goal 4).
