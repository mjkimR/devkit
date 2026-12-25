---
id: ADR-essential-delegation-package
title: Generic delegation assets in a devkit-essential package
summary: For generic delegation subagents and the orchestration stance, we move them from the docs bundle into an auto-selected bundle of a zero-dependency devkit-essential wheel, accepting a role-key and override-path migration.
proposal: SPEC-essential-package
supersedes: [ADR-generic-subagents-in-docs-bundle, ADR-orchestration-stance-as-docs-skill, ADR-brief-only-moonshot-subagent, ADR-maintenance-sweep, ADR-adaptive-dev-distribution]
status: accepted
created_at: 2026-12-11
---

# [ADR-essential-delegation-package] Generic delegation assets in a devkit-essential package

Superseded in part by `ADR-orchestrate-fewer-limits`: the clause "An absent generic subagent still stops that delegation with a report; no consumer falls back to a host's general subagent" for `orchestrate` and the product review it coordinates only.

## 1. Context & Problem Statement

`ADR-generic-subagents-in-docs-bundle` placed `role-worker`, `scout`, `reviewer` and `implementer` in the `docs`
bundle, rejecting "a new development bundle or package" because no package was to be added and every development
installation has devkit-docs; `ADR-brief-only-moonshot-subagent` put `moonshot` there for the same reason, and
`ADR-orchestration-stance-as-docs-skill` made the stance an auto-invoked `docs:core` skill. Since then, content-only
catalog skills and plain repositories need the generic subagents without the document rules and the `pytest11`
plugin devkit-docs brings, and a planned user-global scope (`SPEC-dist-global-scope`) needs delegation assets that
carry no workspace-bound document rules. The setup-scripts `orchestrate` skill restates the same stance outside the
toolkit's tests.

## 2. Decision Drivers

- Generic delegation usable without the document rules; every current devkit-docs consumer keeps it with no manual
  change.
- No always-loaded text for delegation, and no `AGENTS.md` line that every child also reads.
- One source of the orchestration stance.
- The distribution layer carries no development assets (kept from `ADR-generic-subagents-in-docs-bundle`).

## 3. Considered Options

- **Keep the assets in the `docs` bundle**: no migration, but lightweight consumers keep installing the document
  rules and the contract plugin to delegate.
- **Move them into the `devkit` bundle of devkit-dist**: no new package, but the distribution layer gains development
  assets, against a kept driver.
- **A zero-dependency devkit-essential wheel with an auto-selected `essential` bundle that devkit-docs depends on
  (selected)**: one more workspace package and a role-key migration.

## 4. Decision Outcome

The choice is a devkit-essential wheel, because a content-only wheel installs beside devkit-dist alone, and the
devkit-docs dependency keeps every current installation equipped.

- The `essential` bundle is auto-selected with default preset `subagents`: the five generic subagents and the
  orchestration stance as an unprojected managed document, adding no skill projection, guidance line or context load.
  → `CAP-DIST-essential-bundle#subagents-preset` (MUST)
- The opt-in `skills` preset carries the user-invoked `orchestrate`, `decision-brief`, `code-sweep`, `review-triage`
  and `polish-skill` skills. → `CAP-DIST-essential-bundle#skills-preset` (MUST)
- devkit-docs and devkit-catalog depend on devkit-essential with an exact pin, so essential is installed with every
  docs, spec, adaptive or catalog installation and `role-worker` is present beside the catalog skills that delegate to
  it; the `docs` bundle keeps the `doc-writer` role file. → `CAP-DOCS-docs-bundle`, `CAP-DIST-content-packages`
- An absent generic subagent still stops that delegation with a report; no consumer falls back to a host's general
  subagent. → `CAP-DIST-agent-projections`, `CAP-DIST-essential-bundle#missing-generic-subagent-in-orchestrate`
- Spec and adaptive-dev workflows read the stance at `.devkit/managed/essential/orchestration.md`.
  → `CAP-HARN-agent-guidance`
- Role keys move from `docs:<subagent>` to `essential:<subagent>` and host-setting overrides from
  `.devkit/overrides/docs/subagents/` to `.devkit/overrides/essential/subagents/`, with no alias.
  → `CAP-DIST-agent-projections`

Supersedes in part `ADR-generic-subagents-in-docs-bundle`: the clause that the `docs` bundle's `core` preset ships the
generic subagents and the rejection of a new package; its role-file overlay, fixed limits and the `devkit` bundle's
exclusion of subagents remain.

Supersedes in part `ADR-orchestration-stance-as-docs-skill`: the model-invocable `orchestration` skill in `docs:core`
and the clause that the skill is not named `orchestrate` to avoid the owner's personal `/orchestrate` skill; the stance
wording and the nested-agent scope remain, now in the stance document and the `orchestrate` skill. Its reach driver
(every devkit-docs installation finds the stance) is given up: the stance is a managed document only and
`orchestrate` is user-invoked, so a repository without `essential:skills` has no model-invocable stance.

Supersedes in part `ADR-maintenance-sweep`: the clauses that the `maintenance` bundle ships one `sweep` playbook and
that a confirmed `spec` intake offer loads it; the sweep becomes the user-invoked `code-sweep` skill of
`essential:skills`, the `maintenance` bundle and the `maintenance/sweep` playbook ID are removed, and its checklist,
verified-finding, priority and decision-round clauses remain. Its routing clause is replaced: the skill carries only
its checklists and exit conditions, applies nothing and prescribes no application procedure, neither direct
application nor routing through a development workflow; the caller decides how agreed findings are applied.

Supersedes in part `ADR-brief-only-moonshot-subagent`: the placement of `moonshot` in the `docs` bundle; its isolation
and brief-only contract remain.

Supersedes in part `ADR-adaptive-dev-distribution`: the driver that the catalog stays dependency-free and a snapshot
source, and the rejection of a catalog requirement, as far as they concern `devkit-essential`; the catalog stays
content-only and gains no requirement on `devkit-adaptive`, and its other clauses remain. That driver recorded that no
package then existed worth depending on, not a requirement to enforce; a pin on devkit-essential keeps `role-worker`
beside the catalog skills that delegate to it with no fallback, and the catalog stops being a bundle source snapshot
input, which no current project uses.

## 5. Consequences

- A project that set `[subagents.roles."docs:<subagent>"]` fails `devkit sync` until it renames the key; an override
  under `.devkit/overrides/docs/subagents/` becomes an orphan until moved. Release notes name both mappings.
- No project receives a model-invocable orchestration skill by default; the user invokes `orchestrate` from
  `essential:skills`, and spec and adaptive workflows read the managed stance.
- A project with `essential = false`, or a selection naming only `skills`, has no generic subagents; its delegations
  stop with a report.
- The catalog is no longer a bundle source snapshot input: snapshot creation refuses a provider with runtime
  dependencies.
- Until the setup-scripts symlinks of `orchestrate`, `decision-brief`, `code-sweep`, `review-triage` and
  `polish-skill` are removed (the `SPEC-dispatch-package` cutover), a project MUST NOT be told to select
  `essential:skills`: a same-name user-global skill could shadow the project copy. Release notes state this order.
- The `maintenance` bundle is removed with no alias, stub, notice or compatibility handling; devkit is its only user,
  and a selection left behind fails `devkit sync` with the existing selection fix.

## 6. Confirmation

- `packages/devkit-essential/tests/integration/bundles/essential/` and the one-sync upgrade test.
- The restating IDs of Decision Outcome, checked by `devkit rules check`.
