---
name: viewer-verify
description: Operates the devkit viewer in a real browser and returns evidence that a page change works. Use after changing the viewer frontend or its HTTP API, or when asked to check or reproduce viewer behavior on screen. Not for Markdown-only edits.
---

# Viewer Verify

Vitest runs the page in jsdom, which has no layout or scrolling. Use this procedure to see the change in a browser; it
replaces no test.

## Constraints

- Use the browser tool the host provides. If there is none, report the change as not verified in a browser and stop;
  add no browser dependency.
- Stop only the server this run started, by its task or process ID. Leave another viewer running.
- Write the fixture and evidence outside the repository, in a new temporary directory.

## Procedure

1. Write down the action and the visible result that proves the change, before opening the page. Take the closest entry
   of the [feature map](#feature-map) when one covers it.
2. If frontend sources changed, run `just viewer build`. Then run `uv run devkit generated check viewer-assets`; on a
   stale build, rebuild and repeat until it passes.
3. Run `bash <this skill's directory>/scripts/fixture.sh <new-dir>`. It creates a small Git repository with the
   documents the feature map uses. For a change that depends on this repository's own documents, serve this checkout
   instead by leaving out `--repo` in step 4.
4. From the checkout under test, run `just viewer-serve --port 0 --repo <new-dir>` in the background and read the
   address from its `[VIEWER: url=...]` line.
5. Open the address. Compare the page's `script[src]` file name with the one in
   `extensions/devkit-viewer/src/devkit_viewer/static/index.html` of that checkout. If they differ, the server runs
   another build: stop it and return to step 2.
6. Perform the action with real clicks at screen coordinates from a fresh screenshot. A click by element reference or
   from a script can scroll the page itself and shift the layout.
7. Capture a screenshot before and after the action, the breadcrumb path and the console errors. The page address
   holds only the repository, so it proves no navigation.
8. For a bug fix, repeat steps 4 to 7 on the version without the fix when it can be served from a separate worktree.
   The result must differ; if it does not, the action does not show the bug: choose another one.
9. Stop the server and remove the fixture. Keep the screenshots.

## Feature map

Paths are those of the fixture. Update an entry in the change that alters its behavior.

| Feature | Action | Correct result |
| --- | --- | --- |
| Section link | Files → `designs` → `DESIGN-a.md` → "Peer section" | Breadcrumb ends in `DESIGN-b.md`, the "Details" heading is at the top of the reading area, the header and explorer stay in place |
| Failed read | Files → `designs` → `DESIGN-a.md` → "Missing file" | Breadcrumb ends in `gone/missing.md`, a red message names that path and `HTTP 404`, the explorer lists no file of `designs`. The console shows the 404 responses |
| Dashboard refresh | Open Dashboard, change `title` in `docs/roadmap/MS-example.md`, click Refresh | The milestone card shows the new title without a page reload |

The fixture has no `specs/`, so the Document context panel reports `specs: HTTP 404`; this is expected.

## Completion

Report one line per checked action: the action, the expected result, what the screen showed and the screenshot. State
which build was served, and name every planned check that was not performed.
