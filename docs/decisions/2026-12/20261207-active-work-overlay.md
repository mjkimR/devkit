---
id: ADR-active-work-overlay
title: Computed active-work overlay through a devkit.docs.active_work extension point
summary: For visibility of which proposal or spec changes a Living Spec document, we compute a document-level overlay on demand through a devkit.docs.active_work entry point devkit-spec implements from declared targets on activity branches, to drop work-ID coupling, accepting Git reads per lookup.
proposal: SPEC-active-work-cli-overlay
supersedes: [ADR-rule-show]
status: accepted
created_at: 2026-12-07
---

# [ADR-active-work-overlay] Computed active-work overlay through a devkit.docs.active_work extension point

Superseded in part by `ADR-paired-development-installation`: the distribution registering the active-work provider only.

Superseded in part by `ADR-area-rollup`: clause 5, which computes active work only in `show` and `list --active-work`; `area --active-work` computes it too.

## 1. Context & Problem Statement

The only record of which proposal or spec is changing a capability rule is the work ID inside its
`[planned: <PROP or SPEC ID>]` marker in the shared capability file. Concurrent Planning on one area edits the same
files, handoff rewrites the IDs, and `SPEC-decouple-planned-rule-markers` can drop the work ID only once the same
fact is available another way. That fact lives where `main` cannot see it: a `reviewing` proposal's
`target-docs.md` exists on its `plan-<slug>` branch and an open spec unit only on its `dev-<slug>` branch.

`devkit-docs` owns the lookup commands but knows no delivery process (`ARCH-04-1-ecosystem-boundaries`); devkit-spec
knows the branches and the work layout and already observes declared scopes across activity refs for
`devkit spec scope collect` (`CAP-COLL-work-scope-registry`). A rule ID cannot carry the link: a proposal cannot cite
a rule that does not exist yet (`RULE-document-reference`), and broad `boundaries.owns` prefixes such as
`docs/capabilities/` name every capability.

## 2. Decision Drivers

- No dependency or import from devkit-docs on devkit-spec (`ARCH-05-2-components`).
- Precision: an item names only documents the work declares it changes.
- Bounded default output and cost: commands that do not ask for active work pay nothing.
- Warn, never fail: a broken provider or an unreadable branch never blocks a lookup.
- Nothing generated is stored in `docs/` and no lookup writes a file or a Git ref.

## 3. Considered Options

| Option | Fit |
| --- | --- |
| A. New entry-point group `devkit.docs.active_work`, contract in `devkit_docs.features.documents`, devkit-spec provider in its `scope` feature (selected) | Carries a typed 1:N list; `list` and `show` (evidence feature, which depends on documents) both consume it; the provider reuses the scope inventory, unit identification and declaration parsing with no new feature edge |
| B. Reuse `devkit.docs.status_overlay` with an `active_work` text field | No new group, but values are text only (a list encoded in a string), `show` never loads it and every `list` call pays the branch reads |
| C. devkit-docs fallback from base incoming references of non-terminal proposals and specs | No provider needed, but it sees no Planning or Development branch, and proposals reference 6 to 19 Living Spec documents each for context against 1 to 8 explicit document files (`docs/materials/2026-12/20261207-active-work-cli-overlay/discovery-evidence.md`); it also makes devkit-docs read work statuses |
| D. Keep work IDs in markers only | No new code; keeps the coupling the milestone removes |

Matching inputs: declared targets (`target-docs.md`, `reconcile.md`) and exact document files in a proposal's
`boundaries.owns` were selected; body references and directory prefixes were rejected for the false matches above.
Sources: the current checkout and local `plan-*`/`dev-*` branches were selected; remote-tracking refs were rejected
because a stale fetched ref keeps reporting rejected or finished work until pruned.

## 4. Decision Outcome

Chosen: A, without the fallback of C.

1. devkit-docs defines the entry-point group `devkit.docs.active_work`; a provider returns work items (`id`, `kind`,
   `status`, `ref`, and `paths` each with its `via`) and skipped sources. →
   `CAP-DOCS-document-lookup#active-work-providers` (MUST).
2. Items attach to documents by exact indexed path only, 1:N, so directories and rule fragments match nothing. →
   `CAP-DOCS-document-lookup#document-level-matching` (MUST).
3. Without a provider the overlay is empty; devkit-docs reads no work status, branch or work layout. →
   `CAP-DOCS-document-lookup#no-overlay-without-a-provider` (MUST).
