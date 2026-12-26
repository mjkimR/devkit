---
name: intent-writing
description: Read before writing, changing or acting on an Intent record (direction/intents/ under a docs root), or asking a person to settle a trade-off that can come back. Defines sources, sections, when to proceed or ask and how to keep an answer.
---

# Intent Writing

An Intent record holds one trade-off that a person has settled and that features or tasks meet again, so that agents
act on it and the person is not asked twice. If one rule already gives the answer and the accepted cost wherever the
choice comes up, link the rule and write no record. A cost that stands only in an ADR is a reason for a record. Decide
yourself whether a record is worth writing.

## Act on a record

1. Before you ask about a trade-off, look for a record from the affected entry.
   Start with `uv run devkit docs choices --owner <ID>`. Compare the scope with
   `uv run devkit docs choices --subject <key>` and `uv run devkit docs choices --area <area>`.
   Check relevant `direction/intents/` summaries for area-free or unadopted records.
   For an explanation, add `--mode <key>` for each concrete mode. With a feature or no selector,
   you can add `--path <file>` per workspace-relative file, even before it exists.
   Use matches for discovery and follow purposes for context. Neither grants authority or implies adoption.
   Open the matching Situation and Basis, including incomplete records. Check the original clause in force,
   actor, entry, exceptions and partial replacements. Use no keyword or embedding search, even on retry.
2. If no record covers the choice, follow relevant rules and their citations. For a missing link,
   page through `uv run devkit docs list decision --format json` in the affected namespace.
   Only as a last resort for gaps or absence, finish all relevant metadata pages, including
   `uv run devkit docs choices --all-namespaces`. Use `--offset` and open only relevant sources.
   Limit negative findings to verified scope. Name unchecked pages and missing evidence.
   If a decision settles the choice, act without asking and add a record if the choice can come back.
3. Apply the priority to every case within `Situation`, also when no example names it. Do not ask again.
4. Ask the responsible person only in these cases. "Who can change a commitment?" in `living-spec-writing` states the
   limits of your discretion and how to ask:
   - The change would alter the commitment: it reverses the priority, passes the accepted cost or removes a choice left
     open, alone or together with earlier changes.
   - Governing decisions conflict and none states which comes first.
   - The record does not settle the choice, and it goes beyond your discretion.
5. If the record differs from the decision it cites, or a later decision replaces that one, follow the decision in force
   and correct the record.
6. If the source cannot be found, follow the current rules, report the gap and leave the commitment unchanged.

## Record what is already settled

1. Collect the decisions of the responsible person: an ADR that says the owner chose or accepted it, or that a person
   accepted, or an explicit instruction. From an ADR take the decision outcome and the accepted downside. Drivers
   explain them and set no priority of their own. A habit, a passing check, an agent's note and a choice that only a
   gate policy accepted are no sources; leave the last in its ADR. `status: accepted` does not show who accepted an
   ADR. If neither its text nor the records of its work name the person, follow the ADR, write no record from it and
   report the gap.
2. Write only what a source says. Name in `Basis` the ADR that holds the decision, never the record itself. If only a
   work record or an instruction holds it, write the ADR first: when a cited work record completes, the lookup drops
   the Intent record.
3. If the sources state no bound for the cost, write "no bound stated". If they name no bearer, leave the bearer out.
   Do not ask for either unless the present work depends on it.
4. Leave out anything you infer and list it for the caller.
5. If every priority, cost and freedom has a source, add the record without asking for confirmation. Quote its
   `Priority` in your report so that the person can correct it.

## Keep a new answer

1. In a question to the person, name any rule that an option departs from, and put the cases it covers into each option.
   If the choice can come back, offer an option for all later cases.
2. If the answer covers later cases, record it before the task ends, also when it leads to no other change. Write the
   decision in an ADR under the project's development approach, then widen or add one Intent record that cites it.
3. If neither the question nor the answer names later cases, apply the answer to this task only. If the same choice
   comes back, ask once more with an option for all later cases.

## Sections

Start from the `intent` template at `direction/intents/<area>/<key>.md`. If the situation spans several areas, write
`Owning area: none` and use the area where the trade-off came up in the path. Keep the record short. Copy no rule; cite
its ID.

- `Situation`: who is affected and when, wide enough for later cases that the decision covers.
- `Priority`: which goal comes first and the accepted cost.
- `Left open`: the freedoms that this trade-off touches, not everything the rules leave open. If the sources name
  none, write "none stated".
- `Ask first`: the fixed sentence of the template, which follows from the priority and needs no source. Then name the
  typical changes that cross it and any further case that a source reserves for the person.
- `Examples`: one ordinary case and one boundary case, each with the governing rule, or the ADR when no rule exists.

If priorities differ between two situations, write two records with the same `Subject` and different `Scope`. Delete
the `Owning area` line when another source of the subject declares it, because a subject has one per docs root. When a
decision changes, change its record and examples in the same change. Set `status: retired` in the frontmatter when the
trade-off no longer comes up or one rule answers it everywhere, leave the file in place and remove the `Applies` lines
that name it.

## Optional associations

For each path or purpose, check that the named human decision in `Basis` covers the association.
Omit unsupported associations. Keep all five required sections and the record's `Scope`.

- For file coverage, add a nonempty `paths` list to the frontmatter. Quote patterns such as
  `"packages/shop/src/cart/**"` and `"packages/shop/tests/cart/test_*.py"`.
  Match the whole workspace-relative path case-sensitively, including dotfiles.
  Use `*` within a segment and a whole `**` for zero or more segments.
  Use single forward slashes between segments. Omit drive prefixes, absolute paths, `.` and `..` segments,
  control characters, backslashes, `?` and brackets.
- For broader goals, add one `## Purpose` section. Put one visible, unindented declaration per line directly
  under it, for example `Advances: global/intent/accessible-checkout`.
  Name a different whole record in the same root or `global`, without an area or fragment.
  Check both keys are unique and follow every branch to rule out cycles.
  Treat planned parents as planned evidence only. Replace or remove links to retired parents.
- For a package refinement, check the same consumer adopts the exact project passage for that subject
  and mode. Verify `Within` against the project grant. A sibling's adoption, path match or purpose link
  cannot supply it. Preserve protected freedoms even when a narrower pattern matches.

## Check

Run `uv run devkit docs choices --subject <subject-key> --namespace <root> --text`. It lists the declared sections of
the record and reports an ID in `Basis` that does not resolve. Check the rule IDs in the body yourself. A feature that
follows the record adopts all of it with two consecutive lines in its own document:

```text
Scope: <mode-key or all>
Applies: <root>/intent/<key>
```

For associations, rerun the subject query with `--mode <key>` and check each purpose against its source.
Check coverage separately with `uv run devkit docs choices --namespace <root> --mode <key> --path <file>`.
After an area move, keep the same `<root>/intent/<key>` and verify the new source locations.
Fix each `DOCS_CHOICES_INCOMPLETE` warning and repeat until the expected matches and links appear without warnings.
