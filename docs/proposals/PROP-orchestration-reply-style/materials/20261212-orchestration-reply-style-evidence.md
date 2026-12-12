# Orchestration reply evidence

Rechecked at `567d14f8c395868c6a85494da845d0b52c942098`. This comparison is the planner's. The user settled
the placement, removal and retained language mechanism, so no open structural fork called for a separate design.

## Alternatives

| Option | Immediate cost | Recurring cost and reversibility |
| --- | --- | --- |
| Minimal pointer edit | One text edit and its deployment checks | Keeps the instruction and indirect read. Easy to revert locally. Cannot meet clean retirement or global eligibility. |
| Retain an unpointed skill alongside the stance | Add stance and adapt the skill tests | Two locations for reply policy and their future updates. Keeps the external selection but violates direct retirement. |
| Stance with direct retirement | Remove the package resource, update selection, tests and guides | Byte comparison keeps one owner. Consumers must remove a deployed selection. A later release cannot restore their choice locally. |

The explicit retirement constraint resolves the structural tradeoff. Q1 and Q2 concern user preference. Both
ordinary layouts cost a text change and a check. Both language options are static. None preserves a configurable
conversation default. Reversing these wording choices requires editing the same stance pair and tests.

## Reach and tests

- `bundles/devkit-catalog/src/devkit_catalog/response_style/bundle/bundle.toml:1-19` declares the template input,
  skill and pointer. `AGENTS.md:62` shows the deployed instruction. `CAP-DIST-global-scope#global-eligibility`
  excludes guidance. The essential manifest at
  `bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/bundle.toml:40-55,89-93` separates the
  unprojected document from the user-invoked skill. `ADR-essential-delegation-package` limits its reach.
- `spec-delegate` and `spec-orchestrate` read the stance before delegation, as does `adaptive-dev` at its step 6.
  The dispatcher instead has required fields in
  `extensions/devkit-dispatch/src/devkit_dispatch/bundles/orchestrate_codex/bundle/skills/orchestrate-codex/SKILL.md:135-144`.
  Workers receive the stance too. Existing scope and byte parity tests are in
  `bundles/devkit-essential/tests/integration/bundles/essential/test_essential_bundle.py:137-166` and
  `bundles/devkit-essential/tests/integration/bundles/essential/test_orchestrate_skill.py:35-40`.
- `bundles/devkit-catalog/tests/integration/bundles/test_bundles.py:43-92` contains the removal precedent and
  the deployment checks to replace. `tests/e2e/smoke.sh:357-398` mixes installed inventory, lazy Jinja import
  and a live add/remove cycle. Preserve discovery and lazy import independently.
- `packages/devkit-dist/tests/integration/features/distribution/test_local_config.py:38-46,290-313,417-451`
  creates test manifests, including `style` for inheritance. The snapshot fixture in
  `packages/devkit-agt/tests/integration/features/rules/engine/test_project.py:432-440` writes only ignored config.
  Neither needs catalog discovery. In contrast,
  `packages/devkit-spec/tests/integration/bundles/spec/test_maintained_inventory.py:16-30` uses installed bundles.

## Installation and compatibility

The scout found that explicit removal handles a missing package. A further check of
`packages/devkit-dist/src/devkit_dist/features/distribution/services/installation/config.py:258-284` shows that a
receipt alone keeps a missing provider selected. Deleting the preset after upgrade cannot be the general recovery
instruction. `packages/devkit-dist/src/devkit_dist/features/distribution/usecases/commands.py:273-322` deselects
during sync and reports retained overrides. `CAP-DIST-workspace-ownership` also protects edited files and the
managed block. Test the clean case separately from ownership conflicts. This was a source review, with no live
removal or personal-file inspection.

`.devkit/installation.json:575-590,3042-3044` identifies deployed paths and selection. `.devkit/architecture.toml:211`
classifies the catalog data root. `scripts/releases/pending.json:120,686,861` records release evidence, outside
the live inventory. `ARCH-07-deployment` §1 and the release procedure in `docs/development/ci-cd.md:174-197`
place version changes in release preparation.

`ADR-configuration-language-and-rendering` independently names the retired consumer. `ADR-remove-mcp-surface`
has already superseded the MCP clauses. Actual approval copy reads the preference, for example in
`packages/devkit-spec/src/devkit_spec/features/delivery/usecases/native_plan_accept.py:208`.
`packages/devkit-dist/src/devkit_dist/features/distribution/services/bundles/templates.py:39-40` retains
the manifest input. No other production manifest in this checkout declares that inheritance.

## Architecture check

Searched `docs/architecture/` for `response-style`, `response_style`, `presentation.language`, `orchestration.md`,
the orchestration stance, `orchestrate` and `devkit-catalog`. Checked the matching ownership, dependency,
eligibility and deployment statements in `ARCH-04-1-ecosystem-boundaries`, `ARCH-05-1-containers`,
`ARCH-05-2-components` and `ARCH-07-deployment`. They specify generic stance placement, opt-in skills,
content packaging and exact pins. None requires this catalog entry or prescribes reply layout. No new dependency,
component or distribution behavior is needed.
