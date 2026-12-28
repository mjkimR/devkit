---
id: PLAN-feedback-followups
spec: SPEC-feedback-followups
---

# Technical Plan: `SPEC-feedback-followups` Feedback follow-ups of the 2026-12-11 batch

## 1. Constitution & Invariant Review

- The user-global advisory exception changes no decision: D1 of SPEC-dist-global-scope was accepted there and
  `CAP-DIST-global-scope#global-advisory-commands` and `CAP-DIST-context-and-playbooks` §1 already state it. The
  constitution records a changed decision as a new ADR with `supersedes`, so the missing record is a new ADR
  (ADR-user-global-advisory-invocation) superseding `ADR-keep-uv-run-as-the-agent-facing-devkit-invocation` in part,
  as `ADR-global-tool-dispatch-invocation` did for its own exception. Narrowing two sentences of
  `ADR-global-tool-dispatch-invocation` is a wording repair that names the other exception; its decision stays.
- `ARCH-08-1-agent-output` and `CAP-CLI-agent-cli-toolkit`: the target-docs addition reuses existing codes
  (`SPEC_PROPOSAL_EXISTS`, `ARGUMENT_INVALID`, `SPEC_PROPOSAL_IN_PLANNING`) and the `[PROPOSAL: ...]` sentinel; every
  refusal writes nothing.
- `ARCH-05-2-components`: no new package, feature, layer or feature edge. The closure helper stays in devkit-dist test
  support (`distsupport`).
- No conflict otherwise.

## 2. Architecture Overview & Impact

| Area | Change | AC |
| --- | --- | --- |
| devkit-dist test docstring | Name devkit-essential's `essential` bundle and `ADR-essential-delegation-package` | AC-01 |
| The Living Spec status simplification milestone (planned) | Three `sweep` playbook mentions become the `code-sweep` skill's docs drift area | AC-02 |
| spec bundle `spec-sync` skill | Step 2 example gains a waived target with `rationale:` | AC-03 |
| `distsupport.wheels` | Workspace dependency closure from `pyproject.toml` | AC-04 |
| six `test_installed_consumer.py` | Name only packages under test | AC-05 |
| devkit-spec `proposals` feature | `CreateProposalUseCase` existing-bundle branch | AC-06..AC-09 |
| `CAP-DLV-proposal-authoring`, `CAP-DLV-proposal-planning`, planning and proposals-catalog references | Describe the addition | AC-10 |
| `docs/decisions/` | New ADR; supersession notice; dispatch ADR wording | AC-11, AC-12 |

Sync outputs: editing the spec bundle sources regenerates the managed copies under `.devkit/managed/spec/` (and any
projection that copies them); the worker runs `devkit sync` and records the actual paths.

## 3. Component & Interface Design

### 3.1 Workspace dependency closure (`distsupport.wheels`)

```python
def workspace_closure(root: Path, projects: Iterable[str], *, exclude: Iterable[str] = ()) -> list[str]:
    """Return ``projects`` plus every workspace member their runtime dependencies reach, minus ``exclude``."""

def workspace_wheels(root, projects, out_dir, *, cache, env=None, exclude=()) -> list[Path]:
    """Build the closure of ``projects`` (workspace_closure) into ``out_dir``."""
```

- Members come from the root `pyproject.toml` `[tool.uv.workspace] members` (globs expanded); each member's
  distribution name is its `[project] name`. Requirements are parsed with `packaging.requirements.Requirement` when
  available (else a name-prefix parse); only `[project] dependencies` are followed, markers ignored.
- Order: the requested projects first in their given order, then added members in discovery (breadth-first) order;
  no duplicates. Unknown project directory or excluded name: `ValueError`.
- `workspace_wheels` keeps its signature and adds `exclude`; callers that already list the full set still work.

### 3.2 `new --with-target-docs` on an existing bundle

- In `CreateProposalUseCase.execute`, after `require_sdd` and slug normalization: when `with_target_docs` is true and
  `docs/proposals/PROP-<slug>/proposal.md` exists, take the add branch:
  1. Refuse with `ArgumentError` (`ARGUMENT_INVALID`, `[TARGET]` the option) when any creation-only argument was
     given: `title`, `target_area`, `milestone`, `task_kind`, `planning_effort`, `dev_effort`, `namespace`,
     `summary`, `supersedes`, `decomposed_from`, `needs_decompose`.
  2. Refuse with `ProposalInPlanningError` when `planning_branch_elsewhere(root, slug)` names a branch (as `padr`).
  3. Refuse with `ProposalExistsError` (`[TARGET]` the `target-docs.md` path) when it exists.
  4. Write `target-docs.md` from `_target_docs(slug, title, today)`, `title` read from `proposal.md` frontmatter
     (else the slug); roll back on failure.
  5. Return a `CreatedProposal` whose fields are read from the existing `proposal.md` (binding workflow, effort hints,
     namespace) and `target_docs` set; the CLI prints the same `[PROPOSAL: ...]` line and `[NEXT_CMD: ...]` rule.
- A bundle directory without `proposal.md`, a single-file proposal, or `new` without `--with-target-docs` keep the
  current `SPEC_PROPOSAL_EXISTS` refusal.

### 3.3 Decisions

- New `docs/decisions/2026-12/20261211-user-global-advisory-invocation.md` from the decision template:
  `supersedes: [ADR-keep-uv-run-as-the-agent-facing-devkit-invocation]`, outcome lines pointing to
  `CAP-DIST-global-scope#global-advisory-commands` and `CAP-DIST-context-and-playbooks` §1, a "Supersedes in part"
  clause limited to advisories of the user-global installation, and provenance D1 of SPEC-dist-global-scope.
- `ADR-keep-uv-run-as-the-agent-facing-devkit-invocation`: add the "Superseded in part by" notice for the new ADR in
  the form the document model and rules expect.
- `ADR-global-tool-dispatch-invocation`: the two sentences name both exceptions.

## 4. Error Handling & Edge Cases

- Closure cycles terminate (visited set). A requirement on a non-member is skipped.
- The add branch validates everything before the single write; a write failure removes the partial file.

## 5. Verification & Test Plan

- AC-01, AC-02: `rg` checks of 4.AC; `uv run --frozen pytest packages/devkit-dist/tests/integration/features/distribution/test_guide_bundle.py`.
- AC-03: `uv run devkit sync` then `uv run devkit sync --check`; spec bundle integration tests that read spec-sync, if
  any, through `just test-affected`.
- AC-04: new `packages/devkit-dist/tests/integration/features/distribution/test_wheel_closure.py` on a temporary
  workspace (closure, order, exclusion, cycle, unknown name).
- AC-05: `just test-e2e` for the six installed-consumer files (`just test-affected --tier e2e` selects them).
- AC-06..AC-09: integration tests in `test_proposal_scaffold.py` (use case) and `test_proposal_cli.py` (exit codes,
  advisory codes, byte-identical files).
- AC-10..AC-12: `uv run devkit rules check`; review.
- Whole change: `just lint-check`, `just check`, `uv run devkit rules check`, `uv run devkit sync --check`,
  `just test-affected` (full fallback kept), `just test-dist` (devkit-dist test support changes).
