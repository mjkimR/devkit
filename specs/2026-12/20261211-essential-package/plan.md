---
id: PLAN-essential-package
spec: SPEC-essential-package
---

# Technical Plan: `SPEC-essential-package` Extract devkit-essential Subagents and Core Explicit Workflow Skills

## 1. Constitution & Invariant Review

- `ADR-essential-delegation-package` (accepted at handoff) supersedes in part `ADR-generic-subagents-in-docs-bundle`,
  `ADR-orchestration-stance-as-docs-skill`, `ADR-brief-only-moonshot-subagent`, `ADR-maintenance-sweep` and
  `ADR-adaptive-dev-distribution`; every changed capability clause below follows its Decision Outcome, so no further
  ADR is needed. The stop-and-report clause of `ADR-generic-subagents-in-docs-bundle` stays.
- `ARCH-05-2-components`: a content wheel owns its regular package (`devkit_essential`), declares no runtime
  dependency, and `.devkit/architecture.toml` declares it with `kind = "content"` and a `bundles` data root; no
  feature, layer or feature edge is added.
- `CAP-DIST-in-repo-bundles#snapshot-source` already refuses a provider with runtime dependencies; the catalog pin
  makes the catalog an unsupported snapshot input with no rule edit (target-docs bounded reason).
- `AGENTS.md` invariants: devkit-dist imports no devkit-agt, and the essential wheel imports nothing, so
  `just test-dist` keeps passing; devkit-dist sources stay excluded except the config template help line.
- No architecture `MUST` changes: the search of `docs/architecture/` for `orchestration`, `generic subagent`,
  `maintenance` and `docs:core` found only descriptive placement lines (`ARCH-04-1-ecosystem-boundaries`,
  `ARCH-04-delivery-strategy`, `ARCH-05-1-containers`, `ARCH-05-2-components`, `ARCH-07-deployment`), all updated in
  place.

## 2. Architecture Overview & Impact

| Component | Change |
| --- | --- |
| `packages/devkit-essential/` (new) | Content wheel `devkit-essential` 0.1.7, `dependencies = []`, entry point `essential`; bundle `essential` with presets `subagents` (5 subagents + `orchestration` document) and `skills` (5 user-invoked skills); integration tests under `tests/integration/bundles/essential/`. |
| `packages/devkit-docs/` | Bundle loses the 5 subagents and the `orchestration` skill (keeps `roles/doc-writer.md`); requires `devkit-essential==0.1.7`; generic-subagent, moonshot and orchestration tests move to devkit-essential; installed-consumer e2e expects the essential layout. |
| `packages/devkit-spec/`, `packages/devkit-adaptive/` | Base-stance citations become `.devkit/managed/essential/orchestration.md`; "docs bundle's generic subagent" text becomes `essential`; milestone completion offers `code-sweep`; tests follow. |
| `packages/devkit-catalog/` | `maintenance` bundle, entry point, data root and tests removed; requires `devkit-essential==0.1.7`; delegation references and README name `essential` as the `role-worker` source. |
| `packages/devkit-dist/.../installation/config.py` | Config template help example `"essential:scout"`. |
| `packages/devkit/tests/` | Parity and affected-test fixtures follow the moved paths. |
| Root wiring | `pyproject.toml` (pyright `extraPaths`, pytest `testpaths`, `[tool.uv.sources]`), `uv.lock`, `scripts/_lib.sh` short name `essential`, `tests/e2e/smoke.sh` wheel and bundle sets, `tools/devkit-dev/tests/integration/test_bundle_citations.py`. |
| Living Spec | New Essential Bundle capability `docs/capabilities/distribution/CAP-DIST-essential-bundle.md`; every target of `PROP-essential-package-target`. |

New dependency edges: devkit-docs → devkit-essential and devkit-catalog → devkit-essential (exact pins), the only way
to keep `role-worker` present beside every consumer with no fallback (decision 4).

## 3. Component & Interface Design

```text
devkit-docs ──==0.1.7──▶ devkit-essential ◀──==0.1.7── devkit-catalog
devkit-spec, devkit-adaptive ──▶ devkit-docs (transitive essential)
```

Bundle manifest (normative shape):

