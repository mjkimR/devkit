# Proposals

A proposal matures a feature, spike or architectural improvement as a bundle directory `PROP-{slug}/`. Keep no
proposal tables in README files; `devkit docs list proposal` reads frontmatter. Git history keeps historical context;
keep no `archive/` directories.

## 1. Lifecycle

- `queued` with `approach: unassigned`: follow [neutral requests](backlog.md#neutral-requests). For SDD pickup,
  use [adoption](#sdd-adoption) before applying the formal lifecycle and layout below.
- `draft` / `reviewing`: in Backlog, scaffold with `devkit spec proposal new <slug>` (`--task-kind bugfix` for a defect, `--with-target-docs` to also scaffold `target-docs.md`; on an existing bundle without it, `new <slug> --with-target-docs` with no other option adds only that file) and write `proposal.md`, its [purpose](#purpose) first. Planning runs on `plan-<slug>` ([planning](planning.md)).
- `accepted`: `plan-accept`, recorded with `devkit spec proposal accept-plan` after Planning or `devkit spec proposal accept --direct` for an eligible draft in Backlog, sets `status: accepted`. Accept and handoff may share one request or happen separately.
- `devkit spec proposal handoff <slug>` starts Development: it creates the spec at `specs/{YYYY-MM}/{YYYYMMDD}-{slug}/` bound to `sdd-spec-<task_kind>`, carries the `plan-accept` record, promotes PADRs into `docs/decisions/records/`, moves `materials/` and any other bundle file (such as a `notes.md`) into `docs/decisions/materials/`, copies `target-docs.md` (if present) to the spec directory, rewrites Markdown links and ID references into the bundle, and removes the bundle directory. Follow up the reported unresolved links (`spec-next` skill).
- Rejection: one base commit deletes the draft and keeps what is still useful, and `plan-<slug>` is discarded unmerged ([proposal rejection](proposal-rejection.md)); `status: rejected` is never written on the base. `rejected` is a legacy status of a proposal merged as rejected before that procedure or by mistake; the same procedure removes it.

### Purpose

`proposal.md` opens with a `**Purpose.**` paragraph between its H1 and section 1. Later readers judge the design, the
reviews and the delivered result against it.

- Write it from the request before the rest of the draft: who should be better off, what improves for them and what
  result would miss the point. After SDD adoption, take it from the Request and Rationale. For a child of a split,
  state the part of the parent's improvement the child delivers by itself.
- Start each part the requester did not state or confirm with `Assumed:`. Unmarked text is the requester's.
- When you report a new draft to the user, show its purpose. Ask for no confirmation and do not wait for a reply.
- If a proposal has no purpose at its first Planning turn or before a direct acceptance, write one from the proposal
  and the task request.
- When you present a proposal for acceptance, show its purpose with the `Assumed:` marks. The user's acceptance confirms
  the marks shown; an acceptance by policy confirms none.
- If the proposal belongs to a milestone, check the purpose against its goal by [Milestones](backlog.md#milestones).

### SDD adoption

1. For an authorized pickup, follow the `spec` skill's routing and [direct prerequisite check](../../spec-next/references/next-work.md#direct-unit-prerequisite-procedure).
   Require a matching SDD continuation and the `sdd-proposal` workflow.
2. Check `devkit spec proposal new --help` for `--from-queue`. If unavailable, stop before editing the request.
   In the shared procedure's isolated candidate at the observed base commit, use the `--from-queue` option of
   `devkit spec proposal new <slug>` with `--task-context JSON` for the verified continuation.
   Supply `--task-kind feature` or, for a defect, `--task-kind bugfix`. Omit creation and extension options.
   On refusal, preserve the source and report the blocker. Never fall back to an unbound draft or a generic bind.
3. Verify the same ID and directory, formal draft binding, original request, supporting files and `materials/pickup.yaml`
   against the published source. Preserve outgoing prerequisites and any ordering exception separately.
4. Publish through `shared-backlog` before Planning or direct acceptance. On retry, search the published history for the
   `Request-Change` identifier of your candidate commit, as that instruction describes. Reuse a found change, and stop
   and report on a competing claim. If the candidate is gone, reuse only an adoption whose
   `materials/pickup.yaml` matches your original proposal ID, source revision and task identity.
   Adoption claims nothing: the task that first publishes `plan-<slug>` claims the draft.
5. Apply the [split screen](backlog.md#size-estimates-and-the-split-screen) and the normal SDD gates.
   At handoff verify the pickup record in dated materials.

## 2. Formal bundle layout and frontmatter

```text
docs/work/proposals/PROP-{slug}/
├── proposal.md            # (Required) purpose, background, hypothesis, spike questions, non-goals
├── target-docs.md         # (Recommended) Living Spec changes and rule drafts (`--with-target-docs`)
├── decisions/             # (Optional) preliminary decision records (PADR-{slug}.md ...)
└── materials/             # (Optional) on-demand research, benchmarks, external surveys
```

- `proposal.md` frontmatter: `devkit spec proposal new` writes it and `.devkit/managed/development/templates/proposal.md`
  annotates the fields. `planning_effort` / `dev_effort` are non-authoritative hints ([effort](effort.md)); `handoff`
  returns `dev_effort`, and the applied effort is recorded only on `worker-NN.yaml` envelopes, never copied to `spec.md`.
- `materials/` Markdown: name it `{YYYYMMDD}-{slug}.md` with `id: MAT-<slug>`, `created_at` and H1 `# [MAT-<slug>] <title>`; recommended, not checked (`RULE-spec-format` skips `materials/`). Non-Markdown files need no metadata. Cite research retained under `docs/decisions/materials/` by its `MAT-<slug>` ID in a code span, never copied into `materials/`.
- `target-docs.md`: what the Living Spec changes (`proposal.md` holds the why): a rule draft for each rule of a capability or invariant document the proposal adds or changes, removed rules, new or retired documents, non-rule sections, use cases, Screens, architecture, decisions, conventions and before/after comparisons; its `targets` list every Living Spec file the proposal changes. Planning changes neither capability nor invariant documents. Recommended for `size: M/L` or expected Living Spec structural changes; required when the proposal adds or changes such a rule. Scaffold it with `devkit spec proposal new <slug> --with-target-docs`; if the bundle already exists, run that command with no other option to add only `target-docs.md`.
- `size`: an advisory estimate that gates nothing; anyone may revise it ([size estimates](backlog.md#size-estimates-and-the-split-screen)).
