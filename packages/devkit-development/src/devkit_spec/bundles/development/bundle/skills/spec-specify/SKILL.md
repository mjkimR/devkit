---
name: spec-specify
description: Writes or rewrites a spec's spec.md from a feature request or defect report, and records a spec bugfix's evidence. Use to write or rewrite a spec, spec a feature after a proposal handoff, characterize a bug report, or at workflow stage `specify`, `characterize`, `reproduce` or `fix-verify`.
---

# spec-specify: Specification Router

- If the session can reproduce and fix the defect without documents, stop: it is `session` depth (workflow
  `sdd-session-bugfix`) and needs no `spec.md`.
- Before editing an affected reproduction test, follow “Before a Unit edit” in
  `.devkit/managed/development/context/settled-decisions.md`. Keep Red before the fix.
- At `sdd-spec-bugfix` stage `reproduce` or `fix-verify`, read only that stage's section of
  [bugfix](references/bugfix.md); otherwise start at §1.

## 1. Prerequisites

- Before framing options for a new or reopened design, including in a direct spec, read project Steering
  in full by “Read project Steering” in `.devkit/managed/development/context/project-steering.md`.

- Check overlap with active specs (`devkit docs list spec`) and the Living Spec. Start at the affected entry,
  then use `devkit docs list --file <path>` and `devkit docs refs <ID> --direction in`. Completed specs are history, not inputs.
- Read `devkit spec policy` and the `contract-authoring` and `living-spec-writing` instructions (paths from
  `devkit get-context docs`).

## 2. Create or open the bundle

- If the bundle already exists and is bound (created at `intent` or handed off), rewrite its `spec.md` in place,
  keeping carried content that still holds. If its problem statement has a `**Purpose.**` paragraph, keep that meaning at
  the start of the problem statement, with every `Assumed:` mark the user has not confirmed. A carried `plan-accept`
  record with `by: user` confirms the marks unless your assignment says otherwise.
- Otherwise, on `dev-<slug>`, run `devkit spec new <slug> --title "<Title>" --summary "<English sentence>"` (a defect:
  add `--task-kind bugfix`). Never hand-make a bundle or its binding.
- Read each skeleton before rewriting it; some hosts refuse to overwrite an unread file.

## 3. Choose the reference

Read [feature](references/feature.md) for a bundle bound to `sdd-spec-feature`, or [bugfix](references/bugfix.md)
for `sdd-spec-bugfix`.

## 4. Shared contracts

- **Acceptance criteria**: each H3 under the `Acceptance Criteria` H2 is one scenario with one `[AC-NN]` ID and
  Given/When/Then lines with verifiable bounds (exit code, status code, exact output line, count); other prose goes
  in paragraphs. Add new IDs instead of renumbering: tasks link to them.
- Before and after rewriting §4, compare each affected scenario with its original clause by “Carry a decision into
  a Unit” in `.devkit/managed/development/context/settled-decisions.md`. Keep its ID and all conditions,
  including exceptions, when a PADR becomes an ADR.
- For a direct spec or incomplete transfer (including a single-file proposal), run “Find what bears on the work”
  there for uncovered choices and supply the same scenarios in §4. For a bugfix do this at `characterize`
  and map them at `plan-tasks`.
- **References**: cite documents by full ID in backticks; write example or fixture IDs as plain text (backticked IDs
  must resolve). A rename spec writes the old IDs as plain text in its mapping tables and prose, because
  `devkit rules fix` rewrites a backticked alias to the new ID.
- **Non-goals**: state **Scope Excluded**; add **Rationale** or **When to Reconsider** only when they help a later
  reader.
- **Invariants**: if a `MUST` in `docs/system/architecture/` or an affected capability or invariant document has to change, state that an ADR is
  required before implementation.
- **No questions**: resolve what is unclear from the agreed intent, issue, proposal and code with the recommended
  option, recording each inference as an assumption. If the goal, scope or contract must change, raise a problem for
  the Host instead of asking the user. Explicit user instructions take precedence.
- **Source feedback**: keep the full FB IDs and scope from Planning or the carried proposal in a `Source feedback`
  section.
- Drop an optional section that does not apply instead of writing "N/A".
- **Screens**: when the change adds or changes what a person sees and operates, draft its screens and offer the
  optional UX review by [screens](references/screens.md).

## 5. Completion

- [ ] `spec.md` keeps the `id` and `workflow` frontmatter and an English `summary`; the `<!-- devkit:skeleton -->`
  line is removed.
- [ ] When `spec.md` has a Screens section, the optional UX review of [screens](references/screens.md) was offered
  and any findings folded in before the plan.
- [ ] `devkit rules check <dir>` reports no violation except task coverage not yet written; next is `spec-plan`
  (bugfix: stage `plan-tasks`). Do not commit yet: `spec.md` is committed with `plan.md` and `tasks.md` once they
  satisfy `RULE-task-coverage`, at the end of `specify` (feature) or `plan-tasks` (bugfix). When Screens are
  reviewed, follow the combined-commit sequence in [screens](references/screens.md#feature-specify-commit-sequence).
