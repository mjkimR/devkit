---
sources:
  CAP-VIEW-repository-viewer: 714ff56ec8662477c87d54af98535af4408df145
title: Viewer
---

# Viewer

<!-- handbook:provenance -->
> Snapshot of devkit `v0.4.0` at source commit `dcbf48eec3e8`, generated 2026-12-30. The Living Spec under `docs/` prevails on any conflict; this page is not updated between refreshes.
<!-- /handbook:provenance -->

[Handbook](../README.md)

Start the local viewer in a devkit project. Open the URL on the `[VIEWER: ...]` line and stop the server with Ctrl-C.

```sh
uv run devkit viewer serve
uv run devkit viewer serve --repo ../api --repo ../web --port 0
uv run devkit viewer serve --scan repos/
```

Each `--repo` names a Git worktree root. `--scan` adds direct children that are Git roots with
`.devkit/config.toml`. Directory names identify repositories, so choose distinct names.
The server binds to `127.0.0.1` on port `8765` by default. Use `--port 0` for a free port.

## Check the source

Check the repository picker and branch label first. The viewer reads saved files from that checkout,
including uncommitted and untracked files. To read a proposal being edited in another worktree, register that
worktree. The viewer stays read-only, skips symlinks and `.git`, and never switches branches or fetches.

## Choose a tab

- **Dashboard** loads milestones, proposals and open feedback independently. Select a proposal card to open it.
- **Read** opens the release handbook when `handbook/manifest.json` exists. Compare its tag with the checkout
  version. Changing language keeps your place.
- **Proposals** and **Specs** show bundles, filters and task progress.
- **Roadmap** shows active then planned milestones across global and package directories. Turn on history for
  done and dropped milestones. Both satisfy dependencies even when hidden. Unknown prerequisites stay unsatisfied.
- **Areas** shows [an area's status](../journeys/read-area-status.md) with `devkit-viewer[docs]` installed.
- **Files** lets you [read a formal document](../journeys/read-formal-document.md) or browse the working tree.

## Refresh the view

The Dashboard rereads all eligible cards on each load. If some reads fail, their paths still count and
successful cards remain visible. Use **Refresh** to retry and clear that source's caches.
The document index and roadmap can be reused for 30 seconds on the same source and branch.
The viewer does not watch the filesystem.

## Sources

- [CAP-VIEW-repository-viewer](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/viewer/CAP-VIEW-repository-viewer.md)
