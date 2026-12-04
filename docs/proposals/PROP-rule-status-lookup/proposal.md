---
id: PROP-rule-status-lookup
title: Computed rule status from contract markers, rule lookup and per-area status report
summary: Computes rule status from collected contract markers and in-text markers with no stored state, and adds a rule lookup and a per-area JSON status report generated at HEAD.
status: accepted                     # draft | reviewing | accepted | rejected
created_at: 2026-12-03
target_area: capabilities/documents/
priority: high                        # critical | high | medium | low
size: M                               # S | M | L | XL (XL: would need two or more specs or task kinds; decompose before Planning)
planning_effort: medium               # low | medium | high (hint for Planning)
dev_effort: medium                    # low | medium | high (hint for Development)
milestone: MS-capability-contract-status
depends_on: [SPEC-contract-test-marker, PROP-planned-rule-markers]
boundaries:
  owns:
    - packages/devkit-docs/src/devkit_docs/
    - packages/devkit-docs/tests/unit/features/evidence/
    - packages/devkit-docs/tests/integration/features/evidence/
    - packages/devkit-docs/tests/e2e/features/evidence/
    - packages/devkit-docs/tests/support/
    - packages/devkit-docs/README.md
    - .devkit/architecture.toml
    - docs/capabilities/documents/
    - docs/capabilities/traceability/CAP-TRACE-code-entrypoints.md
    - docs/steering/glossary.md
    - docs/architecture/ARCH-05-2-components.md
  excludes:
    - docs/decisions/
    - specs/
task_kind: feature                    # feature | bugfix: the spec follows sdd-spec-<task_kind>
decomposed_from: PROP-capability-contract-status
workflow: sdd-proposal
---

# [PROP-rule-status-lookup] Computed rule status from contract markers, rule lookup and per-area status report

## 1. Background & Hypothesis

This proposal is decomposed from the draft ~~PROP-capability-contract-status~~ (size XL, last present at 18da2c8dd). That draft found that
capability documents must describe current behavior only (`living-spec-writing`; spec constitution §2 calls `docs/`
"the Living Spec: the current capabilities"), so accepted direction lives in separate prose such as a proposal's or
spec's `target-docs.md`. An agent reading a capability cannot see what is accepted but not yet built, and links between
a rule, its decisions, its code and its verifying tests are loose and document-level. The Living Spec then held 59 CAP
documents (about 14k lines) with 654 bold-named numbered rules, only 33 of which cite their enforcing check.

With rule IDs, contract markers and in-text markers in place, an agent still has to assemble a rule's status,
decisions and evidence by hand. The parent also found CAP documents citing ADR IDs that do not exist, copied from CLI
examples, and code entrypoints that are document-level and churn too much at directory level to say which code serves
which rule.

Hypothesis (inherited): when each capability rule has a stable ID, evidence tests point at that ID, status is computed
from those tests and from a visible in-text marker, and accepted direction is written in place with that marker,
agents read one contract for both current behavior and the direction to stay compatible with, and evidence gaps become
measurable instead of anecdotal.

## 2. Technical Spike Questions

- **Q3'** (settled by `SPEC-contract-test-marker`): the lookup and the report obtain the collected-marker set only
  through `devkit_docs.features.evidence.usecases.collect` (one `pytest --collect-only --contract-index` run),
  so they count exactly what collection validated.
- **Q5** (settled, `PADR-computed-rule-status`, `PADR-rule-show`): `devkit_docs.features.evidence` computes status
  and serves both the new `devkit docs show <CAP ID>#<slug>...` and the per-area report, which is
  `devkit docs evidence` extended with status. Status needs no new edge; rule-level entrypoints (user decision, q1) add
  `feature_dependencies.evidence += devkit_docs.features.governance` to reuse the entrypoint path contract.

## 3. Proposed Design & Impact

Decided direction inherited from the parent (user), numbered as in the parent:

3. Rule status is computed, never hand-written: `implemented` when the rule has at least one existing, collected
   `contract` marker test; `unverified` when no such test exists; `planned` when the in-text planned marker is
   present. Only `partial` (for example a platform-limited rule) gets a short explicit marker. Test results are never
   fetched or stored: the base branch is trusted green through the CI and integration gates (user amendment).
4. No last-verified SHA is stored per rule; staleness is handled by the CI and integration gates that keep the base
   green and by the existing `drift-reconciliation` playbook.
7. ADR links are extracted from in-rule citations and filtered by existence; there is no per-rule decisions field.
   Entrypoints stay document-level by default, are optional per rule, and are file-level only.
8. A lookup (for example `devkit docs show <CAP ID>#<slug>`) assembles the rule text, the extracted ADRs with their
   status, the evidence tests listed by node ID without results, the entrypoints and the planned marker. A per-area
   status report is generated at HEAD as JSON, anchored to the commit and never stored (user amendment: no results).
