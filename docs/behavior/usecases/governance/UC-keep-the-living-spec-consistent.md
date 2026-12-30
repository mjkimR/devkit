---
id: UC-keep-the-living-spec-consistent
title: Keep the Living Spec Consistent
summary: "An AI coding agent keeps the Living Spec structurally consistent with deterministic spec rules, fixes, the commit gate and CI, so that each inconsistency is reported with a stable rule ID and repaired automatically where the repair is unambiguous."
area: governance
primary_actor: AI coding agent
supporting_actors:
  - Commit gate (checks the staged tree)
  - CI (checks a pull request branch)
status: active
capabilities:
  - CAP-DOCS-document-model
  - CAP-GOV-spec-rules
  - CAP-TRACE-code-entrypoints
  - CAP-GATE-commit-gates
  - CAP-DOCS-invariant-models
created_at: 2026-10-13
---

# [UC-keep-the-living-spec-consistent] Keep the Living Spec Consistent

## 1. Goal

- **Goal**: have every structural inconsistency the agent introduces (a broken reference, a one-sided link, a
  misplaced file, a stale spec status, an unreconciled change, a dead code entrypoint) reported with a stable rule ID
  and a deterministic remediation, and repaired automatically where the repair is unambiguous, so that the Living Spec
  stays a trustworthy contract of current behavior and of planned direction (`[planned]` rules and
  `status: planned` documents) that later agents navigate by ID without re-validating it
- **Scope**: the `docs` bundle's document rules and the `development` bundle's spec lifecycle rules, run by devkit's
  rule engine (`devkit rules check`, `fix`, the commit gate and CI); semantic drift that structure cannot
  show is reconciled under `UC-run-a-maintenance-sweep`
- **Trigger**: the agent has changed documents or code in a project that uses the `docs` bundle
- **Preconditions**: `devkit sync` has deployed the `docs` bundle's document rules and, where the project selects the
  `development` bundle, its spec lifecycle rules (`CAP-GOV-spec-rules`); agents may lose context, work on parallel
  branches and delete or move code

---

## 2. Main Success Scenario

1. The agent authors formal role documents from their matching neutral templates where needed, then runs the
   applicable rules over the workspace or the files it changed (`CAP-GOV-spec-rules`).
2. The system reads the document index and reports each inconsistency in the targeted files with its rule ID, its
   status (`open` or `fixable`) and its remediation, leaving completed spec bundles alone unless they are named
   (`CAP-GOV-spec-rules`, `CAP-DOCS-document-model`).
3. The agent applies the fixes; the system rewrites only targeted current files and only the bytes each fix owns
   (`CAP-GOV-spec-rules`).
4. The agent rechecks; the system reports no violation (`CAP-GOV-spec-rules`).
5. The agent commits; the commit gate evaluates the exact staged tree as a snapshot run and accepts the commit
   (`CAP-GATE-commit-gates`, `CAP-GOV-spec-rules`).
6. On a pull request, CI evaluates the branch against its merge base the same way and passes (`CAP-GOV-spec-rules`).

---

## 3. Extensions

- **1a.** The agent prepares a milestone completion candidate: it runs `devkit rules check -p hygiene`, reviews the
  `SPEC_PLANNED_INVENTORY` notice for planned direction that delivered or dropped work left behind, and, where the
  `kit-code-sweep` skill is projected, offers the user to invoke it for its docs drift area, which runs only on the
  user's invocation (`CAP-DLV-maintenance-sweep`); each stale planned item or drift becomes feedback or follow-up
  work, and no finding alone holds the milestone open or fails a check (`CAP-HARN-agent-guidance`); resumes at
  step 1.
- **2a.** The `[tool.docs]` table is malformed: the run fails with `DOCS_CONFIG_INVALID` attributed to the rule,
  because the rules cannot tell which documents follow which conventions; the agent corrects the table; resumes at
  step 1.
- **3a.** A violation is `open` (no deterministic repair: a reference to an ID no document declares, a dead
  entrypoint, missing reconcile evidence): the fix leaves it unchanged and never guesses; the agent repairs it by hand
  following its remediation; resumes at step 4.
- **3b.** A document's location disagrees with its status (a retired Living Spec document or a done or dropped
  milestone outside its docs root's `_archive/`, a planned or active one inside it): `RULE-id-convention` reports a
  non-fixable placement error naming the expected physical path, and the fix moves nothing; the agent moves the file
  with `git mv` and repairs the relative links that cross the moved boundary in the same change, or corrects the
  status; resumes at step 4 (`CAP-GOV-spec-rules#placement-by-status`, `CAP-DOCS-document-model#archive-moves`).
- **3d.** A rule that a model represents has changed since the model last passed, or two branches that each ran it were
  merged: `RULE-invariant-model` names the changed inputs and the command; the agent carries the change into the model,
  runs `devkit docs model check <INV ID>` and stages the record it writes; resumes at step 4. Without Java or the
  checker file the command exits `2` with `MODEL_CHECKER_UNAVAILABLE` and the violation stays
  (`CAP-DOCS-invariant-models`, `CAP-GOV-spec-rules#model-freshness`).
- **5a.** The commit deletes code that a capability, use case or canonical DESIGN declares in `entrypoints` without updating its document:
  `RULE-code-entrypoints` reports the declaring document although the commit does not touch it, and the gate refuses the
  commit; the agent restores the code, points the declaration at the moved code or removes it; resumes at step 5
  (`CAP-TRACE-code-entrypoints`).
- **5c.** The commit deletes a canonical role parent while unchanged support artifacts remain: `RULE-id-convention`
  reports the dependent artifacts despite their unchanged bytes; the agent moves them with their canonical parent
  and repairs ordinary links or preserves them as identified historical material; resumes at step 5.
