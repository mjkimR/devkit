# Finding the package behind a capability

Use `uv run devkit docs list capability --area distribution` to find the relevant contract.
Resolve its ID with `uv run devkit docs resolve CAP-DIST-sync-and-transactions` and read
the document's `entrypoints`. Match the source paths to the package roles in `ARCH-05-1-containers`.

## When more than one package owns the behavior

- For sync, start in `devkit-dist`. Check `devkit-essential` for the content of the essential bundle.
  The advisory library lives in `devkit-advisory`, while `devkit-dist` ships its bundle and rules.
  For the CLI toolkit, pair `devkit-cli` with the `cli-tool` bundle in `devkit-catalog`.
- For governance and integration, follow `devkit-agt` into the lifecycle rules and the
  `git-operator` subagent in `devkit-development`. Harness guidance also draws on `devkit-docs`
  and the `command-design` bundle in `devkit-catalog`.
- For delivery, distinguish the workflow engine in `devkit-agt` from SDD and Adaptive in
  `devkit-development`. Check `devkit-dispatch` for dispatch, `devkit-dev` for the release handbook
  and `devkit-essential` or `devkit-catalog` for shared bundle content. Traceability spans
  `devkit-development` and `devkit-docs`.

See the [architecture overview](../../system/architecture/LOCAL.md) for structure and the
[module references](../../reference/development/reference/README.md) for CLI and API usage,
configuration and executable examples.
