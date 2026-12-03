# [RULE-capability-rule-ids] Capability Rule IDs

## 1. Overview

A capability rule is a numbered list item that starts at column 0 and whose text opens with a bold name:
`1. **Name**: ...`. Its ID is `<CAP ID>#<slug>`, computed from the bold name on every parse: code-span text kept
without its backticks, apostrophes dropped, accented letters folded to ASCII and other non-ASCII characters dropped,
lower-cased, and every other run of characters outside `a-z` and `0-9` turned into one `-`, trimmed at both ends.
`` **Use `--force` now** `` gives `use-force-now`. Documents, steering files, quick references and tests cite a rule by
that ID, so a slug must name exactly one rule of its document.

- **Phase and severity**: `linter`, `error`.
- **What is checked**: the targeted capability documents (`CAP-`), current ones unless named explicitly.
- **What is not**: bullets, indented (nested) items, numbered items without a leading bold name, and items inside
  fenced or indented code or HTML comments, which are not rules. The same slug in two capabilities is two rules.

## 2. Cause of Violation

Reported at the rule's line:

- Two or more rules of one document share a slug: `rule ID <CAP ID>#<slug> is shared with the rule at line <n>`, at
  every rule sharing it. There is no automatic suffix.
- A bold name yields no slug (no ASCII letter or digit survives): `rule name '<name>' yields no slug for a rule ID`.

## 3. Remediation

Not fixable. Rename one of the rules so its bold name is unique in the document, keeping it short. Renaming changes
the rule's ID and no alias keeps the old one: search the old `<CAP ID>#<slug>` and update every citation in the same
change. Read the `docs:capability-writing` instruction before renaming.

## 4. Configuration

No settings.

## 5. Exceptions

No inline suppression.

## 6. Example

```markdown
1. **Identity**: The viewer MUST resolve canonical IDs before aliases.
...
1. **Supersession identity**: Rows sort by canonical ID.
```
