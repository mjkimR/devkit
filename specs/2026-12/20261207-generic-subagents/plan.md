---
id: PLAN-generic-subagents
spec: SPEC-generic-subagents
---

# Technical Plan: `SPEC-generic-subagents` Generic development subagents in the docs bundle

## 1. Constitution & Invariant Review

- `ADR-role-worker-subagent` places `role-worker` in the `devkit` bundle. The promoted
  `ADR-generic-subagents-in-docs-bundle` supersedes its placement clauses; `ADR-role-worker-subagent` gains only the
  "Superseded in part" line `RULE-decision-supersession` requires.
- `ARCH-04-1-ecosystem-boundaries` rule 1 and the devkit-docs and devkit-spec rows change: the distribution layer
  ships no development asset and devkit-docs owns the generic subagents. The ADR above covers that change.
- `CAP-DIST-agent-projections` rules **Shared role worker** and **Role-file procedure** are replaced by the rules
  drafted in `PROP-generic-subagents-target`; `CAP-DLV-delivery-roles` gains spec role-file rules.
- The `docs` bundle "introduces no SDD entry" (`CAP-DOCS-document-model`): no generic body loads spec context or
  names a spec path. The devkit-dist import boundary is untouched: the projection code does not change.
- No new feature edge: the workflow role code reads the receipt through `devkit_dist.features.project`, as today.

## 2. Architecture Overview & Impact

| Component | Change |
| --- | --- |
| `docs` bundle (devkit-docs) | Adds `subagents/{role-worker,scout,reviewer,implementer}.md`, a `roles` document asset with `roles/doc-writer.md`, and one conditional sentence in `instructions/document-writing.md` |
| `spec` bundle (devkit-spec) | Removes the `challenger`, `code-reviewer`, `reconcile-reviewer`, `ux-reviewer`, `scout` and `implementer` subagent assets; adds a `roles` document asset with one role file each; `spec-delegate` and `hosts.md` resolve a role file and its subagent |
| `devkit` bundle (devkit-dist) | Removes `role-worker`; keeps the four distribution instructions |
| Workflow role vocabulary (devkit-agt `features/workflow`) | Reads role files from receipt `document` assets; role entries carry an optional `subagent`; `[DELEGATE]` and the JSON `delegate` add it; `validate` reports role-file conflicts and unknown subagents |
| devkit-catalog | README note and the stop-cause text "a deselected `docs` bundle" in three orchestration references |
| This repository | `devkit sync` rewrites the projections, the receipt and the managed `AGENTS.md` block |

The docs additions and the spec and devkit removals land in one commit: two selected bundles shipping one subagent
name fail sync with `BUNDLE_CONFLICT` (`MAT-subagent-move-evidence` §2).

## 3. Component & Interface Design

```mermaid
flowchart LR
  WF["stage role: code-reviewer"] --> V["role vocabulary"]
  V -->|role file| RF[".devkit/managed/spec/roles/code-reviewer.md (subagent: reviewer)"]
  V -->|subagent asset| SA[".devkit/managed/docs/subagents/reviewer.md"]
  RF --> D["[DELEGATE: ... contract=role file subagent=reviewer]"]
```

### Generic subagents

Host blocks follow the table in `SPEC-generic-subagents` §5 (Proposed Design). Every generic source also declares
`x-git-actions: [read]`, which `spec-delegate` reads. Shared body sections:

- **Procedure**: read the named role file first and follow it; stop on a missing or unreadable file; without one the
  prompt is the assignment; act within stated boundaries; Markdown grants no tool or sandbox permission; wait for
  any child.
- **Precedence**: host tool block and fixed limits bind first; the role file and payload narrow boundaries and set
  return fields, never widen them; a payload contradicting the role file returns `needs_input`.
- **Fixed limit**: one line per variant (spec AC-02).
- **Return**: the role file's or prompt's fields, else status, result, evidence, assumptions and unverified areas.

### Role files

A role file is a Markdown file under a bundle's `roles/` source directory, shipped by a `document` asset with id
`roles` and landing at `.devkit/managed/<bundle>/roles/<role>.md`. Frontmatter: `role`, `subagent`, optional `skill`.
The body is the former subagent body (Procedure, Return), unchanged in substance.

### Role vocabulary (`features/workflow/repositories/project/roles.py`)

```python
@dataclass(frozen=True)
class RoleContract:
    path: str                    # workspace-relative contract or role file
    subagent: str | None = None  # the subagent that carries a role file; None for a full contract

@dataclass(frozen=True)
class RoleVocabulary:
    roles: dict[str, RoleContract]
    problems: tuple[WorkflowError, ...]  # ROLE_FILE_CONFLICT, ROLE_SUBAGENT_UNKNOWN

def discover_roles(workspace_root, roles_dir, receipt) -> RoleVocabulary | None
```

Resolution order, later entries replacing earlier ones for the same role:

