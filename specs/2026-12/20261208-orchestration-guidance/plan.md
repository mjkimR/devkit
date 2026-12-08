---
id: PLAN-orchestration-guidance
spec: SPEC-orchestration-guidance
---

# Technical Plan: `SPEC-orchestration-guidance` Orchestrator guidance for every installation

## 1. Constitution & Invariant Review

- `ADR-orchestration-stance-as-docs-skill` and `ADR-skill-context-prerequisite-switch` (accepted with this slug) set
  the home, activation and switch; this plan implements them without a new decision.
- `CAP-DIST-workspace-ownership` **Host guidance block (root `AGENTS.md`)** changes in its context sub-bullet only; the
  replacement is the accepted draft in `PROP-orchestration-guidance-target`. `CAP-DIST-agent-projections`,
  `CAP-DIST-context-and-playbooks` and `CAP-DIST-manifest-spec` change as drafted there.
- `CAP-DLV-adaptive-development` **Coordinator-led delegation** is replaced by its draft, keeping its slug.
- Architecture: no new feature edge (`.devkit/architecture.toml` unchanged); the switch is parsed, applied and
  rendered inside `devkit_dist.features.distribution`. `docs/architecture/` is not touched; `ARCH-08-2-resource-taxonomy`
  defers the prerequisite's scope to `CAP-DIST-context-and-playbooks` and stays true.
- Bundle self-containment (`agent-asset-writing`): the new skill and the citations name no authoring-repository
  document ID. Citing the `docs` managed path from spec and adaptive-dev follows the existing precedent of spec citing
  `.devkit/managed/docs/templates/`; `docs` is auto-selected with `core` as its default preset.

## 2. Architecture Overview & Impact

| Component | Change |
| --- | --- |
| `devkit_dist.features.distribution.services.bundles.manifest` | `Asset.context_prerequisite: bool = True`; `_asset` accepts the key on skills only, as a boolean, else `BundleError` (`BUNDLE_INVALID`) |
| `devkit_dist.features.distribution.services.installation.inventory` | `_BundleInventory.add` leaves opted-out skills out of `context_files` (managed copy and every projection follow) and records them in a new `Inventory.context_exempt` set filled only inside the `requires_context` branch; `context_bundles` stays unconditional |
| `devkit_dist.features.distribution.services.installation.guidance_block` | `render(..., context_exempt: bool = False)` appends ` A skill without a context prerequisite needs no load.` to the context line only in the context-bundles form |
| `devkit_dist.features.distribution.usecases.sync` | `_render_block` passes `bool(inventory.context_exempt)`; sync, `sync --check` and status share it |
| `devkit` bundle `instructions/resource-kinds.md` | one bundle-author line on `context_prerequisite = false` |
| `docs` bundle | `skills/orchestration/SKILL.md` and its `[[assets]]` entry in `[presets.core]` with `context_prerequisite = false` |
| `spec` bundle | `spec-orchestrate`, `spec-delegate`, `planning-worker`, `development-worker` cite the managed path with a precedence sentence; generic restatements go |
| `adaptive-dev` bundle | constitution delegation line and `adaptive-dev` step 5 cite the skill as base |
| Companions | `packages/devkit-docs/README.md`, `guides/install/bundle-recommendations.md` |

Restatement scan on base `f5a816c0e` (re-run of `MAT-orchestration-layer-map` §3; `PROP-wave-verification-tiers`
has not landed its Development, so no new lines exist):

- `planning-worker` step 3 and `development-worker`'s nested-role line: "before you rely on its result or end the
  turn" becomes "before you end the turn".
- `planning-worker` "Run read-only scouts concurrently for independent questions": the generic concurrency goes; the
  ordering of scouts before the challenger and UX review stays.
- `spec-orchestrate` "Split by dependency order, conflicting files and independent verification": the generic
  "conflicting files" split goes to the base; the horizon evidence rule stays. "Keep one conversation line per unit"
  stays as the spec field list (slug, activity, stage, worker state), which is a layer addition.
- `spec-delegate` "Give a projected role only the payload ... not the main session's narrative": the generic tail
  goes; "only the payload" stays as the role-isolation rule.
- Adaptive constitution line 11 and skill step 5: "actively delegate useful separable work" goes to the base; the
  adaptive-specific retention and `references/delegation.md` pointer stay.

Not edited (owned by `PROP-wave-verification-tiers` or layer additions): `spec-orchestrate`'s between-wave
verification paragraph, its recovery reference, the wave journal, the implementer payload, the Host → worker → leaf
limit and the lens-leaf lines.

## 3. Component & Interface Design

```python
@dataclass(frozen=True)
class Asset:
    ...
    invocation: str = "auto"
    context_prerequisite: bool = True  # False omits the context-loading prerequisite (skills only)
```

`bundle.toml`:

```toml
[[assets]]
id = "orchestration"
kind = "skill"
source = "skills/orchestration"
context_prerequisite = false
```

Errors: `<id>: only skill assets declare context_prerequisite` and `<id>: context_prerequisite must be a boolean`,
both `BundleError` (`BUNDLE_INVALID`, exit `2`), raised in `load_bundle` before any write, so `devkit bundle
validate`, discovery and sync share them. A project override of the skill's files cannot change the value: overrides
replace asset files, never `bundle.toml`, and the skip keys on the upstream entry path.

Root block context line (mixed form, one opted-out skill in a named bundle):
`... once per agent context and again after context loss: `docs`, `spec`. A skill without a context prerequisite needs no load.`

## 4. Storage & State Management

No persisted format changes: the switch lives in the managed `bundle.toml` copy and the deployed bytes;
`.devkit/installation.json` records the deployed files' hashes as before. This repository's own sync rewrites the
managed `AGENTS.md` block, adds `.claude/skills/orchestration/SKILL.md` (and `.agents/skills/orchestration/SKILL.md`
for selected `.agents` hosts) and updates `.devkit/installation.json`; each tracked output is recorded.

## 5. Error Handling & Edge Cases

- An opted-out skill in a bundle without context sources: nothing to omit, no exempt record, no sentence.
- An opted-out skill that is not selected (preset excludes it): not in `chosen`, no record, no sentence.
- Design, domain and operations: `DESIGN-spec-wave-execution` and `OPS-spec-wave-recovery` cover wave verification
  and recovery, which this spec leaves alone, and do not mention delegation or parallel launch;
  `DOMAIN-bundle-selection-and-installation` names no individual skill. No other design, domain or operations
  document covers agent guidance assets. Unaffected.

## 6. Verification & Test Plan

| AC | Test |
| --- | --- |
| AC-01 | `packages/devkit-dist/tests/integration/features/distribution/test_skill_invocation.py` |
| AC-02, AC-03 | `packages/devkit-dist/tests/integration/features/distribution/test_guidance_block.py` |
| AC-04, AC-05 | `packages/devkit-docs/tests/integration/bundles/docs/` (registration, managed and projected copies, anchors, skill ids of every workspace bundle, `skills` in the marker scan) |
| AC-06 | `packages/devkit-spec/tests/integration/bundles/spec/` (citation, precedence sentence, absence of the restatements, retained layer phrases) |
| AC-07 | `packages/devkit-adaptive/tests/integration/bundles/test_adaptive_dev.py` |
| AC-08 | `uv run devkit sync --check`, `uv run devkit generated check`, root block text; companion text by review |

Final tree: `just lint`, `just check`, `uv run devkit sync --check`, `uv run devkit generated check`,
`uv run devkit rules check`, `just test-affected --base f5a816c0e` (full fallback kept) and `just test-dist`.
