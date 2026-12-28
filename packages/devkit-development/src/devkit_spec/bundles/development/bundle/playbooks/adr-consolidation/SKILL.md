---
name: adr-consolidation
aliases:
  - adr-compaction
description: Consolidate related approved ADRs into replacement ADRs that keep the retired IDs as aliases, deleting the retired files, without changing any decision.
---

# ADR consolidation

Run this playbook only when the user invoked or confirmed it, for the whole ledger or named ADRs; that invocation
authorizes the run's ADR deletions. Run at `session` depth from a clean working tree and record the base commit
(`git rev-parse HEAD`).

Change no decision; a decision that must change needs a new ADR with `supersedes`, outside this run.

## Step 1: Group

Read every ADR in scope, superseded ones included (`uv run devkit docs list decision --history -n 0`).

- Group ADRs by topic: one decision area a reader looks up, with two or more members.
- Put a wholly superseded ADR (`superseded_by`) in the group of its superseder.
- A partial supersession (`supersedes` with a "Superseded in part by" line) may cross groups; note each crossing
  pair in the group map from `uv run devkit docs refs <ID> --supersedes` (add `--direction in` for the ADRs that
  supersede `<ID>`).
- Leave out an ADR that contradicts another in-effect ADR or no longer matches the code or the Living Spec, and
  record it with the `spec-feedback` skill.
- Order members by `created_at`, then supersession order.
- If `RULE-file-length` configures `consolidated_max_bytes`, use the larger of that budget and the resolved
  `max_bytes` as a signal for loaded content size of each replacement. Review an over-budget group by topic and
  preserve every driver, decision, rejected option and consequence. Never discard retained content to meet a budget.

Show the user the group map (replacement slug, members, one-line topic) before writing, unless the request named
the groups.

## Step 2: Write each replacement

Write `docs/direction/decisions/<YYYY-MM>/<YYYYMMDD>-<slug>.md`, dated today, from `.devkit/managed/docs/templates/decision.md`:

- Frontmatter: `status: accepted`, `created_at` today, `aliases:` every member ID and every alias a member declared;
  no `proposal`. Write no `supersedes` unless a member partially superseded an ADR kept outside the run; then read
  [kept ADRs](references/kept-adrs.md).
- In Section 4, list only clauses in effect. End each clause's prose with its source ID in parentheses.
  If the clause has a trace, put `→` after the source ID and end the item with the trace.

  ```markdown
  - Exports use UTF-8. (ADR-example-encoding) → `CAP-EXAMPLE-exports#encoding`
  - UTF-8 keeps exports compatible with the first client. (ADR-example-encoding)
  ```

- Omit the clauses named in the superseder's `Supersedes in part` statement from the earlier ADR's replacement.
  Carry each such statement as its own item without the source citation.
- Considered options keep each option a member rejected, labelled by that member. No History section.
- For a crossing pair, the target's replacement leaves out the replaced clauses; the superseding replacement states
  what it replaced and cites the target's replacement ID.
- Add, drop or change the meaning of no driver, option, scope or consequence.

## Step 3: Apply and verify

1. `git rm` the member files, then run `uv run devkit rules fix` to rewrite alias references in current documents.
   If an ADR kept outside the run is in a partial supersession with a member, apply
   [kept ADRs](references/kept-adrs.md). When a replacement takes over either side of a partial supersession,
   keep the statement and one reciprocal pointer equal in source text, code spans included, after collapsing
   whitespace.
2. Replace a retired ID in a `docs/reference/background/glossary.md` Owner by hand; `devkit rules fix` does not rewrite Owners.
3. In each replacement's Confirmation section, correct every path, test and rule ID that no longer exists; write
   "Review only" when no check exists.
4. Fidelity review: compare each replacement with its members (`git show <base>:<path>`) and their incoming
   references (`devkit docs refs <ID> --direction in`). If an in-effect statement is missing, altered or
   untraceable, return to Step 2 or take the member out of the group.

## Completion conditions

- `uv run devkit rules check` exits `0`.
- `uv run devkit docs resolve <ID>` prints the replacement with `alias=<ID>` for every deleted ID
  (`git diff --no-renames --name-only --diff-filter=D <base> -- docs/direction/decisions/`), and no remaining `supersedes` or
  `superseded_by` names one.
- One commit holds the replacements, deletions and rewrites; its body and the report to the user carry the group
  map, the check and fidelity results and any ADR left out with the reason.