1. Receipt `subagent` assets (asset id and declared `role`), as today. Their names form the subagent set.
2. Receipt `document` files at `.devkit/managed/<bundle>/roles/<name>.md` or
   `.devkit/overrides/<bundle>/roles/<name>.md` whose frontmatter declares an identifier `role` and `subagent`. A
   role file wins over a subagent asset of the same name. The same role from two bundles keeps the first in receipt
   order and reports `ROLE_FILE_CONFLICT`.
3. `<roles_dir>/<role>.md`: a full contract (joins the subagent set) unless its frontmatter declares `subagent:`,
   which makes it an overlay.

Every overlay whose `subagent` is outside the subagent set reports `ROLE_SUBAGENT_UNKNOWN`. Both problems are
`WorkflowError` subclasses with exit `1`, reported in `validate`'s top-level `errors`; `next`, `show` and `bind` keep
resolving roles.

- `models/results.py` `Delegate` gains `subagent: str | None`; `to_dict()` always has the key.
- `cli/render.py` appends ` subagent=<name>` after `contract=` when set.
- `models/errors.py` adds `RoleFileConflictError` (`ROLE_FILE_CONFLICT`) and `RoleSubagentUnknownError`
  (`ROLE_SUBAGENT_UNKNOWN`), each with a deterministic fix.
- `ValidationReport` gains `role_problems`, included in `errors` and the JSON top-level `errors`.

Persisted formats and codes, with their owners (fact-type table of `living-spec-writing`):

| Fact | Owner |
| --- | --- |
| Role file location and frontmatter (`role`, `subagent`, `skill`) | `CAP-DIST-agent-projections` (Bundle role files) |
| Role resolution order, role-file precedence, overlay rule | `CAP-DLV-workflow-orchestration` (**Subagent roles**) |
| `[DELEGATE]` `subagent=` field, JSON `delegate.subagent`, `ROLE_FILE_CONFLICT`, `ROLE_SUBAGENT_UNKNOWN` | `CAP-DLV-cli-and-output` |

Design, domain and operations: unaffected, by the bounded reasons in `PROP-generic-subagents-target` (Unaffected
owners); the `[STAGE]` line `DESIGN-workflow-stage-evaluation` shows keeps its shape.

### Delegation guidance

`spec-delegate` resolves the role: `[DELEGATE: ... contract=<path> subagent=<name>]` names a role file and the
subagent that carries it; without a line, `.devkit/managed/spec/roles/<role>.md` (or its override) is the role file
when it exists, else the role is a spec subagent. The caller reads `x-git-actions` and host status from the
subagent's contract, spawns the subagent and passes the role file's absolute path first in the prompt.

## 4. Storage & State Management

- Receipt shape unchanged; the `roles` assets are ordinary `document` assets.
- Migration: identities move (`devkit:role-worker` to `docs:role-worker`, `spec:scout` to `docs:scout`,
  `spec:implementer` to `docs:implementer`, the four spec reviewers to `docs:reviewer`). A project override of a
  removed asset stays recorded and listed by `devkit override list`; procedure overrides move by hand to
  `.devkit/overrides/spec/roles/<role>.md` and host settings to `.devkit/overrides/docs/subagents/<generic>.md`.
  The mapping is a release-note item.

## 5. Error Handling & Edge Cases

- A file under `roles/` with unreadable or invalid frontmatter, or without `role` and `subagent`, is not a role file
  and is skipped, as a contract with unreadable frontmatter is today.
- A role file naming a subagent the receipt lacks (the `docs` bundle deselected): `ROLE_SUBAGENT_UNKNOWN`.
- `[presets] docs = false` in a catalog project: delegating skills stop and name a deselected `docs` bundle.

## 6. Verification & Test Plan

| AC | Tests |
| --- | --- |
| AC-01, AC-02, AC-05 | New `packages/devkit-docs/tests/integration/bundles/docs/test_generic_subagents.py`; `test_distribution.py` |
| AC-03, AC-09 | `packages/devkit-spec/tests/integration/bundles/spec/test_role_contracts.py` and the guidance tests reading moved bodies |
| AC-04 | `packages/devkit-dist/tests/integration/features/distribution/test_guide_bundle.py` |
| AC-06, AC-07 | `packages/devkit/tests/integration/features/workflow/test_parity.py` |
| AC-08 | New `packages/devkit-dist/tests/integration/features/distribution/test_subagent_move.py` |
| AC-10 | `packages/devkit-catalog/tests/integration/bundles/` orchestration tests |
| AC-11 | `uv run devkit sync --check`, `uv run devkit workflow validate` |

Commands: `uv run devkit rules check`, lint and type checks per `docs/development/setup.md`,
`just test-affected --base 3c28dc185a9faaeb10a2e44e708c6a54cd465485` (with its `mode=full` fallback) and
`just test-dist`.
