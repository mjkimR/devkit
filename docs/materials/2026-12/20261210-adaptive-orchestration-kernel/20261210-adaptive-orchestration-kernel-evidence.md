# Evidence for PROP-adaptive-orchestration-kernel

Head-pinned at worktree HEAD `c5cdc5a8c` (devkit) and read-only reads of g-foundation at `7466cd1` and
g-workshop-mercenary on 2026-12-10. Sources: historical Git `df85a79977d40449ac4bbc399a53718182e03bb9:docs/proposals/PROP-adaptive-orchestration-kernel/envelopes/scout-01.yaml` (devkit inventory), historical Git `df85a79977d40449ac4bbc399a53718182e03bb9:docs/proposals/PROP-adaptive-orchestration-kernel/envelopes/scout-02.yaml`
(g-producer and consumer), historical Git `df85a79977d40449ac4bbc399a53718182e03bb9:docs/proposals/PROP-adaptive-orchestration-kernel/envelopes/scout-03.yaml` (SDD orchestration contrast).

## 1. devkit adaptive-dev today

| Surface | Contents | Consumer use |
| --- | --- | --- |
| `adaptive-dev` bundle 0.1.7 | 11 assets: `adaptive-dev` skill (6 references, 5 skill-local overlays: architect, builder, documenter, qa-tester, reviewer), `adaptive-import` skill, `agent-asset-conversion` playbook (5 references), `adaptive-dev-pointer` guidance, `current-context-template`, 6 subagents (swarm-planner, swarm-worker, swarm-verifier, product-clarifier, product-researcher, usage-reviewer); presets `core`, `agents`, `import` | None installed in any reviewed repository |
| `devkit adaptive assignment` (`new`, `verify`, `close`, `list`) | Feature `assignment`: 937 source LOC in 18 files; 1,093 LOC for the whole package; tests 2,224 LOC of which ~690 assignment tests | No ledger anywhere; only `tests/e2e/smoke.sh:317` runs it |
| Approach value | `devkit_dist.features.project.models.development`: `sdd` or `adaptive-dev`; read by spec applicability and guidance text; no sync or hook branch | Used by the consumer |

- The ledger records dirty-at-assign paths and audits changed paths (`services/operations.py:172`,
  `services/verification.py:24-26,89`) on `devkit_core` `dirty_paths`/`changed_paths` and
  `devkit_docs.utils.paths.covers`: the same job g-producer's `wave_boundary.py` does statelessly.
- `CAP-DLV-adaptive-development` has 45 rules (none `[planned]`); `CAP-DLV-adaptive-assignments` has 14.
- Inbound Living Spec references: `ARCH-05-1-containers`, `ARCH-05-2-components`, `ARCH-07-deployment`,
  `ARCH-04-2-delivery-policy`, `CAP-DLV-deep-research`, `CAP-DLV-sdd-baseline-adoption`,
  `CAP-DIST-sync-and-transactions`, `CAP-DOCS-volatile-remarks`, `CAP-HARN-agent-guidance`, `UC-advance-an-idea`,
  `UC-import-third-party-agent-assets`, `OPS-assignment-attention-routing`, `ARCH-05-3-command-plugins`,
  `ARCH-08-1-agent-output`, `CAP-ADV-agent-advisory-protocol`; text mentions in `docs/development/reference/adaptive.md`,
  `guides/INSTALL_GUIDE.md`, `guides/install/*.md`, `README.md`, package READMEs.
- Repository wiring: `pyproject.toml:41,87`, `uv.lock`, `.devkit/architecture.toml:177-186`, `scripts/_lib.sh:60`,
  `scripts/affected_tests.py:80`, `scripts/releases/pending.json`, `tests/e2e/smoke.sh:54,227,238,317`,
  `tools/devkit-dev/tests/integration/test_bundle_citations.py:15,30`.
- No bundle-to-bundle dependency exists in the manifest (`CAP-DIST-manifest-spec`); a domain bundle builds on
  another only by the project selecting both, or by a wheel requirement.
- `devkit docs list --file PATH` (`CAP-DOCS-document-lookup`) maps one path to documents by frontmatter
  `entrypoints`, without SDD records; it reports nothing for an uncovered path (for example
  `packages/devkit-dist/src/devkit_dist/features/project/models/development.py` has no owner).

