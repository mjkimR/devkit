---
id: PLAN-maintenance-sweep-checklists
spec: SPEC-maintenance-sweep-checklists
---

# Technical Plan: `SPEC-maintenance-sweep-checklists` Extend the maintenance sweep checklists

## 1. Constitution & Invariant Review

- `ADR-maintenance-sweep`: its Decision Outcome (one `sweep` playbook with only the `all` preset, shared parts stated
  once in the router, application through the development workflow, checklist items for measurement, preservation
  and test assessment, conditional docs/spec items) holds unchanged. "One router with four checklists" (Considered
  Options) and "about 25 KB" (Consequences) describe the state the decision was made in; no clause decides the number
  of areas or the size, so the ADR is neither superseded nor edited.
- `CAP-DLV-maintenance-sweep`: rules 1 (four references), 10 (25600 bytes) and the Interfaces area list change by
  this spec's agreed scope; rule 7 gains no new MUST for the strengthened checklists beyond what its tests pin. A new
  rule states the CLI surface area's removal contract.
- `agent-asset-writing`: self-containment (no repository document IDs), conditional references one level deep;
  `RULE-skill-document-size` keeps each file at most 12288 bytes.
- No architecture invariant changes: content-only bundle edit, no package, feature, layer or edge.

## 2. Architecture Overview & Impact

- Target Area: the `maintenance` bundle's `sweep` playbook in `devkit-catalog` (Markdown only), its catalog tests,
  the catalog README and install guide, and the Living Spec documents `CAP-DLV-maintenance-sweep` and
  `UC-run-a-maintenance-sweep`.
- Design, domain and operations impact: none; `docs/architecture/` names the sweep only as a work-item source
  (`ARCH-04-delivery-strategy`), which a new area does not change.

## 3. Component & Interface Design

| File | Change |
| --- | --- |
| `SKILL.md` | description and area list add CLI surface; area detection from the repository, ask when unclear; intake records the baseline check command and result, and the no-test-command case; routing table of five rows, CLI surface first; one cross-batch finder line; bare-word search warning; the `P2` over-cleanup sentence |
| `references/cli-surface.md` (new) | locate entry points and enumerate commands through help by full path; qualified-path usage search; six evidence classes; High/Medium/Low rating with the Low-and-clean removal rule and the "no usage data" confirmation; the CLI review questions moved from refactor; removal as a contract change; verification an agreed removal records |
| `references/refactor.md` | CLI section removed (moved); tool-first dead-code step with 100/90/60 confidence tiers |
| `references/performance.md` | candidate checks (per-call clients, missing timeouts, quadratic membership, N+1 with a required count, startup imports); measurement field per finding |
| `references/tests.md` | slowest-tests baseline after resource inspection; skip/xfail/focus listing; no-test-command case; condensed test-smell list |
| `references/docs-drift.md` | `WRONG`/`STALE`/`MISSING`/`CONFLICT` labels; volatile-detail check |

- Run order: CLI surface, refactor, performance, tests, docs drift. Reason: a proposed command removal decides which
  handlers refactor sees as only reachable from it.
- No reference names another; `cli-surface.md` restates that a removal is a contract change instead of pointing at
  the refactor consolidation rules.
- Size budget: about 32.5 KB of the 36864-byte cap.

## 4. Verification & Test Plan

- `packages/devkit-catalog/tests/integration/bundles/test_sweep_playbook.py`: five references in router order
  (AC-01), new router assertions (AC-01), CLI surface (AC-02), tests (AC-03), performance (AC-04), refactor (AC-05),
  docs drift (AC-06), cap 36864 (AC-07).
- `packages/devkit-catalog/tests/integration/bundles/test_bundles.py`: deployed file tuple adds
  `references/cli-surface.md` (AC-07).
- `uv run pytest packages/devkit-catalog/tests/integration/bundles`
- `uv run devkit rules check` (AC-08) and `uv run devkit rules check --phase hygiene
  packages/devkit-catalog/src/devkit_catalog/maintenance`
- `just lint-check`, `just check`, `just test-affected`, `uv run devkit sync --check`, `git diff --check`; `wc -c` of
  the playbook files before and after.