- **5b.** The commit marks a `reconcile.md` `resolved` with a `modified` target the commit does not change:
  `RULE-reconcile-contract` reports the target, and the gate refuses the commit; the agent stages the Living Spec edit
  with the record; resumes at step 5.
- **5d.** The commit newly resolves a `reconcile.md` (no parent of the commit has it `resolved`) while its design,
  domain or operations role has neither IDs in `related_designs`, `related_domains` or `related_operations` nor a
  `formal_docs.<role>: "none: <reason>"`: `RULE-reconcile-contract` reports each uncovered role, and the gate refuses
  the commit; the agent lists the affected IDs or gives the bounded reason; resumes at step 5
  (`CAP-GOV-spec-rules` §3.10).

---

## 4. Postconditions

- **Success guarantee**: the targeted files and the committed tree pass every spec rule; fixed links, IDs and statuses
  are written in the files' own style; completed spec bundles are unchanged.
- **Minimal guarantee**: no fix moves or renames a file, guesses a missing ID or rewrites a historical file; a refused
  commit creates no commit.

---

## 5. Acceptance Criteria (Given / When / Then)

### Scenario 1: Fixes a one-sided link deterministically
- **Covers**: main success scenario
- **Given**: a use case lists a capability in `capabilities`, and the capability does not list the use case
- **When**: the agent runs `devkit rules check` and then `devkit rules fix`
- **Then**: the check reports `RULE-traceability-link` on the capability with `status=fixable`, the fix appends the
  use case ID to the capability's `usecases` in the list's existing style, and a recheck reports no violation

### Scenario 2: Fails the run on a malformed namespace table
- **Covers**: 2a
- **Given**: `.devkit/config.toml` has a `[tool.docs]` table with an unknown key
- **When**: the agent runs `devkit rules check`
- **Then**: the run fails with `DOCS_CONFIG_INVALID` naming the table and exits `2`

### Scenario 3: Reports a reference to a missing document, never guessing
- **Covers**: 3a
- **Given**: a decision cites a capability ID that no document declares
- **When**: the agent runs `devkit rules check` and then `devkit rules fix`
- **Then**: `RULE-document-reference` reports the unresolved ID with `status=open`, and the fix leaves the reference
  unchanged

### Scenario 4: Fails the commit gate when code is deleted without its document
- **Covers**: 5a
- **Given**: a capability declares `src/<package>/engine.py` in `entrypoints`
- **When**: a commit stages only the deletion of that file and the commit gate runs `devkit rules check --staged`
- **Then**: `RULE-code-entrypoints` reports the capability, although the commit does not touch it, and the commit is
  refused until the declaration is updated or removed

### Scenario 5: Requires the evidence of a resolved reconcile record
- **Covers**: 5b
- **Given**: a commit marks a spec's `reconcile.md` `resolved` with a `modified` target that the commit does not change
- **When**: the commit gate runs `devkit rules check --staged`
- **Then**: `RULE-reconcile-contract` reports the target, and committing the Living Spec edit with the record clears it

### Scenario 6: Validates formal role authoring
- **Covers**: main success scenario, 3a
- **Given**: an independent detail has a formal role ID and a role node declares an invalid status or inapplicable field
- **When**: the agent runs applicable document rules
- **Then**: RULE-spec-format reports the invalid metadata without guessing a value; after the author corrects it, validation passes and semantic ownership/artifact destinations remain reviewed separately

### Scenario 7: Rejects an orphaned support subtree in a snapshot
- **Covers**: 5c
- **Given**: a canonical role parent owns a CSV artifact
- **When**: a commit stages only parent deletion and the gate checks the snapshot
- **Then**: RULE-id-convention reports the unchanged orphan artifact; a composed rename that moves the artifact with its new canonical parent passes

### Scenario 9: Derives applicable formal source anchors

- **Covers**: main success scenario, steps 1–4
- **Given** canonical DESIGN and ineligible DOMAIN/OPS/artifact reconciliation targets,
- **When** the agent derives and explicitly applies reviewed source pairs,
- **Then** DESIGN receives selected paths with body preservation and rerun idempotence; ineligible targets produce no pair
  (`CAP-TRACE-code-entrypoints`).

### Scenario 10: Retires a DESIGN with deleted source

- **Covers**: 3a, 5a
- **Given** a retired DESIGN retains an entrypoint to source deleted by the staged change,
- **When** the commit snapshot is checked,
- **Then** the stale declaration is rejected until removed or replaced in that change; history remains resolvable
  (`CAP-TRACE-code-entrypoints`).

### Scenario 11: Requires the formal assessment of a newly resolved reconcile record

- **Covers**: 5d
- **Given**: a commit marks a spec's `reconcile.md` `resolved` for the first time, with `formal_docs` giving reasons
  for `design` and `domain` only
- **When**: the commit gate runs `devkit rules check --staged`
- **Then**: `RULE-reconcile-contract` reports `formal_docs role operations is not covered`, and adding
  `related_operations` IDs or `formal_docs.operations: "none: <reason>"` clears it; a record already `resolved` at the
  base is not required to add the field

### Scenario 12: Reviews planned direction at a milestone close without a gate

- **Covers**: 1a
- **Given**: a milestone completion candidate and a planned rule whose delivering work has landed
- **When**: the agent runs `devkit rules check -p hygiene`
- **Then**: the run reports the `SPEC_PLANNED_INVENTORY` notice and exits `0`, and the agent records the stale rule as
  feedback or follow-up work without keeping the milestone open
