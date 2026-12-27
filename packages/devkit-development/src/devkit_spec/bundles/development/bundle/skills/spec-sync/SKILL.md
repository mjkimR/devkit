---
name: spec-sync
description: Reconcile a completed spec into the Living Spec (docs/behavior/capabilities/, docs/direction/invariants/, docs/behavior/usecases/) and its reconcile.md record.
---

# spec-sync: Living Specification Reconciliation Workflow

Run at `living-spec-draft`, after `spec-review` passes; write `docs/` by the `living-spec-writing` instruction.
The `spec` skill's references own the record and verification rules this skill applies:

- Read [completion](../spec/references/completion.md) (Reconciliation evidence, Deferred Work Handoff) before
  steps 3 and 6.
- Read [effort](../spec/references/effort.md) and [review loop](../spec/references/review-loop.md) before step 5,
  to choose who verifies and how to close findings.

## Steps

1. **Impact**: find affected documents from `spec.md` and the diff via `devkit docs list --file <path>`
   and `devkit docs refs <ID> --direction in`. Follow consumer exceptions by “Find what bears on the work”
   in `.devkit/managed/development/context/settled-decisions.md`. Update or create capabilities, invariant documents, use cases (templates in
   `.devkit/managed/docs/templates/`) and `docs/system/architecture/`; if the change did introduce or rename a domain term,
   update the owning `docs/reference/background/glossary.md` or `docs/packages/<name>/reference/background/glossary.md` where it exists.
   Add no index tables to directory `README.md` files.
   - Assess design, domain and operations against the implemented diff. For each affected role record the affected
     IDs or statements, their source identity (the code paths or artifacts the document describes), owner, action
     and evidence; for each unaffected role record a reason bounded to the source you compared. Write each document
     by its kind's instruction and template: `design-writing`, `domain-writing` or `operations-writing`, and
     `design.md`, `domain.md` or `operations.md` in `.devkit/managed/docs/templates/`. Do not require unaffected
     layers or whole-layer traversal.
   - Index that assessment in the `reconcile.md` frontmatter (step 2): list the affected IDs per role in
     `related_designs`, `related_domains` or `related_operations`, or give `formal_docs.<role>: "none: <reason>"`
     with the bounded reason; never both for one role. The body keeps the detailed assessment.
   - Screens: if `spec.md` has a `Screens` section, write its drafts and register rows by
     [screens](references/screens.md).
   - Apply each Intent draft from `target-docs.md` to its named destination even without a promoted PADR.
     Check the original decision, preserve any promoted source ID and verify the result with `devkit docs choices`.
     Record the destination in `reconcile.md`. Keep a direct decision independent of the completed spec.
   - Rule drafts: write each `target-docs.md` rule draft the change delivers into its owner document, capability or
     invariant, as a current rule, or as a `[planned]` rule for a part the spec defers.
     - A draft a build task already wrote for its contract-marked tests stays: check it against the delivered
       behavior instead of writing it again.
     - In each ADR whose `proposal:` names this spec (one its handoff promoted), rewrite every citation of a draft you
       wrote ("`CAP-<AREA>-<slug>` the **Archive placement** draft") to the written rule's ID
       (`CAP-<AREA>-<slug>#archive-placement`) and list the ADR as a `reconcile.md` target. Change nothing else in
       the ADR: this is a reference repair, not a decision change.
   - Planned direction: in each document the `reconcile.md` targets list, inspect every `[planned]` rule (`Replaces`
     replacements included) and every `status: planned` frontmatter; a marker names no work, so
     `devkit docs refs SPEC-<slug>` does not find them. For each one the change delivers, remove the marker, delete
     the rule a delivered replacement names, drop its `Replaces` sentence and give the replacement the replaced
     rule's name unless the change intends a new one (`capability-writing`), or set the document `status: active`.
     Exception: a replacement that a model represents keeps its own name, and the citations of the old rule move to it.
     Record each outcome in the `reconcile.md` body. Leave one the change does not deliver as it is: never re-point
     or remove it.
   - Modelled rules: if the change changes a rule that a model represents (the `model` list in the `model.toml` of the
     invariant document's `model/` directory), carry the change into the model and run
     `devkit docs model check <INV ID>` until it passes, before step 6 resolves the record.
   - Copy no user stories into `docs/` (they state the request, not the contract); fold the delivered behavior into
     the use cases it changes: steps, extensions with codes, postconditions, scenarios (`usecase-writing`).
2. **Record**: create `reconcile.md` in the bundle with one target per changed Living Spec file, or no-impact
   reasoning in the body:

   ```yaml
   ---
   reconcile_id: REC-<slug>
   status: pending            # pending | resolved
   targets:
     - file: docs/behavior/capabilities/<area>/CAP-<AREA>-<slug>.md
       resolution: modified   # modified | waived (waived requires rationale:)
     - file: docs/behavior/usecases/<area>/UC-<slug>.md
       resolution: waived
       rationale: "The change renames an internal helper; no step, extension or postcondition changes."
   related_designs: [DESIGN-<slug>]   # affected IDs created, changed or retired by the change
   formal_docs:
     domain: "none: <bounded source-based reason>"
     operations: "none: <bounded source-based reason>"
   ---
   ```

   `RULE-reconcile-contract` refuses the commit that resolves the record while a role has neither IDs nor a reason.

   Include every modified or deleted formal document and support file as a `modified` target. In the body, compare
   each removed path with its replacement. Where the implementation contradicts a contract statement the change
   must satisfy (a required mismatch), never mark it `waived`: step 5 returns it. For each ordinary Markdown link
   in a changed support file, open its destination and confirm it exists: formal reference rules do not check these
   links.

   Every written UX document, changed use case and modified root or namespace `reference/background/ux-objects.md` is a target;
   every drafted screen has a `docs/behavior/ux/` target.
3. **Deferred work and source feedback**: apply the
   [Deferred Work Handoff](../spec/references/completion.md#deferred-work-handoff) and
   [source feedback](../spec/references/source-feedback.md); record destinations and resolutions in `reconcile.md`.
4. **Entrypoints**: run `spec-entrypoints` for this bundle.
5. **Verify**: verify the whole reflection against the diff with the verifier the effort sets: your own check, or a
   `reconcile-reviewer` call. Record each verification with
   `devkit workflow envelope new --unit <dir> --kind reconcile-check --stage living-spec-draft` (other flags: the
   `spec` skill's [envelope reference](../spec/references/envelope.md)). When you split a `reconcile-reviewer` check
   into lens leaves, merge them into one `reconcile-check` by the `spec` skill's `references/lens-fan-out.md`.
   Return an implementation-versus-contract mismatch to `build-verify` (`fix-verify` for a bugfix); never document
   it away. Run `devkit rules check --staged` or `--ci --base <ref>`, plus the project lint where it covers Markdown.
6. **Complete**: once every target is reflected or waived, set `reconcile.md` `status: resolved`, then
   `devkit rules fix <dir>/spec.md` sets the spec `completed`. Commit the documentation with the feature code or
   right after it.

Read [formal documents](references/formal-documents.md) when you create, update, move, split, reclassify or retire a
formal document or its support files.

## Completion

- [ ] `devkit workflow next --unit <dir>` shows `frontmatter(reconcile.md status resolved)` and
  `anchor-status-completed` met.
- [ ] `devkit rules check` (`--staged` or `--ci --base <ref>`) and the project lint pass.
