---
reconcile_id: REC-knowledge-evidence-applicability
status: resolved
targets:
  - file: docs/behavior/capabilities/documents/CAP-DOCS-docs-bundle.md
    resolution: modified
formal_docs:
  design: "none: The Knowledge template still uses the same five evidence cells and the inventory still records the same three columns."
  domain: "none: The writing guidance keeps one home per sense and changes no identity or lifecycle."
  operations: "none: Passage gaps and incomplete requests still follow the existing report and unsaved candidate routes."
---

# Knowledge evidence and applicability

## Contract comparison

At 908baaa7f, the installed template and `knowledge-writing` step 3 implement
`CAP-DOCS-docs-bundle#effectiveness-claims`. The author separates a clause or successful procedure
from a benefit, gives the tested alternative or its absence and preserves costs, contrary results and
unmeasured outcomes. The same reading applies to local and published evidence under
`ADR-knowledge-evidence-scope` §4.

The installed `knowledge-usage` steps 6 and 7 implement `CAP-DOCS-docs-bundle#transfer-to-the-task`.
The response connects the observation to the available alternative and leaves fit open without a goal.
The example keeps delegation fixed while comparing assignment sizes. The decision owner keeps adoption.
Existing reads grant no permission to curate or run a trial. Both active rules match the blueprint.
The target contained no planned rule to retire. `UC-adopt-in-an-existing-repository` keeps the same setup.

## Evidence and ownership

- The Planning comparison at 47c64342e described a result check with no prompt for the alternative
  relevant to the recommendation. The installed instructions now ask for both the tested alternative
  and the one available locally. The distribution test checks the text in a docs-only installation.
  Scenario review checks meaning. Neither measures reader reliability.
- The template has five cells before and after. `CAP-DOCS-document-model#evidence-coverage` still covers
  the row. `CAP-DOCS-documentation-ownership#knowledge-senses` still covers identity. Missing support and
  conflict handling in writing steps 3 and 4 preserve `CAP-DOCS-docs-bundle#incomplete-curation` and
  `CAP-DOCS-docs-bundle#curation-decisions`. No storage, operational diagnostic or recovery step changes.
- The source and installed wheel checks cover three reviewed checksums in `context_spans.tsv`.
  The model still routes trial and delegated trial actions through the reference read. Assessing a
  passage adds no new read or transition to `INV-development-context-verification`. The maintainer
  docstring in `context_sources.py` follows `CAP-DOCS-invariant-models#inputs` and
  `DESIGN-invariant-model-record`. It changes no executable statement, model input or checker behavior.
  No architecture, new feature edge, model record or other formal document changes.
