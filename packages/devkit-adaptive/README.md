# devkit-adaptive

The adaptive development orchestration kernel: the opt-in `adaptive-dev` kernel bundle and the `devkit adaptive`
commands. Installing `devkit-adaptive` brings `devkit-docs`, the document system and harness, without devkit-spec.
Select `uv run devkit add adaptive-dev` for the product iteration guidance; command use needs neither bundle selection
nor a development approach.

## Modules

- `cli`: mounts the adaptive group through `devkit.commands`.
- `features/extensions`: resolves and validates the adaptive extensions of the selected bundles, an unsynced bundle
  source and the project's `[tool.devkit-adaptive]`; `usecases.resolve` is the public read interface.
- `features/plan`: resolves the checks, roles and document targets of a verification tier for the changed paths,
  using the entrypoint-owner use case of `devkit-docs`.
- `features/boundary`: per-task boundary records under the common Git directory, scope overlap, the return audit,
  listing and clearing; `usecases.changes` is public.
- `features/context`: checks the headings and the `Source:` line of `.devkit/adaptive-dev.md`; `models.headings` is
  public.
- `base/errors`: stable adaptive advisories.
- `bundles/adaptive_dev`: the kernel bundle with only the `core` preset: the `adaptive-dev` entry skill and its
  references, the `planner`, `implementer`, `reviewer`, `documenter` and `clarifier` role overlays, the
  current-context template and the pointer guidance. It ships no subagent.

## Roles

The Host names a kernel role overlay as the role file of an essential-bundle generic subagent and lists in the brief every
extension overlay that extends it. Roles return only to the Host; the Host owns `.devkit/adaptive-dev.md` and final
integration. A domain bundle adds roles, checks, gates and routes through its `adaptive/extension.toml`.

## Usage

```sh
uv run devkit adaptive extensions show
uv run devkit adaptive extensions check --resolve-commands
uv run devkit adaptive boundary snapshot --task t1 --scope src/editor --commit
uv run devkit adaptive boundary audit --task t1
uv run devkit adaptive plan --tier task --task t1
uv run devkit adaptive boundary clear --task t1
uv run devkit adaptive plan --tier batch --base main
uv run devkit adaptive context check
```

The delegating Host runs these commands; a role does not run them for itself. Boundary records are untracked under
the common Git directory, keep no history and are no ledger; the commands leave tracked files, the index and every
worktree's status unchanged. `plan` lists checks and never runs them. The distribution is not a bundle snapshot
source (`BUNDLE_SNAPSHOT_UNSUPPORTED`).

See `CAP-DLV-adaptive-kernel`, `CAP-DLV-adaptive-development` and `UC-advance-an-idea` for the contracts and
`DESIGN-adaptive-extension-schema` for the extension format.
