---
id: MAT-volatile-remarks-store-evidence
created_at: 2026-12-09
---

# [MAT-volatile-remarks-store-evidence] Planning Evidence and Option Comparison

Evidence gathered by `scout-01` to `scout-03` at the worktree HEAD after the start-of-Planning commit (base
`9909a08a799a7310057c89745a3b98d863b2645e`). Paths are workspace-relative.

## 1. Head-pinned facts rechecked

| Draft claim | Result |
| --- | --- |
| `.devkit/architecture.toml` 92-133 holds the `devkit_docs` and `devkit_spec` features | holds: `devkit_docs` 92-102 (features `documents`, `governance`, `evidence`), `devkit_spec` 118-132 |
| `packages/devkit-docs/pyproject.toml:19-39` holds entry points | range is 19-43; `devkit.hygiene` `docs-adr-traces` at 37-38 |
| `devkit rules check -p hygiene` profile | `-p` is `--phase linter|hygiene`; hygiene calls `devkit.hygiene` entry points (`CAP-GOV-evaluation-lifecycle` line 47) |
| `.devkit/config.toml:52` `worktree = "required"` | holds |
| 28 delivery capabilities | holds |
| `CAP-DLV-adaptive-development` lines 127 and 367 | stale: mentions of `.devkit/adaptive-dev.md` are at 121, 242 and 336 (the file has 349 lines) |
| `CAP-DLV-project-policy` line 76 | stale: the local-orchestrated worktree rule is rule 6 at 78-80 |
| `ADR-active-work-overlay` 60-62 and 81-83 | stale by about two lines: `DOCS_ACTIVE_WORK_PARTIAL` at 62-64, the 5-second budget at 83-85 |
| `ADR-viewer-reduction` 86-87 defers until demand exceeds CLI `--format markdown|json` | location holds, content does not: the ADR reopens a removed view on an owner-reported recurring reading task; it names no CLI format |
| `document_reference.py` 437-501 covers steering and quick references | holds (steering 438-482, quick references 484-497, default patterns at 63) |

## 2. Need: is there a home already?

- `FB` holds actionable defects and change requests (`severity` is only `workaround` or `noise`); untriggered or
  unreproduced items are dismissed (`ADR-dismiss-untriggered-feedback`, lines 43-46).
- `[partial]` states a lasting limit inside a rule (`ADR-rule-markers`, lines 85-87).
- `.devkit/adaptive-dev.md` serves only the adaptive-dev approach (`CAP-DLV-adaptive-development` lines 121, 242, 336).
- No glossary term, capability or decision covers remarks, caveats or blind spots.
- Caveat-like facts already sit in other homes: an unreproduced host/version behaviour dismissed as
  `FB` (`specs/2026-11/feedback/20261113-projection-guard-after-mid-session-install.md:9-11,51`), per-host
  "unverified" status in a resolved `FB` and its material
  (`specs/2026-10/20261020-language-setting-coverage/feedback/native-language-form-evidence-gap.md:49,63`), a check
  "recorded as not run" in `reconcile.md`
  (`specs/2026-12/20261207-moonshot-designer/feedback/moonshot-live-isolation-check-not-run.md:28`), and "not run
  in a consumer project" (`specs/2026-12/20261207-opt-in-contract-evidence/feedback/managed-rule-tests-carry-devkit-rule-ids.md:35-36`).
  The evidence is observable but small; it backs a proportionate store, not elaborate machinery.

## 3. Option comparisons

Options marked "(mine)" are Planning's own compared options; moonshot designs are classified in
`MAT-volatile-remarks-store-moonshot`.

### 3.1 Drift detection

