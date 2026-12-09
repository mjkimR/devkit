---
id: SPEC-host-only-delivery-model
title: Retire the Host-less pipeline topology
summary: Retire the Host-less pipeline (cloud-pr) topology from devkit guidance, architecture and code so every delivery assumes a Host, keeping the invariants that let a Host-in-the-cloud setup resume a run from committed records.
status: in-progress
created: 2026-12-09
related_capabilities: [CAP-DIST-sync-and-transactions, CAP-DIST-manifest-spec, CAP-DLV-proposal-acceptance, CAP-DLV-proposal-planning, CAP-DLV-delivery-workflows]
related_usecases: [UC-plan-and-hand-off-a-proposal, UC-drive-development-to-integration]
workflow: sdd-spec-feature
---

# [SPEC-host-only-delivery-model] Retire the Host-less pipeline topology

## 1. Problem Statement & Motivation

Handed off from proposal PROP-host-only-delivery-model on 2026-12-09.
- **Preserved Materials**: `docs/materials/2026-12/20261209-host-only-delivery-model`
- Target Docs Blueprint: `PROP-host-only-delivery-model-target` (Living Spec targets for this plan and reconcile.md)

devkit still describes a delivery without a Host: the `cloud-pr` mode, a Cloud Agent following the guidance headless
and an external runner owning stages and gates. Every current delivery has a Host (a local session, a remote session
on the owner's machine or a provider-hosted cloud session that behaves like a local one), and devkit no longer
supports autohub's headless runs, the only Host-less consumer. The Host-less text is restated three to eight times per
fact across about 47 files, unrelated changes keep rewriting it, and `ARCH-04-1-ecosystem-boundaries` asserts autohub
behavior that is false. The `execution.environment` render dimension (`--cloud/--local`, the `[execution]` keys, the
receipt field) serves only this topology: no consumer renders `cloud`, yet 13 of 32 recent commits that touched a
branch region edited both sides.

The decisions are `ADR-retire-host-less-topology` and `ADR-remove-execution-render-dimension`. The settled scope is
Phase 1 (documents and guidance, with the `ARCH-04-1-ecosystem-boundaries` correction), Phase 1b (full render
removal), Phase 2 (plain `accept` folded into `accept-plan`) and the mode rename `local-orchestrated` to
`orchestrated`.

## 2. User Stories

- **US-1**: As a developer agent, I want one delivery actor model (a Host with workers) so that guidance states each
  delivery fact once and unrelated changes stop rewriting Host-less text.
- **US-2**: As a consumer repository maintainer, I want an old receipt carrying `execution_environment` to keep
  working so that my next pin bump needs only the plain sync it already needs.
- **US-3**: As a Host, I want one Planning acceptance route (`accept-plan`) so that `accept` serves only direct
  acceptance and its repair.

## 3. Non-Goals

1. **Scope Excluded**: folding the workflow engine's `exception` and `merge` stages or the `class: runner` checks
   (Phase 4); the local Host declares `lint-ci-clean` and `merged` with `--given`.
2. **Scope Excluded**: trimming the `devkit shared` remote-adapter layer.
3. **Scope Excluded**: a reversibility fixture test of a scripted Host pausing and resuming; the invariants are audited
   once by review.
4. **Scope Excluded**: any autohub-side change, and `CAP-DLV-test-management` rule 14 with
   `test-management/references/execution.md` section 3 (consumer CI without a Host), which stay unchanged.
5. **Scope Excluded**: historical `specs/`, `docs/_archive/`, `docs/materials/`, `docs/proposals/` and release-only
   content; the "Planning runner" wording of `CAP-DLV-proposal-planning`; the deep-research cloud handoff.
6. **Scope Excluded**: dropping the tolerated `execution_environment` receipt key; that is a later change once every
   consumer receipt is rewritten.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] An old receipt field is read and ignored
- **Given** a project whose `.devkit/installation.json` carries `"execution_environment": "local"` or `"cloud"`
- **When** `devkit sync`, `devkit status` and `devkit get-context <bundle>` run
- **Then** each exits `0` without `RECEIPT_INVALID`, and the receipt `devkit sync` writes carries no
  `execution_environment` key

### [AC-02] The render flags are gone
- **Given** any devkit project
- **When** `devkit sync --cloud` or `devkit sync --local` runs
- **Then** it exits `2` with the command-line error "No such option" naming the flag, and writes nothing

