---
name: brownfield-adoption
description: Adopt spec-driven development in an existing repository that already has code and docs or specs Markdown; install devkit-development and roll out its rules, contain legacy documents and rule violations so the checks pass, then migrate legacy content into the Living Spec through normal work.
---

# Brownfield adoption

The spec rules check existing Markdown under `docs/` and `specs/` (paths, frontmatter, number-based IDs such as
`ADR-0001`). Contain that debt so `devkit rules check` passes, then migrate legacy content into the Living Spec as
work touches it ([migration](references/migration.md)). Contain without editing a rule: move legacy files to
`docs/reference/materials/`, which the spec rules leave free-form, and record any other deferral as a `.devkit/config.toml`
entry the user decided.

## Prerequisites

- The user invoked or confirmed this playbook. Move only files covered by the agreed scope.
- The project uses `uv`, and the current state is committed as a rollback point.

## Step 1: Preview installation and identify legacy files

Check the package lock, overrides and selections first. If a previous standalone distribution or an explicit opt-out is present,
stop for a rehearsed upgrade under the repository's installation instructions. Never overlay wheels or undo an opt-out.
For a fresh install, use the project's coordinated package sources for the matching release.

```bash
uv add --no-build-package pyyaml --dev "devkit-development @ git+https://github.com/mjkimR/devkit.git#subdirectory=packages/devkit-development"  # brings devkit-docs and devkit-agt
uv run devkit add --dry-run development
```

Before applying the selection or running sync, review the preview and back up existing files, including untracked notes.

- If the preview reports a previous layout, move the affected files to the indicated grouped paths
  without overwriting. Resolve destination conflicts with the user.
- `docs:core` manages the READMEs under `docs/behavior/{capabilities,usecases,ux}/`,
  `docs/direction/decisions/`, `docs/reference/materials/` and `docs/system/architecture/`.
  For a conflicting README, preserve project text in existing documents or merge it into a sibling
  `LOCAL.md` without replacing existing notes. Update links and move the original aside after checking the backup.
  Inspect unsafe paths separately.
- Compare proposed project starters with existing documents by topic. Sync skips renamed project architecture
  chapters with a matching number or ID. Review equivalents without either identifier manually before applying.
- Resolve overlaps with the owner before creating a duplicate.
- Repeat the preview until it succeeds and the proposed writes fit the agreed scope.

```bash
uv run devkit add development
uv run devkit sync --check
uv run devkit rules check
git ls-files -- 'docs/*.md' 'specs/*.md'
```

- Use the listing for discovery only. Select individual legacy files by reviewing their contents and rule findings.
- Keep `docs/README.md`, the six shared guides, sibling `LOCAL.md` files, Steering, seeded documents,
  current evidence and existing Living Spec files in place. Canonical DESIGN/DOMAIN/OPS nodes and their parent-owned artifacts
  are current content, not legacy merely because they are formal roles. Inventory warranted conceptual meaning,
  implementation mechanisms/datasheets and operational evidence routes before selecting legacy destinations.
- Review a long or mixed set with the user.

## Step 2: Contain

Choose per group with the user:

| Situation | Containment |
| :--- | :--- |
| Legacy Markdown under `docs/` or `specs/` | Move it to `docs/reference/materials/_legacy/<original path>` (default) |
| A file a tool needs at its path (an ADR tool, a docs-site build) | Reconfigure the tool, or list the path under `[rules] exclude` |
| A linter rule whose debt is fixed in place, area by area | `[rules.phase_overrides]` `RULE-<id> = "hygiene"` |
| A rule severity that does not fit the project yet | `[rules.severity_overrides]` |

For each approved tracked file, substitute its repository-relative path for the example.
Check that the destination is absent and its parents stay inside the repository without symlinks.
On a collision, stop and agree on a separate destination.

```bash
src='docs/old-notes.md'
dst="docs/reference/materials/_legacy/$src"
test -f "$src" && test ! -e "$dst" && test ! -L "$dst" &&
  mkdir -p "$(dirname "$dst")" && git mv -- "$src" "$dst"
```

- Update incoming references, including those in `docs/` and `specs/`. Recalculate relative links
  from each moved file to its target at the final location. Run `uv run devkit rules check` to verify the moves.
- Write each deferral's reason as a comment directly above it:

  ```toml
  # Brownfield adoption: the ADR tool reads docs/direction/decisions/NNNN-*.md (user decision).
  [rules]
  exclude = ["docs/direction/decisions/0*.md"]
  ```

## Step 3: Project starters, policy and commit gate

- Link to needed legacy content from `docs/README.md`.
- For approved drafts, verify project details against the implementation, tests and setup commands.
- Policy: show `uv run devkit spec policy` and record the user's decisions in `.devkit/config.toml`.
- Commit gate: the `rules-check` gate refuses a commit touching a file with an error finding. The user chooses to
  fix, park or lower the rule, or set `enabled = false` in `[gates.settings.rules-check]`.

## Completion conditions

- `uv run devkit rules check` and `uv run devkit gate status` exit `0`, and every `.devkit/config.toml` entry added
  carries its reason.
- One small real change has gone through the `spec` skill; an empty `_legacy/` is not required.
- The containment is proposed as one commit, before any migration commit.
