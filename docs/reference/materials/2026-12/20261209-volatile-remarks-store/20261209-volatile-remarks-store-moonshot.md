---
id: MAT-volatile-remarks-store-moonshot
created_at: 2026-12-09
---

# [MAT-volatile-remarks-store-moonshot] Moonshot designs and divergence classification

The `moonshot` subagent received only a brief: the goal and success outcomes in plain words, the hard invariants and
the settled split and sizing. It read no repository content. This material condenses its return and classifies each
divergence from the Planning design of `SPEC-volatile-remarks-store` per the Planning reference.

## Returned designs (condensed)

- **A. Claim ledger** (primary): one immutable event file per change (`open`, `confirm`, `amend`, `retarget`,
  `retire`, `reopen`, `comment`) under `<notes-root>/<area>/<note-id>/`; the note state is a deterministic fold, and
  conflicting events from two branches fold to `contested`. Anchors are content-addressed (blob OID or normalized
  span hash per file, symbol, line range, document section, document status or glob), so staleness needs no commit
  history and works in shallow clones. Signals `ANCHOR_DRIFT`, `ANCHOR_GONE`, `SETTLED` (closed predicate
  vocabulary), `RENEWED_OFTEN`, `ISSUE_CLOSED` (online tracker or snapshot), `AGED` (TTL at `--as-of`). Opt-in
  `--with-notes` on the rollup. Human cleanup through an exported review sheet with one verdict line per note,
  applied by `notes apply` (dry run by default, stale-sheet refusal via a ledger fingerprint). Agent path: JSON ops
  with idempotency keys. Promote emits a draft fragment for the durable document. Retired notes stay on disk; an
  explicit `compact` moves them to an archive. Secret scan on write.
- **B. Per-area JSONL ledger with `merge=union`**: fewer files; depends on every merge path honouring the driver.
- **C. Notes on a dedicated Git ref or `git notes`**: no tree pollution; notes do not travel with the pull request.
- **D. Falsifiable probes**: registered commands that confirm or refute a note on explicit request.
- **E. Confidence decay score** over A's signals.
- **Ideas**: branch provenance; per-kind default policies; inverse lookup by path or diff; pull-request confirm
  suggestions; promotion queue; per-area notes budget; agent-prefilled review sheet; docs-site callouts; tamper
  evidence through parent hashes.

## Classification

| # | Divergence | Class | Route |
| --- | --- | --- | --- |
| 1 | Append-only event files and a fold instead of one mutable file per remark | no better: no observed conflict on concurrent renew or resolve of the same remark; a fold and `contested` state add complexity without evidence | counted |
| 2 | Content-addressed anchors instead of `git diff <verified_at>..HEAD` | better, blocked by no rule: meets the shallow-clone success outcome, needs no Git or time budget, and removes the stored commit SHA the draft had to distinguish from the non-goal of the Living Spec status simplification effort | Planning decision 3 |
| 3 | Span, symbol, section and glob anchors | no better: file anchors meet the goal; finer anchors have no recorded requirement | counted |
| 4 | Document-status and section anchors | lacked context: targets already name document and rule IDs whose status the index holds | counted |
| 5 | Closed `until` predicate vocabulary | no better: `valid_while` is read by humans; a predicate engine is unbacked | counted |
| 6 | `ISSUE_CLOSED` from an online tracker | lacked context: tracked work is repository documents whose terminal status the index already computes | counted |
| 7 | `AGED` TTL signal | no better: no evidence that age alone predicts staleness better than drift and renewals | counted |
| 8 | Review sheet exported and applied instead of an interactive `$EDITOR` buffer | rule-forced: `CAP-CLI-agent-cli-toolkit` provides no prompts and `ARCH-08-1-agent-output` requires terminal-independent output, which the draft's editor launch breaks | question q1: not adopted, the user chose option (c), no scrub now |
| 9 | Stale-sheet refusal through a fingerprint | better, blocked by no rule: prevents an old sheet from overwriting newer remark edits | Planning decision 6, now a deferred design recorded only (q1 option (c)) |
| 10 | Idempotency keys and hash-derived IDs for agent ops | no better: no evidence of retried agent writes | counted |
| 11 | Dry run by default with `--write` | no better: devkit write commands run by default and offer `--dry-run` (`CAP-DIST-sync-and-transactions`) | counted |
| 12 | Promote emits a durable-document draft fragment | no better: the author writes the durable rule; the remark is then resolved citing its ID | counted |
| 13 | Retired notes kept on disk, explicit `compact` to an archive | divergence on resolve semantics the draft left open (its Q4) | question q2: not adopted, the user chose deletion |
| 14 | Secret scan on every write | no better: no evidence of secrets in caveats; the repository-wide rule against committing secrets applies | counted |
| 15 | Design B, JSONL with a union merge driver | no better: forge-side merges ignore custom drivers | counted |
| 16 | Design C, notes on a Git ref | no better: notes would not travel with the code change | counted |
| 17 | Design D, probes | no better: no requirement to run checks from remarks | counted |
| 18 | Design E, confidence score | no better: binary signals meet the goal | counted |
| 19 | Branch provenance and orphan hint | no better | counted |
| 20 | Per-kind default TTL and thresholds | no better | counted |
| 21 | Inverse lookup by path or diff | no better: no recorded agent requirement; `list` filters cover review | counted |
| 22 | Pull-request confirm suggestions | no better | counted |
| 23 | Promotion queue across areas | no better: the promotion signal on `list` covers it | counted |
| 24 | Per-area notes budget | no better | counted |
| 25 | Agent-prefilled review sheet | no better: agents use JSON operations | counted |
| 26 | Docs-site callouts | no better: viewer and site rendering are out of scope | counted |
| 27 | Tamper evidence through parent hashes | no better: Git history already records every remark edit | counted |

divergences 27, raised 2, adopted 0
