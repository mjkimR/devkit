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
- Stop only the servers this run started, by their task or process ID. Leave another viewer running.
- Create one temporary directory `<tmp>` outside the repository and `<tmp>/evidence` in it for the screenshots. Every
  fixture and worktree of this run goes under `<tmp>`.

## Procedure

1. Write down the action and the visible result that proves the change, before opening the page. Take the closest entry
   of the [feature map](#feature-map) when one covers it.
2. If frontend sources changed, run `just viewer build` in the checkout under test; it must exit 0. Skip
   `devkit generated check viewer-assets` here: it checks the last commit, not the files being served.
3. Run `bash <this skill's directory>/scripts/fixture.sh <tmp>/fixture`; the script refuses a path that exists. For a
   change that depends on this repository's own documents, serve the checkout instead: leave out this step and `--repo`
   in step 4, and edit no document.
4. After the last edit, run `just viewer-serve --port 0 --repo <tmp>/fixture` in the background from the checkout under
   test. Read the address from its `[VIEWER: url=...]` line.
5. Open the address. Compare the page's `script[src]` file name with the one in
   `extensions/devkit-viewer/src/devkit_viewer/static/index.html` of that checkout. If they differ, the server
   runs from another checkout: stop it and repeat step 4 from the checkout under test.
6. Take a screenshot, then perform the action with real clicks at its coordinates. A click by element reference or from
   a script can scroll the page itself and shift the layout.
7. Take a screenshot of the result and record the breadcrumb path and the console errors. The page address holds only
   the repository, so it proves no navigation.
8. For a bug fix, check out the commit before the fix (`HEAD` when the fix is uncommitted) in a separate worktree
   `<tmp>/before`. Repeat steps 3 to 7 from it with the fixture `<tmp>/fixture-before`; if step 3 was left out, pass
   `--repo <checkout under test>` so that only the viewer differs. The result must differ; if it does not, the action
   does not show the bug: choose another one. If that commit cannot be served, give the reason in the report.
9. Stop the servers and remove the fixtures and worktrees this run created. Keep the screenshots.

## Feature map

Paths are those of the fixture. When a change alters an entry's behavior, update the entry in the same change in
`tools/devkit-dev/src/devkit_dev/bundle/skills/viewer-verify/SKILL.md`, then run `uv run devkit sync`.

| Feature | Action | Correct result |
| --- | --- | --- |
| Section link | Files → `system` → `designs` → `DESIGN-a.md` → "Peer section" | Breadcrumb ends in `DESIGN-b.md`, the "Details" heading is at the top of the reading area, the header and explorer stay in place |
| Failed read | Files → `system` → `designs` → `DESIGN-a.md` → "Missing file" | Breadcrumb ends in `gone/missing.md`, a red message names that path and `HTTP 404`, the explorer lists no file of `designs`. The console shows the 404 responses |
| Dashboard refresh | Open Dashboard, change `title` in `docs/work/roadmap/MS-example.md`, click Refresh | The milestone card shows the new title without a page reload |

The fixture has no `specs/`, so the Document context panel reports `specs: HTTP 404`; this is expected.

## Completion

Report one line per checked action: the action, the expected result, what the screen showed and the screenshot. State
the checkout, its commit, whether it had uncommitted changes and the `script[src]` file name. Name every planned check
that was not performed.