9. The document-level capability `status` (`draft | active | deprecated`) keeps its lifecycle meaning, distinct from
   computed rule status.

Scope:

- Compute `implemented`, `unverified`, `planned` and `partial` with no stored state (`PADR-computed-rule-status`).
- `devkit docs show <CAP ID>#<slug>...` assembles the rule text, existing in-rule decision citations with their
  status, evidence tests as node IDs (no results), optional file-level entrypoints and the planned marker
  (`PADR-rule-show`).
- A per-area JSON status report generated at HEAD, never stored: `devkit docs evidence --area <text> --limit 0
  --format json` with status per rule and per-status counts.
- Non-existent ADR citations: covered by the existing `RULE-document-reference`; no new `RULE-*` check
  (`PADR-rule-show` decision 11, `materials/planning-evidence.md`).
- The `feature_dependencies` edge `evidence` → `devkit_docs.features.governance` for rule-level entrypoints (none
  for status: the evidence feature already depends on `devkit_docs.features.documents`).
- Living Spec and guidance changes listed in `target-docs.md`.

Sequencing: Depends on `SPEC-contract-test-marker` (integrated) and `PROP-planned-rule-markers` (accepted, no
Development branch at the Planning head): its rule record fields `marker` and `work` (`PADR-rule-markers` decision 6)
are this proposal's input, so this proposal's Development starts after that Development integrates. Precedes
`PROP-reconcile-rule-evidence`.

Non-Goals:

- Hand-maintained status documents or status fields.
- Storing generated status reports, test results or per-rule verification SHAs.
- Blocking checks for planned rules without work.
- Usecase-derived status display in the viewer (deferred by the user; a later proposal may add it).
- Fetching, running or storing test results.

Transition cost is not a constraint (user).

### Planning decisions

- Owner, status precedence (`planned` > `partial` > `implemented` > `unverified`, counts kept beside), no cache and
  the per-area report as an extension of `devkit docs evidence`: `PADR-computed-rule-status`.
- `devkit docs show` as a new evidence-feature command, its parts, sentinels, JSON, codes and exit:
  `PADR-rule-show`. `resolve` stays collection-free and keeps `document_status`.
- Caching: one collection per call, shared by every ID of the call (9.3 s wall on this repository,
  `materials/planning-evidence.md`); a cache keyed by the test tree is rejected as stored state that
  `CAP-DOCS-contract-evidence` excludes.
- The inherited scope item "a `RULE-*` check for ADR citations that do not exist" is met by
  `RULE-document-reference`, which already errors on every unresolved prose citation; the only unresolved `ADR-`
  tokens in `docs/capabilities/` at the Planning head are masked examples. No new check.
- Per-rule entrypoints (user, q1): an explicit opt-in indented `Entrypoints:` line in the rule, files only, checked
  against the `CAP-TRACE-code-entrypoints` path contract and listed before the capability's frontmatter
  `entrypoints`; an invalid or missing path is a warning only. The user accepted the edge evidence →
  `devkit_docs.features.governance` and the `CAP-TRACE-code-entrypoints` and `capability-writing` updates. Reading
  existing file-path code spans was rejected: the challenger measured that it would list mostly test and
  configuration files.
- `docs show` degrades when collection fails (user, q2): the full lookup without tests, status from the `planned`
  or `partial` marker or none, warning `RULE_EVIDENCE_UNCOLLECTED` naming the cause, exit `0` (`1` under
  `--strict`), so a rule stays readable where the plugin is off or a test module fails to import; `implemented` and
  `unverified` are never shown without a collection (`PADR-rule-show` decision 2).
- The per-area report reads the working tree and is labelled with the HEAD commit (`head`), as `devkit docs
  evidence` is today; it is never stored.
- Development owns only the evidence test directories and `tests/support/` of `devkit-docs`, narrowing the overlap
  with the draft `SPEC-contract-evidence-docs`, which owns the whole test tree.
- Size stays `M`: one feature of one package, two use cases and one command, plus Living Spec text. `dev_effort`
  stays `medium`.

## 4. Lifecycle & Retirement Criteria

- Decomposed from ~~PROP-capability-contract-status~~ into `MS-capability-contract-status`; the parent draft is deleted in
  the decomposition commit.
- On acceptance: `devkit spec proposal accept rule-status-lookup --by user` (after Planning, or `--direct` for an eligible draft)
  and handoff with `devkit spec proposal handoff rule-status-lookup`; decisions become ADRs at handoff.
- On rejection: no worker runs and status: rejected is never written on the base. One base commit deletes this
  proposal and keeps what is still useful (the rejection ADR when the rejection is lasting, research, open feedback,
  the prerequisite disposition), with the user's decision and reason as a decision sentence in its message (no quote);
  then devkit worktree finish plan-rule-status-lookup --discard deletes the Planning branch unmerged.
