# Planning evidence (head a96220112, base 6c65d74b5)

Facts rechecked at the Planning head for `PROP-rule-status-lookup`.

## Prerequisites

- `SPEC-contract-test-marker` is integrated at the base (`6c65d74b5 chore(merge): integrate dev-contract-test-marker`).
  It delivered `CAP-DOCS-contract-evidence`, `ADR-contract-marker-plugin`, `ADR-collected-rule-evidence`, the
  `evidence` feature of `devkit_docs` and `devkit docs evidence`; Q3' was settled there (one `pytest --collect-only
  --contract-index` run per command).
- `PROP-planned-rule-markers` is `accepted` with no `dev-planned-rule-markers` branch (`git branch -a --list
  'dev-planned-rule-markers' '*/dev-planned-rule-markers'` is empty). Its `PADR-rule-markers` decision 6 adds
  `marker` (`planned`, `partial` or null) and `work` (the marker's ID as written or null) to the index's rule record;
  this proposal reads those two fields. It already lists `PROP-planned-rule-markers` in `depends_on`, so its
  Development starts only after that proposal's Development integrates.
- `ADR-rule-references` decision 5 keeps the key `status` free for computed rule status; decision 6 gives the
  references written inside a rule's extent (`devkit docs refs <CAP ID>#<slug> --direction out`).

## Collection cost

`uv run devkit docs evidence CAP-DOCS-contract-evidence` on this machine: 9.3 s wall (7.4 s user), 7670 collected
items, 15 rules, 0 covered (no `contract` marker test exists yet at this head). Within the 2-8 s CPU range
`SPEC-contract-test-marker` measured; one collection per call is the cost a `docs show` call pays.

## ADR citations that do not exist

`RULE-document-reference` already reports every prose reference (single-backtick code span or bracket holding one
ID, `CAP-DOCS-document-model` section 3.3) that resolves to no document, with error severity, in every current
document. `uv run devkit rules check docs/capabilities` at this head: `errors=0`.

Every `ADR-…` token in `docs/capabilities/` (94 distinct) was resolved with `devkit docs resolve`. The 8 that do not
resolve are all outside the prose reference forms, so they are examples, not citations:

| Token | Location | Form |
| --- | --- | --- |
| `ADR-example` | `CAP-DOCS-document-lookup` line 182 | fenced CLI example |
| `ADR-only` | `CAP-DOCS-document-lookup` line 254 | plain text `ADR/PADR-only` |
| `ADR-cache` | `CAP-DOCS-document-search` line 98 | fenced output example |
| `ADR-0006` | `CAP-GOV-spec-rules` line 217 | double-backtick span (masked) |
| `ADR-use-ast-parser`, `ADR-roadmap-2024` (inside `PADR-…`) | `CAP-DLV-proposal-authoring` lines 53, 79, 100 | fenced examples |
| `ADR-x` | `CAP-DLV-proposal-handoff` line 210 | double-backtick span (masked) |
| `ADR-regex-rules` | `CAP-DLV-proposal-handoff` line 281 | fenced output example |

The parent draft's finding (CAP documents citing ADR IDs that do not exist, copied from CLI examples) was made before
`RULE-document-reference` covered rule citations and before placeholder repair (`ADR-rule-references` decision 9);
at this head no citation in a reference form is missing. A new `RULE-*` check would either duplicate
`RULE-document-reference` or report the examples above, which the prose exclusions deliberately mask.

## Rule-level file citations

`capability-writing` already says "End a rule a check enforces with that check: `RULE-<slug>` or a test path", and
rules such as `CAP-DOCS-contract-evidence` 3.1 rule 4 end with a code span holding a workspace file path. No other
per-rule file syntax exists.
