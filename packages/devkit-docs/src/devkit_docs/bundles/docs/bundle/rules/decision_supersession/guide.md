# [RULE-decision-supersession] Decision supersession consistency

## Scope

The linter/error rule checks every targeted ADR, superseded records included; PADRs receive statement checks only.
Aliases resolve through the document index's unique canonical mapping. `supersedes` takes one ADR ID or a list;
`superseded_by` takes one ADR ID. Code fences, comments, indented code and struck-out text are masked. The rule does
not judge which clauses a replacement covers. The `docs:decision-writing` instruction (Supersession) owns the policy
and the statement and pointer formats.

## Findings and remediation

`devkit rules fix` resolves none of these; edit the records and rerun `devkit rules check` until it passes.

| Finding | Fix |
| --- | --- |
| `superseded_by is valid only with status superseded` | Set `status: superseded` if the successor replaces every in-force decision; otherwise remove `superseded_by` and add a partial pointer. |
| `superseded_by must name one ADR when status is superseded` | Name the one replacing ADR in `superseded_by`. |
| `superseded_by target <ID> must resolve to one ADR`, `supersedes target '<ID>' must resolve to one ADR`, `partial superseder <ID> must resolve to one ADR`, `supersedes must be one ADR ID or a list of ADR IDs` | Correct the ID or the field shape by hand. |
| `superseded_by target <ID> does not list <old> in supersedes`, `partial superseder <ID> does not list <old> in supersedes` | Add the earlier ADR to the successor's `supersedes`. |
| `supersedes target <old> needs superseded status or a partial pointer naming <new>` | Set the earlier ADR superseded for a whole replacement; otherwise add to it ``Superseded in part by `ADR-<new>`: <the replaced clauses>.`` |
| `an ADR with a partial replacement pointer must be accepted or wholly superseded` | Keep the earlier ADR `accepted`, or set it superseded when a later ADR replaces all of it. |
| `supersedes target <old> needs a partial statement` | Write ``Supersedes in part `ADR-<old>`: <the replaced clauses>.`` in Decision Outcome. A target already `status: superseded` is exempt. |
| `stray partial statement <ID> is absent from supersedes` | Add the ID to `supersedes` or remove the statement. |
| `duplicated partial statement for <ID>` | Merge the statements for that target; an alias counts as its canonical ID. |
| `empty partial statement for <ID>` | Write the replaced clauses after the colon. |
| `partial pointer for <old> and <new> must repeat the statement text` | Copy the statement text into the pointer; only whitespace may differ, inline code and links must match. |

A pointer-text mismatch is reported once per pair, at the pointer if its file is targeted, else at the statement.
PADRs and wholly superseded targets are exempt from the pointer-text comparison.

## Configuration

No rule-specific settings. Standard targeting and exclusions apply; there are no inline suppressions.