### [AC-03] The `[execution]` configuration keys are gone
- **Given** `.devkit/config.local.toml` containing `[execution]`
- **When** a command reads the effective configuration (`devkit config show`)
- **Then** it fails with `CONFIG_LOCAL_KEY_FORBIDDEN` naming `execution`; the same table in `.devkit/config.toml`
  fails with `CONFIG_INVALID`

### [AC-04] `config show` and templates have no execution dimension
- **Given** a project with any configuration
- **When** `devkit config show --format json` runs, and a bundle template that references `execution.environment`
  is rendered
- **Then** the configuration object has no `execution_environment` field, and the template fails as an undefined
  input (templates receive only the resolved `vars` mapping)

### [AC-05] One guidance variant
- **Given** the spec bundle source
- **When** its files are listed and `rg -n 'execution\.environment|execution_environment' packages/*/src` runs
- **Then** the 9 formerly branched files are plain Markdown with the local text, and the only matches are the
  tolerant reader in `packages/devkit-dist/src/devkit_dist/features/project/repositories/receipt.py` (rule-test
  fixtures under `src/` excepted as `ADR-remove-execution-render-dimension` states)

### [AC-06] Plan acceptance no longer binds an environment
- **Given** a proposal in review whose `accept-plan` report was taken
- **When** `devkit spec proposal accept-plan` validates the approval
- **Then** its digest covers source, base and configuration only, and no "execution environment changed" message
  exists

### [AC-07] `accept` keeps only its `--direct` forms
- **Given** a proposal in review (or a draft)
- **When** `devkit spec proposal accept <slug> --by user` runs without `--direct`
- **Then** it exits `2` with `SPEC_PROPOSAL_ACCEPT_REFUSED`, writes nothing, and for a proposal in review its `[FIX]`
  names `devkit spec proposal accept-plan`; `accept --direct` (direct acceptance and repair) and `accept-plan` behave
  as before

### [AC-08] Guidance assumes a Host and names the renamed mode
- **Given** the repository after `devkit sync`
- **When** `git grep -n -i 'local-orchestrated' -- . ':!specs' ':!docs/proposals' ':!docs/_archive' ':!docs/materials' ':!.devkit/managed'`
  and a search for `cloud-pr`, "Cloud Agent" and "Runner notes" in the bundle sources and managed copies run
- **Then** no match remains outside release-only content, the excluded paths and the context and supersession
  clauses of `ADR-retire-host-less-topology` and the ADRs it supersedes, which quote the retired names; the workflows keep one sentence
  that the executor declares `lint-ci-clean` and `merged` with `--given`, and every unattended playbook run still
  stops at the decision round with nothing applied

### [AC-09] Architecture and Living Spec state one actor model
- **Given** the Living Spec after reconciliation
- **When** `devkit rules check` and `devkit docs list --strict` run
- **Then** both pass, `ARCH-04-delivery-strategy` and `ARCH-04-2-delivery-policy` name only `direct` and
  `orchestrated`, and no row of `ARCH-04-1-ecosystem-boundaries` names autohub as a delivery actor

### [AC-10] Measured guidance load
- **Given** the baseline word counts in `docs/materials/2026-12/20261209-host-only-delivery-model/20261209-host-only-delivery-model-evidence.md`
  section 7 (`sdd-spec-feature.md` 1,405 and `sdd-session-feature.md` 1,156 words)
- **When** `wc -w` runs on the same managed workflow files after sync
- **Then** both counts are lower, and the final change report records the before and after values

## 5. Assumptions

1. The receipt tolerance accepts only the old values `local` and `cloud`; any other value stays `RECEIPT_INVALID`,
   so the strict reader keeps its typo guard.
2. `devkit sync` stays the repair path for a receipt that differs only by the dropped field: `--locked` reports
   `RECEIPT_STALE` until the plain sync is committed, as `ADR-remove-execution-render-dimension` accepts.
3. Test support keeps accepting the former `environment` argument of the bundle reader and ignores it, so test files
   of packages outside this unit's scope keep running; those tests can drop the argument later.
4. The `.jinja` files that never branched (for example `skills/spec/references/backlog.md.jinja`) keep their suffix;
   only the 9 branched files become plain Markdown.