## 2. g-producer (g-foundation `g_producer` bundle 0.9.1)

Hub-and-spoke: the producer is the only writer of the resume record and evidence index; roles return text; no peer
messaging (`references/development.md:56,71,74`).

| Part | Class | Lift form |
| --- | --- | --- |
| `scripts/wave_boundary.py` `snapshot`, `plan-check`, `audit` (276 LOC) | Neutral core; `.tscn`/`.tres` flag and `--forbid-manual-uid` are Godot | Kernel CLI `devkit adaptive boundary`; Godot parts become domain checks |
| `scripts/check_handoff_links.py` (180 LOC): six headings plus relative-link/anchor check | Neutral; Godot URI schemes and materials layout are domain | Kernel `devkit adaptive context check`; links through `RULE-markdown-link` |
| Subagents production-planner, implementation-worker, implementation-reviewer, production-documenter, production-interviewer | Neutral contracts with Godot items | Kernel role overlays on docs-bundle subagents; Godot items become domain overlays |
| play-critic, build-critic; references play-evidence, production-process; phase table and play checkpoints | Domain | Stay in g-foundation, plugged in through extension points |
| references development (waves, tiers), resume (six-section record), documents (kind routing) | Mostly neutral | Kernel references and capability rules |
| reframe, backlog-hygiene (`check_backlog.py`) | Neutral mechanism, not orchestration | Stay in g-foundation (out of scope here) |

Defects and recurring costs observed:

- `fnmatch` write paths cross `/` (`wave_boundary.py:77-90`): a boundary is wider than it reads.
- A base merge into a running slice attributes every merged file to the worker
  (`specs/2026-12/20261207-producer-serial-slices/envelopes/review-01.yaml:10`); `development.md:53` patched it with
  a re-snapshot instruction.
- The producer skill is at its 12 KiB budget (12,283 bytes; 16 commits; open feedback
  `producer-skill-budget-exhausted`): domain and orchestration text compete for one file.
- Repeated patches: evidence-index layout (e2a29f1, 272c344, open `producer-flat-index-mentions`), probe output
  location (open `reviewer-probe-output-in-worktree`), base-merge wording (540b1cb, 91159a1, 593e4a7).
- Verification is already tiered: per slice scoped checks; per wave combined suite plus combined-diff review; play
  checkpoints and milestone gate (`SKILL.md` Step 5; `development.md:17-21,60-75`). Deterministic tools: the two
  scripts, `check_backlog.py`, `devkit rules check`, `devkit game shot|play-probe`.
- Document sync is an LLM audit (`docs-code-sync`) with kind-based routing and no changed-path mapping.
- `delivery-core` `delivery-checks.md` duplicates the tier procedure and is not referenced by g-producer.

Consumer (g-workshop-mercenary): approach `adaptive-dev`; installed g-producer 0.4.0 (source is 0.9.1) without the
scripts; `.devkit/adaptive-dev.md` last changed at 228adea with 125 commits since; no devkit adaptive asset and no
ledger.

## 3. SDD orchestration contrast

- `devkit spec worker inspect` and `devkit spec wave check` require a unit directory, envelopes or `tasks.md`
  (`packages/devkit-spec/src/devkit_spec/features/worker/usecases/inputs.py:106-125,197-210`); devkit-adaptive may not
  import devkit_spec. The generic primitives (`dirty_paths`, `changed_paths`, `is_ancestor`) are in `devkit_core.core`.
- The docs bundle's `implementer`, `reviewer`, `scout`, `role-worker` subagents and `orchestration` skill carry no
  spec context (`ADR-generic-subagents-in-docs-bundle`) and accept role files: kernel roles fit as overlays.
- `ADR-wave-check-tiers`: fast tier between waves (declared exits, lint, types, affected tests, touched e2e files),
  complete verification at the final wave, declared red handoffs only. Its red-handoff ledger lives in `tasks.md`,
  which a record-free kernel does not have.
- Evidence of hub-only files in devkit itself: `FB-leaf-uv-run-relocks-reserved-lockfile` (a leaf relocked a lockfile
  reserved to the orchestrator).
