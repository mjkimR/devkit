---
id: PADR-scoped-evidence-sources
title: Evidence sources scoped by capability
summary: For evidence sources irrelevant to a report, we let a source declare the capabilities its tests name and run it only when the selection holds one of them, to skip unneeded toolchains soundly, accepting a scope list kept beside the suite.
proposal: PROP-external-evidence-source-scoping
supersedes: [ADR-external-evidence-sources]
status: draft
created_at: 2026-12-07
---

# [PADR-scoped-evidence-sources] Evidence sources scoped by capability

## 1. Context & Problem Statement

`devkit docs evidence` and `devkit docs show` run every declared evidence source after the pytest collection,
whatever the selection (`CAP-DOCS-contract-evidence` section 3.7, `ADR-external-evidence-sources` clause 2). In this
repository the only source, `viewer`, writes keys of one capability (all 32 declared tags name
`CAP-VIEW-repository-viewer` rules), yet `devkit docs evidence --area documents` or
`devkit docs show CAP-DOCS-contract-evidence#evidence-report` also needs Node and the frontend dependencies and pays the
Vitest collection. Skipping a source is only sound when devkit knows the source cannot hold evidence for the selected
rules; today nothing states which rules a source may name.

## 2. Decision Drivers

- A report never runs a toolchain that cannot change any selected rule.
- Skipping stays sound: a skipped source can hold no evidence for a selected rule.
- The scope is validated by the shared resolution, so a typo or a renamed capability fails loudly.
- No change for a project that declares no scope (`ADR-external-evidence-sources` stays the default).

## 3. Considered Options

| Option | Soundness | Cost |
| --- | --- | --- |
| A. Optional `capabilities` (capability IDs) per source; run a scoped source only when the selection holds one of them; a key outside the scope never counts and is reported (selected) | Enforced: an out-of-scope key never counts | One list per source, updated when its tests name a new capability |
| B. Optional `areas` matched against capability `area` | Area is free text with no registry; a typo scopes to nothing silently | Coarser, less upkeep |
| C. Optional `namespaces` | Only fits a package-per-suite monorepo; useless for this repository's global capabilities | Least upkeep where it fits |
| D. A `--source NAME` option that names the sources to run | The report's statuses depend on the caller's choice | Every caller must know the sources |
| E. Keep running every source | Sound | Every report needs every toolchain |

## 4. Decision Outcome

Chosen option: A, because only it skips a source on the selection alone (toolchain driver) while an out-of-scope key
never counts and is reported, so a skip can never hide evidence (soundness driver), and its entries resolve like any
capability ID (validation driver). An entry without `capabilities` runs as today (compatibility driver).

Supersedes in part `ADR-external-evidence-sources`: decisions 1 and 2, so a source may declare the capabilities its tests name and runs only when the selection holds one of them.

1. A `[[tool.docs.evidence.sources]]` entry can add `capabilities`, a non-empty array of capability IDs; each resolves
   through the shared resolution to one capability document, an alias counting as its canonical ID, and a malformed
   or unresolved value is `DOCS_CONFIG_INVALID` before any collection runs.
   → CAP-DOCS-contract-evidence (planned) rule "Evidence sources with scope" (MAY, MUST).
2. After the pytest collection, `devkit docs evidence` runs only the sources without `capabilities` and those whose
   `capabilities` hold a capability of its selection after `--area`; `devkit docs show` uses the capabilities of its
   rule arguments. `--uncovered` and `--status` need statuses, so they never narrow the routing.
   → CAP-DOCS-contract-evidence (planned) rule "Scoped source run" (MUST).
3. A key a scoped source writes whose canonical rule belongs to a capability outside its `capabilities` never counts
   for any rule and is reported as an invalid key is (today inside `EVIDENCE_SOURCE_FAILED`), labelled
   `EVIDENCE_SOURCE_OUT_OF_SCOPE`; the invariant that it never counts holds whatever level invalid keys get under the
   opt-in contract evidence decision of `PROP-opt-in-contract-evidence`.
   → CAP-DOCS-contract-evidence (planned) rule "Source scope enforcement" (MUST).
4. The pytest collection keeps no scope: it always runs, as `ADR-collected-rule-evidence` decides.
5. This repository scopes the `viewer` source to `CAP-VIEW-repository-viewer`.

## 5. Consequences

- Good: a report or lookup outside the viewer's capability runs no Node, in a host without the frontend dependencies
  included.
- Good: the scope check turns a tag of another capability into a visible report (a failure while invalid keys fail),
  so the list cannot drift silently.
- Bad: a source whose tests start naming another capability needs its `capabilities` extended in the same change.
- Bad: `devkit docs evidence` without arguments still selects every capability and runs every source.
- Follow-up: if a monorepo maintains long `capabilities` lists per package, weigh a namespace shorthand (option C).

## 6. Confirmation

The restating rules named in Decision Outcome; integration tests of the evidence feature with a fake scoped source
skipped for an unrelated selection, run for a related one and an out-of-scope key that never counts.
