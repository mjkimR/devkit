---
id: FB-spec-templates-only-preset
title: devkit-spec offers no templates-only selection for an adaptive-dev repository
scope: repo
kind: change-request
category: missing-capability
target: packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/bundle.toml
origin: user
severity: workaround
recurring: false
status: dismissed
created_at: 2026-12-11
---

# [FB-spec-templates-only-preset] devkit-spec offers no templates-only selection for an adaptive-dev repository

## 2. Suggestion / Change Request (suggestion, change-request)

- **Current Procedure**: An adaptive-dev consumer repository keeps the `spec` bundle installed only to get its spec and
  document templates. The bundle declares a single preset, `core` (`default_preset = "core"`), which selects the
  `templates` asset together with the SDD skills, guidance, workflows, roles and the `triage`, `decomposer`,
  `git-operator`, `development-worker` and `planning-worker` subagents. Selection is preset-based (`Selection.presets`),
  so the consumer cannot take the templates alone.
- **Proposed Procedure**: Add a selection the consumer can choose at install, for example a `templates` preset in the
  spec bundle manifest that selects only the `templates` asset (or an equivalent feature flag), so an adaptive-dev
  repository gets the spec and document templates without the SDD workflow assets and subagents.
- **Expected Benefit**: An adaptive-dev repository no longer projects SDD guidance, skills and agents it does not use;
  less always-loaded text and fewer unused agents for its sessions.
- **Cost & Risk**: Templates that reference SDD skills or role files would point at assets the preset does not
  install; the preset's asset set needs a check that it is self-contained. One more preset to keep in step with the
  manifest.
- **Attempted**: Hypothesis; the manifest and selection model were read, no preset was tried.

## Diagnostic Details

- **Reproduction**: Install the `spec` bundle with its default selection in an adaptive-dev repository, run
  `devkit sync`, and list the projected skills and subagents.
- **Expected / Actual**: Expected a way to receive only the templates; actual: the only preset, `core`, projects the
  full SDD asset set and subagents.
- **Versions**: revision 1e8142848 (main).
- **Conditions**: Consumer repository on `configuration.development.approach = adaptive-dev` that uses the spec
  templates only.
- **Workarounds Attempted**: Keep the full `core` preset and ignore the unused projections.
- **Related Assets**: `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/bundle.toml` (`[presets.core]`,
  asset `templates`); `packages/devkit-dist/src/devkit_dist/features/project/models/receipt.py` (`Selection`);
  `CAP-DIST-manifest-spec`.

## Evidence

```text
bundle.toml: default_preset = "core"; the only preset table is [presets.core], whose assets list starts with
"templates", "roles", "spec-pointer", ... and the spec-* skills; subagent assets subagents/triage.md,
decomposer.md, git-operator.md, development-worker.md, planning-worker.md.
Selection model: Selection(agents, presets) - no per-asset selection.
Consumer state: adaptive-dev repository with the spec bundle installed for its templates; SDD guidance and
subagents are projected but unused.
```

## Disposition

- **Disposition**: Dismissed (user decision): the spec bundle's only template is `templates/proposal.md`, and document templates come from the docs bundle; an adaptive-dev project opts out with `[presets] spec = false` or by not installing devkit-spec. Reopen if a consumer needs `proposal.md` without the rest of the spec bundle.
