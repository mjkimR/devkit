# Proposals

A proposal matures a feature, spike or architectural improvement as a bundle directory `PROP-{slug}/`. Keep no
proposal tables in README files; `devkit docs list proposal` reads frontmatter. Git history keeps historical context;
keep no `archive/` directories.

## 1. Lifecycle

- `draft` / `reviewing`: in Backlog, scaffold with `devkit spec proposal new <slug>` (`--task-kind bugfix` for a defect, `--with-target-docs` to also scaffold `target-docs.md`; on an existing bundle without it, `new <slug> --with-target-docs` with no other option adds only that file) and state the core hypothesis and spike questions in `proposal.md`. Planning runs on `plan-<slug>` ([planning](planning.md)).
- `accepted`: `plan-accept`, recorded with `devkit spec proposal accept-plan` after Planning or `devkit spec proposal accept --direct` for an eligible draft in Backlog, sets `status: accepted`. Accept and handoff may share one request or happen separately.
- `devkit spec proposal handoff <slug>` starts Development: it creates the spec at `specs/{YYYY-MM}/{YYYYMMDD}-{slug}/` bound to `sdd-spec-<task_kind>`, carries the `plan-accept` record, promotes PADRs into `docs/decisions/`, moves `materials/` and any other bundle file (such as a `notes.md`) into `docs/materials/`, copies `target-docs.md` (if present) to the spec directory, rewrites Markdown links and ID references into the bundle, and removes the bundle directory. Follow up the reported unresolved links (`spec-next` skill).
- Rejection: one base commit deletes the draft and keeps what is still useful, and `plan-<slug>` is discarded unmerged ([proposal rejection](proposal-rejection.md)); `status: rejected` is never written on the base. `rejected` is a legacy status of a proposal merged as rejected before that procedure or by mistake; the same procedure removes it.

## 2. Bundle layout and frontmatter

```text
docs/proposals/PROP-{slug}/
├── proposal.md            # (Required) background, hypothesis, spike questions, non-goals
├── target-docs.md         # (Recommended) Living Spec changes and rule drafts (`--with-target-docs`)
├── decisions/             # (Optional) preliminary decision records (PADR-{slug}.md ...)
└── materials/             # (Optional) on-demand research, benchmarks, external surveys
```

- `proposal.md` frontmatter: `devkit spec proposal new` writes it and `.devkit/managed/spec/templates/proposal.md`
  annotates the fields. `planning_effort` / `dev_effort` are non-authoritative hints ([effort](effort.md)); `handoff`
  returns `dev_effort`, and the applied effort is recorded only on `worker-NN.yaml` envelopes, never copied to `spec.md`.
- `materials/` Markdown: name it `{YYYYMMDD}-{slug}.md` with `id: MAT-<slug>`, `created_at` and H1 `# [MAT-<slug>] <title>`; recommended, not checked (`RULE-spec-format` skips `materials/`). Non-Markdown files need no metadata. Cite research retained under `docs/materials/` by its `MAT-<slug>` ID in a code span, never copied into `materials/`.
- `target-docs.md`: what the Living Spec changes (`proposal.md` holds the why): a rule draft for each capability rule the proposal adds or changes, removed rules, new or retired documents, non-rule sections, use cases, Screens, architecture, decisions, conventions and before/after comparisons; its `targets` list every Living Spec file the proposal changes. Planning changes no capability file. Recommended for `size: M/L` or expected Living Spec structural changes; required when the proposal adds or changes a capability rule. Scaffold it with `devkit spec proposal new <slug> --with-target-docs`; if the bundle already exists, run that command with no other option to add only `target-docs.md`.
- `size`: an advisory estimate that gates nothing; anyone may revise it ([size estimates](backlog.md#size-estimates-and-the-split-screen)).
