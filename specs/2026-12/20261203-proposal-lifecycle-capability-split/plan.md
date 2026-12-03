---
id: PLAN-proposal-lifecycle-capability-split
spec: SPEC-proposal-lifecycle-capability-split
---

# Technical Plan: `SPEC-proposal-lifecycle-capability-split` Split CAP-DLV-proposal-lifecycle into single-capability documents

## 1. Constitution & Invariant Review

None. The split is document structure under existing rules: `ADR-document-id-aliases` and `CAP-DOCS-document-model`
§3.5 rule 5 allow a renamed document to keep its old ID in `aliases` and put the citing ADRs and spec `feedback/` files
in the rename's write scope; the spec constitution §2 permits a reference repair in an ADR without a new ADR. No PADR
or ADR is needed (`decision-writing` admission: no lasting policy changes).

## 2. Architecture Overview & Impact

- Target Area: `docs/capabilities/delivery/`
- Target Docs Blueprint: `PROP-proposal-lifecycle-capability-split-target` (Living Spec targets for this plan and
  reconcile.md)

| Component | Change |
| --- | --- |
| `docs/capabilities/delivery/CAP-DLV-proposal-lifecycle.md` | `git mv` to `CAP-DLV-proposal-handoff.md`; `id` CAP-DLV-proposal-handoff, `aliases` CAP-DLV-proposal-lifecycle; keeps §4.1 to §4.4 whole, the `handoff` and `prune` parts of §4.5 to §4.8, and adds §4.9 for the composed handoff from "Host-authorized proposal lifecycle CLI". |
| `docs/capabilities/delivery/CAP-DLV-proposal-acceptance.md` (new) | `accept` parts of §4.1 to §4.4 (commands, output, library, codes), §4.5 Host authority and composed acceptance (`accept-plan`), §4.6 review briefings, §4.7 policy-aware decision boundaries. |
| `docs/capabilities/delivery/CAP-DLV-proposal-authoring.md` (new) | `new`, `padr`, `check` parts of §4.1 to §4.4 (commands, output, library, codes). |
| Inbound documents (blueprint §1.3) | `devkit rules fix` rewrites alias references to CAP-DLV-proposal-handoff; manual repoints where another successor owns the cited text. |

No new dependency, persisted format, identity derivation, ordering or code is introduced.

### Placement decisions within the blueprint

- **Option table**: each successor keeps the rows of its commands; `--by` (shared `accept` and `accept-plan`) stays
  whole in CAP-DLV-proposal-acceptance; the `--summary` row (`new`, `padr`) stays in CAP-DLV-proposal-authoring.
- **Output**: the sentinel example block splits by command; the `handoff` and `prune` sentinels stay in
  CAP-DLV-proposal-handoff §4.6, the `accept` lines (and the reference to `accept-plan`) go to
  CAP-DLV-proposal-acceptance.
- **Codes**: each row goes to the successor whose command raises it; a row naming commands of two successors is
  restated in each with only its own commands' conditions (`SPEC_PROPOSAL_NOT_FOUND`, `SPEC_PROPOSAL_INVALID`,
  `SPEC_PROPOSAL_NOT_APPROVED`, `SPEC_PROPOSAL_ACCEPTANCE_UNRECORDED`, `SPEC_PROPOSAL_IN_PLANNING`,
  `SPEC_PROPOSAL_WRONG_WORKTREE`, `SPEC_PROPOSAL_UNBOUND`, `SPEC_PROPOSAL_SLUG_INVALID`, `SPEC_PROPOSAL_NEEDS_DECOMPOSE`,
  `ARGUMENT_INVALID`, `DOCS_CONFIG_INVALID`). `SPEC_PROPOSAL_POLICY_NOT_AUTO`, `SPEC_PROPOSAL_ACCEPT_REFUSED`,
  `SPEC_PROPOSAL_NOT_ELIGIBLE` and `SPEC_PROPOSAL_GATE_NOT_OPEN` go to acceptance; the `SPEC_HANDOFF_*`,
  materials, rewrite and cleanup codes to handoff; `SPEC_PROPOSAL_EXISTS`, `SPEC_PADR_EXISTS`,
  `SPEC_PROPOSAL_SLUG_CONFLICT` (raised by `new`), `SPEC_PROPOSAL_MILESTONE_INACTIVE` and
  `SPEC_PROPOSAL_REJECTED_PENDING` to authoring.
- **Host authority paragraph**: stated once in CAP-DLV-proposal-acceptance §4.5; CAP-DLV-proposal-handoff §4.9 cites
  it. The two-command outcome paragraph ("Both commands print one outcome") is split: acceptance keeps the
  `[ACCEPTED: ...]` outcome, handoff the `[HANDOFF: ...]` outcome; the shared exit sentences are restated in both.
  The "These operations do not dispatch a worker" paragraph is restated in both.
- **Exit-code paragraph (§4.8 first paragraph)**: restated per successor with only its commands' negative answers
  (`check` in authoring, `accept --check` in acceptance) and the composed-operation exit `1` in acceptance and
  handoff.

## 6. Verification & Test Plan

| AC | Check |
| --- | --- |
| AC-01 | `uv run devkit docs resolve CAP-DLV-proposal-lifecycle` (exit `0`, CAP-DLV-proposal-handoff); `uv run devkit docs resolve` each new ID. |
| AC-02 | Read each successor's frontmatter, Scope and §4 headings against the blueprint §1.1 and §1.2. |
| AC-03 | Probe script under `scratch/dev/` (ignored) that lists every nonblank base line not found verbatim in a successor; each listed line is checked by hand to be a narrowed subject, a split row or the deleted section. |
| AC-04 | `rg -n "Approach precondition" docs/capabilities/delivery/` lists only `CAP-DLV-spec-bundles`, `CAP-DLV-delivery-workflows` references and the planning stub. |
| AC-05 | `rg -n CAP-DLV-proposal-lifecycle docs specs` (only the alias entry and plain-text feedback quotes in live files; `devkit docs refs` follows the alias, so it is no leftover check); `rg` of the repointed lines. |
| AC-06 | `git diff 9ce43197d -- <ADR and feedback files>`; `uv run devkit rules check` exit `0`. |

Repository checks: `uv run devkit rules check`, `git diff --check` and `just test-affected --base 9ce43197d` (keeping
its full fallback). No source changes, so lint and type checks do not apply.
