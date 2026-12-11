# Moonshot return and divergence classification for `SPEC-dist-global-scope`

Host status: `moonshot` ran as a native nested subagent with the brief only (goal, success outcomes, hard
invariants; no repository, contract or decision paths). It read no repository content and ran no web search, so
every host path and host behavior in its return is its own assumption.

## 1. Return (condensed)

Shared building blocks: a per-asset `scope: project | user | both` field defaulting to `project` plus a portability
lint; a separate user-scope receipt under `$XDG_STATE_HOME/<tool>/user-scope/receipt.json` with absolute paths and
hashes; ownership requires receipt membership and a matching hash, edited files move to a quarantine directory,
unowned files at a target abort that asset.

- **Design A (straightforward)**: a `user` target added to the existing install engine with per-host user
  directories, the same staging, journal, commit and receipt flow, prune by receipt difference, journal recovery.
  Assumes the engine root can be parameterized without changing project behavior.
- **Design B (ambitious)**: a content-addressed read-only store with immutable generations and an atomically
  switched `current` link; host entries are symlinks into the store (link mode) or hash-recorded copies (copy mode);
  `user rollback` and explicit `user gc`.
- **Design C (ambitious)**: a declarative reconciler emitting a create/update/delete/quarantine/conflict plan,
  optionally run from an opt-in login timer; drift reported, not reverted; legacy symlinks into a named old source
  directory adopted after per-item confirmation, dangling links only listed.
- **Design D (ambitious)**: a provenance marker inside every installed file (frontmatter key or sidecar) so the
  receipt can be rebuilt from verified markers; deletion requires receipt and marker to agree.
- **Clash detection**: option 1, both directions with a project registry file written by project installs; option
  2, read-only checks only (`doctor` scans listed repositories, user-scope install warns inside a managed project);
  option 3, a `personal-` name prefix so user-scope copies never shadow project copies.
- **Further ideas**: compile-time self-contained subagent rendering; host layouts as a versioned data table;
  profiles; quarantine directory; user-level lock; plugin/marketplace route and whole-directory takeover excluded.

## 2. Divergences from the Planning design and their routing

Planning design: proposal section 3 (decisions D1-D11) and `ADR-dist-global-scope-root`. Classification made
before `challenger-01`; the M1 row is updated after its fold.

| # | Divergence | Class | Route |
| --- | --- | --- | --- |
| M1 | Per-asset `scope` field (default `project`) and a portability lint decide eligibility | First classified lacked context (the generated-prerequisite predicate); `challenger-01` finding 9 showed that predicate does not measure standalone bodies, so the explicit per-asset field is better and blocked by no rule. The lint part stays no better (no mechanical portability check exists) | Adopted as `global_eligible` through question `q1`, asked because it adds a manifest key; the user chose it (historical Git `038e9dbef5a257f27343b9a7bac3920173954915:docs/proposals/PROP-dist-global-scope/envelopes/answer-01.yaml`) |
| M2 | Receipt under `$XDG_STATE_HOME`, absolute paths | No better: one root mirroring the `.devkit/` layout lets the transaction services take one layout parameter (D2); the receipt's relative-path form stays valid relative to `$HOME` | Material only |
| M3 | Hash-checked ownership with a quarantine directory | Lacked context: receipt signatures, `SYNC_CONFLICT` and `ORPHAN_LEFT` already give this (`CAP-DIST-workspace-ownership#user-modifications`); moving edited files is a write devkit avoids | Material only |
| M4 | Design B link mode (host entries are symlinks into a store) | Rule-forced: `ARCH-05-4-distribution-components` principle 1 copies native files verbatim, and pre-flight refuses symlinks at managed destinations (`CAP-DIST-sync-and-transactions#pre-flight`, `packages/devkit-dist/src/devkit_dist/features/distribution/services/installation/workspace.py:56-80`) | Question `q3`: the user kept the rules (historical Git `038e9dbef5a257f27343b9a7bac3920173954915:docs/proposals/PROP-dist-global-scope/envelopes/answer-01.yaml`) |
| M5 | Design B generations, rollback and GC | No better: no recorded requirement for rollback; the journal already restores an interrupted sync; adds a store and GC with no evidence of need | Material only |
| M6 | Design C legacy-symlink adoption after confirmation | Rule-forced: foreign files are never modified (`CAP-DIST-workspace-ownership#foreign-files`); the legacy-link cutover belongs to the `setup-scripts` change `PROP-dispatch-package` plans | Question `q3`: the user kept the rules (historical Git `038e9dbef5a257f27343b9a7bac3920173954915:docs/proposals/PROP-dist-global-scope/envelopes/answer-01.yaml`) |
| M7 | Design C opt-in login timer | No better: unbacked complexity, no requirement for unattended sync | Material only |
| M8 | Design D provenance markers inside installed files | Rule-forced: verbatim copy (`ARCH-05-4-distribution-components` principle 1); no evidence the receipt is lost in practice | Question `q3`: the user kept the rules (historical Git `038e9dbef5a257f27343b9a7bac3920173954915:docs/proposals/PROP-dist-global-scope/envelopes/answer-01.yaml`) |
| M9 | Clash option 1 (project registry written by project installs) | No better: adds a write to the workspace sync path, which the published workspace contract does not need; D7 compares at workspace sync and status instead | Material only |
| M10 | Clash option 3 (`personal-` prefix) | No better: renames skill IDs the user invokes and breaks the asset-ID destination naming of the projection matrix | Material only |
| M11 | Compile-time self-contained subagents | Matches: projected bodies already inline the contract; the header is a citation (scout-02 finding 5) | Material only |
| M12 | Host layouts as data, user-level lock | Matches D3 (a static per-host map) and D2 (the global lock under `transient/`) | Material only |
| M13 | Profiles (several user-scope sets) | No better: unbacked complexity | Material only |

No lacked-context divergence rests on a fact missing from the Living Spec, so the turn's feedback sweep records
none from this material.