4. A failing provider is left out with `DOCS_OVERLAY_FAILED`; skipped sources add one `DOCS_ACTIVE_WORK_PARTIAL`
   notice; neither changes the exit code beyond a warning. → `CAP-DOCS-document-lookup#provider-failure-isolation` and
   `CAP-DOCS-document-lookup#skipped-sources-reported` (MUST).
5. Active work is read-only and computed only by `show` and `list --active-work`. →
   `CAP-DOCS-document-lookup#active-work-is-read-only` and `CAP-DOCS-document-lookup#list-opt-in` (MUST).
6. `devkit docs show` accepts Living Spec document IDs beside rule IDs, collects evidence only for rule arguments, and
   reports the active work of each named document and of each rule's capability, independent of the rule's marker. →
   `CAP-DOCS-contract-evidence#rule-arguments-only`, `CAP-DOCS-contract-evidence#one-collection-per-call`,
   `CAP-DOCS-contract-evidence#document-lookup`, `CAP-DOCS-contract-evidence#active-work-of-a-rules-capability` and
   `CAP-DOCS-contract-evidence#active-work-beside-markers` (MUST).
7. devkit-spec's provider reads every unit of the current checkout and the committed tips of local `plan-*` and
   `dev-*` branches, never fetching, reading remote-tracking refs or reading another worktree's uncommitted files. →
   `CAP-DLV-proposal-planning#active-work-sources` (MUST).
8. A `reviewing` or `accepted` proposal contributes its `target-docs.md` targets and the exact `docs/` files of its
   `boundaries.owns` (a file under both counts as a target); an open spec unit contributes its `reconcile.md`
   targets, else its `target-docs.md` targets. →
   `CAP-DLV-proposal-planning#active-proposals` and `CAP-DLV-spec-bundles#active-spec-units` (MUST).
9. Each work ID is reported once, read from the slug's activity first (the current checkout on that activity
   branch, then the local `dev-<slug>`, then the local `plan-<slug>`) and from the current checkout last, because the
   base keeps a proposal under Planning as `draft`; a proposal gives way to any spec of its slug, so a leftover
   branch never revives handed-off work. → `CAP-DLV-proposal-planning#one-item-per-work` (MUST).
10. Discovery stops after 5 seconds and reports only branches it did not or could not read, or whose slug names
    several units; a branch without a unit and a workspace outside Git add no skipped source. →
    `CAP-DLV-proposal-planning#bounded-discovery` (MUST).

Supersedes in part `ADR-rule-show`: clause 1 (every argument a rule ID, a capability or other document ID refused with `ARGUMENT_INVALID`) and the one-collection-per-call sentence of clause 2.

## 5. Consequences

- Positive: active work is visible per document on `main` without editing shared capability files, which lets
  `SPEC-decouple-planned-rule-markers` drop work IDs from markers.
- Positive: the default `list`, `resolve`, `refs` and `search` paths are unchanged in output and cost.
- Negative: a `show` or `list --active-work` call reads Git objects of every activity ref; the time budget bounds it
  and reports skipped sources.
- Negative: `show` pays the discovery cost on every call, a document-only call included; the 5-second budget bounds
  it.
- Risk: work running in another clone is not visible (no remote-tracking refs are read), and uncommitted Planning
  edits appear only once committed.
- Follow-up: when `SPEC-decouple-planned-rule-markers` removes the work ID from markers, the overlay becomes the only
  source of the link; no change here is needed.

## 6. Confirmation

`CAP-DOCS-document-lookup` section 3.7, `CAP-DOCS-contract-evidence#rule-arguments-only`,
`CAP-DOCS-contract-evidence#one-collection-per-call`, `CAP-DOCS-contract-evidence#document-lookup`,
`CAP-DOCS-contract-evidence#active-work-of-a-rules-capability`, `CAP-DOCS-contract-evidence#active-work-beside-markers`,
`CAP-DLV-proposal-planning#active-work-sources`, `CAP-DLV-proposal-planning#active-proposals`,
`CAP-DLV-proposal-planning#one-item-per-work`, `CAP-DLV-proposal-planning#bounded-discovery` and
`CAP-DLV-spec-bundles#active-spec-units`, verified by their contract tests; `RULE-architecture` over
`.devkit/architecture.toml` for the absence of a devkit-docs to devkit-spec import.
