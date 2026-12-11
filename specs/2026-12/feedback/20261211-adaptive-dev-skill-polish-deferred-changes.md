---
id: FB-adaptive-dev-skill-polish-deferred-changes
title: The adaptive-dev skill polish deferred seven behavior and test-pinned changes
scope: repo
kind: change-request
category: other
target: packages/devkit-adaptive/src/devkit_adaptive/bundles/adaptive_dev/bundle/skills/adaptive-dev/
origin: agent
severity: noise
recurring: false
status: resolved
created_at: 2026-12-11
---

# [FB-adaptive-dev-skill-polish-deferred-changes] The adaptive-dev skill polish deferred seven behavior and test-pinned changes

Nature: behavior changes and test-pinned wording a wording-only polish could not apply.

## 2. Suggestion / Change Request (suggestion, change-request)

- **Current Procedure**: A wording polish of the adaptive-dev skill changed only unpinned text and edited no test. The
  following ideas change behavior or need guidance test edits, so the polish left them as proposals:
  - Read-only roles: `references/delegation.md` defines one assignment brief for writing tasks only; add a brief
    recipe for the read-only `reviewer`, `planner` and `clarifier` roles (no write scope, no commit authority, the
    question and the material to read, the return fields).
  - Host-only paths: `roles/implementer.md` obeys "every path the brief marks as Host-only", but the brief field list
    in `references/delegation.md` has no Host-only field; `references/extensions.md` step 5 instead keeps
    `boundary.hub_only` paths out of every write scope. Pick one mechanism and name it the same way in the brief, the
    role and `extensions.md`.
  - Repair bound: `references/evidence-and-iteration.md` (Failure probes and repair, item 4) says "Keep a task brief's
    own repair bound", but the brief field list in `references/delegation.md` has no repair-bound field. Add the
    optional field, or drop the reference.
  - Stop condition: `SKILL.md` Completion says "Continue authorized work while a useful next action remains", which
    defines no point at which the Host stops and reports to the user. State the stop condition (for example: a user
    decision is needed, the authorized goal is met, or a blocker leaves no action within authority).
  - Trigger phrasings: the skill `description` names when to use it only by project approach; add the user phrasings
    that should invoke it (for example, resuming a product idea or continuing adaptive work) without adding trigger
    categories.
  - Formal responsibility: move the "Formal responsibility and maintenance" section of `references/documents.md`
    into `roles/documenter.md`, which is its only executor; `test_adaptive_dev_documents.py` reads that section from
    `documents.md` and needs editing.
  - Test-pinned wording: guidance tests pin wording that blocks term and duplication fixes: "main agent" beside
    "Host" in `SKILL.md` step 6 (one concept, two terms), "pre-declared red" in `references/tiers.md`, and nested
    reference chains (references that send the reader to another reference, such as `tiers.md` to
    `evidence-and-iteration.md` and `documents.md` to `delegation.md`). Relax the pins to owner-file key tokens.
- **Proposed Procedure**: Decide each bullet separately; apply the accepted ones in one adaptive-dev change that edits
  the skill, the roles and the guidance tests together.
- **Expected Benefit**: One term per concept, complete brief fields for every field the references cite, a defined
  stop point, and a shorter `documents.md` that every Host run reads.
- **Cost & Risk**: The role and brief changes alter delegation behavior and the adaptive-dev contract tests; moving
  the Formal responsibility section changes what the Host reads versus what the documenter reads.
- **Attempted**: Hypothesis; the polish probed the guidance tests and left these items unchanged.

## Diagnostic Details

- **Reproduction**: Read the skill files named above beside
  `packages/devkit-adaptive/tests/integration/bundles/test_adaptive_dev*.py`.
- **Expected / Actual**: Expected every field a reference cites to exist in the brief and one term per concept;
  actual: missing repair-bound and Host-only brief fields, "main agent" and "Host" for one concept, pinned by tests.
- **Versions**: devkit main at the adaptive-dev polish commit.
- **Conditions**: Wording-only scope with no test edits.
- **Workarounds Attempted**: Applied only unpinned wording fixes.
- **Related Assets**: `FB-guidance-tests-pin-sentences-across-files` (dismissed; the same pinning pattern in the spec
  bundle, deferred until a file reaches its size limit).

## Evidence

```text
delegation.md, Assignment brief: "Give every writing task one brief with:" and no Host-only or repair-bound field.
roles/implementer.md: "Leave every path the brief marks as Host-only to the Host, even inside your scope."
extensions.md step 5: "Treat the printed `boundary.hub_only` paths as yours alone: no brief puts one in a task's write scope"
evidence-and-iteration.md: "Keep a task brief's own repair bound; without one, after two consecutive attempts ..."
SKILL.md Completion: "Continue authorized work while a useful next action remains"
SKILL.md step 6: "Keep decomposition, coordination, integration and final validation with the main agent."
tiers.md: "No tier has a pre-declared red"
```

## Disposition

- **Disposition**: `packages/devkit-adaptive/src/devkit_adaptive/bundles/adaptive_dev/bundle/skills/adaptive-dev/references/delegation.md`: read-only roles fixed; the Assignment brief adds one brief for `planner`, `clarifier` and `reviewer` with no write scope, commit authority or `boundary snapshot`; verified by `uv run pytest packages/devkit-adaptive/tests`.
- **Disposition**: `references/delegation.md`, `references/extensions.md`: Host-only paths fixed (user decision: one mechanism, the brief names Host-only paths); the write-scope brief field names every printed `boundary.hub_only` entry under the scope as Host-only, `extensions.md` step 5 states the same rule beside `boundary audit`, `roles/implementer.md` keeps its Host-only line, and `tests/integration/bundles/test_adaptive_dev_kernel.py` pins the Host-only and repair-bound brief fields; verified by `uv run pytest packages/devkit-adaptive/tests`.
- **Disposition**: `references/delegation.md`: repair bound fixed; the brief lists an optional repair bound that defers to the `references/evidence-and-iteration.md` rule when absent; verified by `uv run pytest packages/devkit-adaptive/tests`.
- **Disposition**: Stop condition dismissed: `SKILL.md` Completion of an action already reports per action, and `references/evidence-and-iteration.md` reports the blocker.
- **Disposition**: Trigger phrasings dismissed: the description is narrowed on purpose and the project approach gates the skill; broader phrasings would match SDD projects.
- **Disposition**: Formal responsibility dismissed: the Host also maintains formal documents directly, and `SKILL.md` step 8 points it to that section of `references/documents.md`.
- **Disposition**: Test-pinned wording: "main agent" fixed to "Host" in `SKILL.md` step 6 and the bundle `AGENTS.md`, with `tests/integration/bundles/test_adaptive_dev.py` pinning "host"; "pre-declared red" and the nested reference chains dismissed with no concrete defect, the same pattern as the dismissed `FB-guidance-tests-pin-sentences-across-files`.
