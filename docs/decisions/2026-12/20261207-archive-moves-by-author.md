---
id: ADR-archive-moves-by-author
title: Authors move archived documents under checks
summary: For moves into and out of a docs-root archive, we keep the move an authored Git rename guarded by placement and link checks, to avoid a write command for a rare operation, accepting that a forgotten link repair is caught at the commit gate rather than prevented.
proposal: SPEC-unified-docs-root-archive
status: accepted
created_at: 2026-12-07
---

# [ADR-archive-moves-by-author] Authors move archived documents under checks

## 1. Context & Problem Statement

`ADR-docs-root-archive-placement` makes placement follow status, so something must move a document when it is retired or restored, and when a milestone closes, drops or reopens. Today:

- No devkit command moves Living Spec documents: the docs registry is read-only (`CAP-DOCS-document-lookup`).
- By contract, rule fixes never move files (`CAP-GOV-spec-rules` Scope Excluded).
- A milestone move is an authored rename in one Backlog commit that stops on a destination collision (`CAP-DLV-backlog-and-milestones`).
- `ADR-roadmap-and-milestones-ledger` rejected an archive command for milestones.

A design bundle that moves one directory deeper breaks its outgoing relative links, such as the `../../../../packages/...` links in `DESIGN-proposal-handoff`.

## 2. Decision Drivers

- No data loss: a move never overwrites a file or leaves half a bundle behind.
- Historical citations keep resolving.
- No new command surface for an operation that has run zero times for Living Spec documents (`CAP-HARN-command-design`).
- Checks only where a concrete failure occurs: misplacement and broken links.

## 3. Considered Options

- **Authored `git mv` in the change that sets the status, guarded by checks (selected)**: reuses the milestone flow. `git mv` refuses an existing file destination without `-f`, and a directory rename moves a bundle in one operation. `RULE-id-convention` reports misplacement and `RULE-markdown-link` reports broken relative links. With a directory destination that already exists, `git mv` moves the source into it. The author therefore checks the destination first, and `RULE-id-convention` reports the nested bundle or duplicate ID a missed check leaves. A partial state stays visible in `git status` and in these checks.
- **`devkit docs archive` and `restore` commands**: retry-safe moves, with link relocation through `relocate_links`. This needs a new write use case, CLI contract, error codes and tests for eight kinds, and it widens a read-only registry, for an operation with no recorded demand.
- **`devkit rules fix` moves misplaced files**: automatic, but it reverses the no-move contract of rule fixes and could move files silently during hygiene.

## 4. Decision Outcome

Chosen: the author moves the document with a Git rename in the same commit that changes its status. Placement and link checks catch what the author misses.

- The change that retires or restores a Living Spec document moves it across the archive boundary in the same commit. A design bundle moves whole, and a domain or operations document moves with its `<ROLE-ID>/artifacts/` subtree. Filename, ID and aliases stay the same. → CAP-DOCS-document-model `#archive-moves` (planned, MUST).
- The move repairs, in the same commit, the relative links of current files that cross the moved boundary in either direction. Historical files and materials stay as written, as for renames. → CAP-DOCS-document-model `#archive-link-repair` (planned, MUST); `RULE-markdown-link` enforces it.
- The author confirms the destination path does not exist and creates its parent before the rename. If the destination exists, the move stops without writing. → CAP-DOCS-document-model `#archive-move-destination` (planned, MUST).
- `RULE-id-convention` reports a document misplaced in either direction. No rule fix moves it. → CAP-GOV-spec-rules `#placement-by-status` (planned, MUST).
- Milestone close, drop and reopen keep their single Backlog commit, with the destination at the new archive path. → CAP-DOCS-document-model `#milestone-archive-placement` (planned, MUST); the guidance is in the `CAP-DLV-backlog-and-milestones` milestone storage paragraph, which holds no rule ID.
- No archive, restore or purge command is added. Deleting a document stays governed as it is today.

## 5. Consequences

- Positive: no new CLI surface, and the milestone procedure extends to Living Specs with the same shape.
- Negative: link repair is manual. A move one level deeper gives every outgoing relative link one more `../`. `RULE-markdown-link --fix` repairs only Markdown targets with a unique basename, so links to source files are fixed by hand.
- Follow-up: if moves become frequent, or interrupted moves recur, a command reusing `relocate_links` is the next option.

## 6. Confirmation

- `RULE-id-convention` placement findings in both directions, under both docs roots.
- `RULE-markdown-link` on a fixture design bundle moved into the archive.
- Review of the retirement guidance in `living-spec-writing`.
