# [RULE-capability-rule-ids] Capability Rule IDs

## 1. Overview

A rule of a capability or invariant document is a numbered list item that starts at column 0 and whose text opens with a bold name:
`1. **Name**: ...`. Its ID is `<document ID>#<slug>`. The slug is the explicit ID written right after the bold name,
`1. **Name** {#<id>}: ...`, when the rule has one; otherwise it is computed from the bold name on every parse:
code-span text kept without its backticks, apostrophes dropped, accented letters folded to ASCII and other non-ASCII
characters dropped, lower-cased, and every other run of characters outside `a-z` and `0-9` turned into one `-`,
trimmed at both ends. `` **Use `--force` now** `` gives `use-force-now`; `**장비 강화** {#equipment-upgrade}` gives
`equipment-upgrade`. Documents, background files, quick references and tests cite a rule by that ID, so a slug must name
exactly one rule of its document.

- **Phase and severity**: `linter`, `error`.
- **What is checked**: the targeted capability (`CAP-`) and invariant (`INV-`) documents, current ones unless named explicitly.
- **What is not**: bullets, indented (nested) items, numbered items without a leading bold name, and items inside
  fenced or indented code or HTML comments, which are not rules. The same slug in two capabilities is two rules.

## 2. Cause of Violation

Reported at the rule's line:

- Two or more rules of one document share a slug, explicit or derived: `rule ID <document ID>#<slug> is shared with the
  rule at line <n>`, at every rule sharing it. There is no automatic suffix.
- A rule without an explicit ID has a bold name that yields no slug (no ASCII letter or digit survives, as in a name
  written in Korean): `rule name '<name>' yields no ASCII slug for a rule ID`.
- An explicit ID is not a valid slug (`[a-z0-9]` words joined by single `-`):
  `explicit rule ID '{#<declared>}' is not a valid slug ([a-z0-9] words joined by '-')`.

## 3. Remediation

Not fixable; each message's remediation names the text to write.

- **No ASCII slug**: add an explicit ID right after the bold name, before any colon or marker:
  `1. **장비 강화** {#equipment-upgrade}: ...`. Write the ID in lower-case ASCII letters and digits joined by single
  `-`, short and unique in the document, then cite the rule as `<document ID>#equipment-upgrade`.
- **Malformed explicit ID**: correct it to that grammar, for example `{#Equipment_Upgrade}` to
  `{#equipment-upgrade}`.
- **Shared slug**: rename one of the rules so its bold name is unique, or give one an explicit ID.

Adding, changing or removing an explicit ID, or renaming a rule without one, changes the rule's ID, and no alias keeps
the old one: search the old `<document ID>#<slug>` and update every citation in the same change. Read the
`docs:capability-writing` instruction before naming a rule.

## 4. Configuration

No settings.

## 5. Exceptions

No inline suppression.

## 6. Example

```markdown
1. **Identity**: The viewer MUST resolve canonical IDs before aliases.
...
1. **Supersession identity**: Rows sort by canonical ID.
1. **장비 강화** {#equipment-upgrade}: [planned] Each upgrade level MUST cost more.
```
