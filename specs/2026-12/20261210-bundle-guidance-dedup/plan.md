---
id: PLAN-bundle-guidance-dedup
spec: SPEC-bundle-guidance-dedup
---

# Technical Plan: `SPEC-bundle-guidance-dedup` Deduplicate bundle guidance across bundles

## 1. Constitution & Invariant Review

None. No architecture `MUST` changes. `ARCH-05-2-components` states that the app-uiux-improve bundle directory holds
its human usage guide, and `CAP-DLV-uiux-improvement` rule 1 and §4 name `bundle/README.md`; both are current-state
statements updated with the move. Bundles stay self-contained: no bundle links another bundle's assets.

## 2. Architecture Overview & Impact

- **devkit bundle** (`devkit-dist`): `content-snapshot` changes kind from instruction to playbook (a procedure for an
  occasional task, by the bundle's own asset-kind table), so `get-context devkit` stops listing it. The asset-kind
  content of `resource-kinds` folds into the `in-repo-bundle` instruction body, whose header already covers adding
  repository assets and deciding where they belong; the separate header leaves the always-loaded list. Reason over
  moving it to `authoring`: `authoring` is opt-in, and the auto-selected devkit bundle may not link an optional
  bundle, so a consumer without `authoring` would lose the table. The receipt-commit rule keeps the harness wording;
  the devkit constitution drops it. `docs/development/reference/distribution.md` and
  `guides/install/existing-repository.md` follow.
- **Generated guidance block** (`guidance_block.py`): one managed-files line replaces the bullet and the trailing
  marker note; the bundle line lists the bundles that need `get-context`. `CAP-DIST-workspace-ownership` rule 6 and
  the `ARCH-08-2-resource-taxonomy` block sketch, which own the block's content, follow; `CAP-HARN-agent-guidance`
  states no rendered line and stays. `devkit sync` re-renders this repository's `AGENTS.md` block.
- **spec bundle**: owners per rule; other locations point to them (intake items C1-C7). The owner of each is chosen by
  the leaf after reading the test pins, preferring the file the workflow-wide reference already is (`worker-records.md`
  for record formats, `spec-review-proposal` for accept/handoff, `references/playbooks.md` for the playbook guard).
- **docs bundle**: owners per procedure (intake items D1-D3); rule guides own mechanics, instructions keep pointers.
- **maintenance**: `docs-drift.md` §2 delegates link and CLI-invocation checks to `devkit rules check`.
- **starter**: the `review` skill restates the `review-flow` playbook's contract; the skill is removed and the playbook
  kept, because the playbook carries the fuller procedure with completion criteria and sync still projects its
  generated entry skill, so the example still demonstrates skill projection. The `CAP-DIST-manifest-spec` examples
  name hypothetical bundles and stay; the `CAP-DIST-sync-and-transactions` receipt example names the real starter
  bundle and shows its `review-flow` playbook.
- **app-uiux-improve**: the 15.6 KB human guide moves to `guides/bundles/app-uiux-improve.md`, beside the repository's
  other human guides under `guides/`, so the bundle tree holds only deployed assets.

## 3. Component & Interface Design

No command, API or record interface changes. Manifest changes: devkit `bundle.toml` (`content-snapshot` kind
`playbook`, `resource-kinds` removed from assets and the `core` preset) and starter `bundle.toml` (`review` skill
removed from assets and the `daily` preset).

## 5. Error Handling & Edge Cases

- A consumer with an override of `devkit:resource-kinds` or `starter:review` sees sync report it as an orphaned
  override, as for any removed asset. An override of `devkit:content-snapshot` made while it was an instruction is
  dropped without a notice when the asset changes kind, because orphan detection keys on the asset ID; such a
  consumer removes the override (`devkit override remove devkit:content-snapshot`) before upgrading and recreates it
  for the playbook. A sync notice for re-kinded overrides is an engine change outside this spec. This repository has
  no such override.

## 6. Verification & Test Plan

- Per task: the package tests named in each task's `_Exit-Check:`; pinned wording changes in the same task as its text.
- Combined tree (final wave): `just lint-check`, `just check`, `just test-affected` with its full fallback,
  `uv run devkit rules check`, `uv run devkit sync --check` and `git diff --check`.
- Context cost: byte sizes of `uv run devkit get-context <bundle>` for `devkit`, `harness`, `docs` and `spec`, and of
  each bundle's non-Python sources, before and after.