| Option | Evidence | Cost | Risk |
| --- | --- | --- | --- |
| Draft: `git diff --quiet <verified_at>..HEAD -- <anchors>` with a time budget and partial notice (minimal change, mine) | `devkit_core.core.git.changed_paths` exists (`git.py:398-406`); `is_ancestor` raises on unknown revisions as in shallow clones (`git.py:249-262`); no shallow-clone detector exists | Git subprocess per remark or batched; a budget, a partial sentinel and a shallow fallback to specify and test | shallow CI clones and rebased-away SHAs yield `unknown`; a stored commit SHA must be argued apart from the non-goal of the Living Spec status simplification effort |
| Recorded content digest per anchor file (target structure, mine; moonshot A's content-addressed anchors) | file reads and the standard `hashlib` only; no Git | one SHA-256 per anchor file per evaluation | an uncommitted edit counts as drift (the current tree is what the remark describes); renaming a file reports it missing |

Selected: digests. They meet the shallow-clone success outcome, add no Git read to `devkit docs area`, need no time
budget, and retire the stored commit SHA.

### 3.2 Storage granularity

| Option | Evidence | Cost | Risk |
| --- | --- | --- | --- |
| One mutable Markdown file per remark (draft) | per-item store precedent: devkit-spec scope records with `atomic_write_text` (`localfs.py:1-11,266-268`) | one file per remark | two branches renewing the same remark conflict on one small file, visibly |
| Append-only event files (moonshot A) | no observed concurrent-renew conflict | fold logic, `contested` state | complexity without evidence |
| One per-area file (draft's rejected centralized model) | parallel `dev-*` branches under `worktree = "required"` | none now | recurring merge conflicts in hot areas |

Selected: one file per remark.

### 3.3 Human scrub

| Option | Evidence | Rule |
| --- | --- | --- |
| Interactive `$EDITOR` buffer (draft) | no editor use anywhere in the repository | conflicts with `CAP-CLI-agent-cli-toolkit` (no prompts, line 38) and `ARCH-08-1-agent-output` item 6 |
| Exported review sheet applied by a separate command (moonshot A, mine) | `--file PATH` input precedent in `devkit workflow envelope commit` (`CAP-DLV-cli-and-output` line 47) | complies |
| No scrub command; authored edits and deletions of remark files (challenger-01 #10) | no remark exists yet; each remark is one small file | complies |

First recommended: the sheet; question q1 later recommended no scrub, and the user chose it (option (c)): scrub and
apply are deferred until a scrub over many remarks is reported.

### 3.4 Write surface

| Option | Evidence | Cost |
| --- | --- | --- |
| `devkit docs remarks` group in a new `devkit_docs.features.remarks` feature (mine) | no `devkit docs` command writes today (`cli.py:17-40`); the read-only MUSTs are scoped to overlays, active work and `area`; `ADR-archive-moves-by-author` rests on the Living Spec registry being read-only | a PADR stating the remark store is the only written path |
| A new top-level `devkit remarks` group (mine) | `devkit.commands` entry point per package (`pyproject.toml:23-24`) | a second command root for the same document system; `area --with-remarks` still reads the store |

Selected: `devkit docs remarks`. The Living Spec registry stays read-only, so `ADR-archive-moves-by-author` keeps its
decision; no supersession is declared.

## 4. Interaction with concurrent Planning

- `PROP-area-blockers-overlay` adds `--blockers`, `AREA_BLOCKER` lines, a `blockers=` summary key and a `blockers`
  JSON key, and owns `packages/devkit-docs/src/devkit_docs/` and `capabilities/documents/`. Both proposals append to
  the fixed `AREA_SUMMARY` key order, the line order and the JSON key table of `CAP-DOCS-document-lookup` section 4;
  whichever lands second appends after the first. Its devkit-spec entry-point edits do not overlap this proposal,
  which registers its hygiene extension in devkit-docs.
- `PROP-viewer-area-status-view` consumes `devkit docs area --format json` and cannot request a layer that starts Git
  (`CAP-VIEW-repository-viewer` line 45). The digest-based remark layer starts no Git, so the viewer could request it
  later; the new JSON keys are additive and `null` without `--with-remarks`.