```toml
schema = 1
name = "essential"
version = "0.1.7"
default_preset = "subagents"
auto_select = true

# assets: role-worker, scout, reviewer, implementer, moonshot (kind = "subagent", source = "subagents/<id>.md");
# orchestration (kind = "document", source = "orchestration.md");
# orchestrate, decision-brief, code-sweep, review-triage, polish-skill
#   (kind = "skill", source = "skills/<id>", invocation = "user", context_prerequisite = false)

[presets.subagents]
assets = ["role-worker", "scout", "reviewer", "implementer", "moonshot", "orchestration"]

[presets.skills]
assets = ["orchestrate", "decision-brief", "code-sweep", "review-triage", "polish-skill"]
```

- **Stance document**: `orchestration.md` holds `# Orchestration stance`, then `## Who orchestrates` and `## Stance`
  with the current `docs:orchestration` bullets verbatim. `skills/orchestrate/SKILL.md` repeats the text from
  `## Who orchestrates` to the end byte for byte, then adds `## Roster`, `## Routing` and `## Boundaries`
  (AC-08). A test compares the two (spec assumption 1).
- **Subagent descriptions**: the purpose sentence stays; at most two sentences add selection and brief inputs
  (AC-04). Host blocks are unchanged.
- **Skills**: directory form, each `SKILL.md` a router with relative links to `references/` and `roles/`, every file
  at most 12288 bytes (`RULE-skill-document-size`). `code-sweep` merges the catalog sweep (verified findings,
  priorities, decision round, report, managed-file protection, measurement protocol, CLI usage classes, native test
  checks, docs drift without spec) with the external areas (`mcp-surface`, `docs-compress`, `docs-split`, AI-slop
  cleanup); `cleanup` merges `refactor` and `code-cleanup`. Absorbed skills are scrubbed (decision 8).
- **Role keys and overrides**: `essential:<subagent>` and `.devkit/overrides/essential/subagents/<subagent>.md`;
  `docs:<subagent>` fails with the existing `expected a common subagent contract in the selected bundle` error.

## 4. Storage & State Management

- Managed paths move from `.devkit/managed/docs/subagents/` and `.devkit/managed/docs/skills/orchestration/` to
  `.devkit/managed/essential/subagents/` and `.devkit/managed/essential/orchestration.md`. Projected subagent paths
  are unchanged; the projected `orchestration` skill is removed. The receipt (`.devkit/installation.json`) records
  the new owner; a spike on the base tree showed one `devkit sync` transfers ownership with no conflict (AC-06).
- This repository's own sync output is `.devkit/installation.json` (the only tracked sync output).

## 5. Error Handling & Edge Cases

- A selection `essential = ["skills"]` deploys no subagent; delegating skills stop and report the missing subagent.
- `essential = false` removes the subagents and the stance document; spec and adaptive reads of the stance then find
  no file, the accepted consequence of `ADR-essential-delegation-package`.
- A leftover `maintenance` selection fails `devkit sync` with the existing selection error whose fix is
  `devkit remove maintenance`; no new handling.
- A `[subagents.roles."docs:<subagent>"]` key fails as AC-05 states.

## 6. Verification & Test Plan

| AC | Proof |
| --- | --- |
| AC-01 | `packages/devkit-essential/tests/integration/bundles/essential/test_essential_bundle.py`; `tests/e2e/smoke.sh` (CI consumer smoke) |
| AC-02, AC-05 | `test_essential_bundle.py`, `test_generic_subagents.py` (moved) |
| AC-03 | `test_essential_bundle.py` (stance wording, scope) |
| AC-04 | `test_generic_subagents.py`, `test_moonshot_subagent.py` (moved) |
| AC-06 | `test_one_sync_upgrade.py` |
| AC-07, AC-08, AC-09 | `test_skills_preset.py`, `test_orchestrate_skill.py`, `test_explicit_skills.py` |
| AC-10 | `test_code_sweep.py` |
| AC-11, AC-12 | `packages/devkit-catalog/tests/integration/bundles/test_bundles.py`, `test_role_worker_source.py`, delegation tests |
| AC-13 | `packages/devkit-spec/tests/integration/bundles/spec/test_orchestration_base.py`, `test_adaptive_dev.py`, `test_parity.py`, a source search |
| AC-14 | `packages/devkit-spec/tests/integration/bundles/spec/test_milestone_completion_guidance.py` |
| AC-15 | `just test-dist` |
| AC-16 | `uv run devkit rules check` |

Final checks: `just lint-check`, `just check`, `just test-affected`
without suppressing its full fallback, `just test-dist`, `uv run devkit rules check`, `uv run devkit sync --check`.
