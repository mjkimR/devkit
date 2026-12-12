# Docs compress checklist

Find filler and duplication, so each document says what it must in the fewest words. Compression removes words, not
information.

## 1. Review questions

AI filler:

- Pre-announcements and recaps: "This section covers", "In summary", closing paragraphs that restate the section.
- Filler phrases: "It's important to note", "please note", "simply", "just", "easy", "at this time".
- Inflated words: "serves as" or "boasts" for "is" or "has"; "leverage", "robust", "seamless", "comprehensive",
  "crucial", "delve".
- Negative parallelism ("not just X but Y") and reflexive three-item lists.
- Trailing significance clauses ("..., ensuring reliability") and assurances ("is designed to").
- Generic sections ("Benefits", "Challenges", "Future work") with no project-specific fact.
- Excess formatting: bold on every line, bullets for continuous prose, a heading over every paragraph.

Duplication:

- The same fact, procedure or table in several documents: propose one canonical place, the one closest to its owner
  or most often linked, and links from the others.
- Content repeated inside one document, such as an introduction that previews every section.

Volatile detail:

- File lists, directory trees, counts and option enumerations the code already defines: propose a pointer to the
  source or the stable rule behind the list.

Transition prose and navigation:

- Check transition prose for a live compatibility promise, warning or unique fact to keep.
- Check pointer-only sections for navigation value before treating them as filler.

For every candidate:

- Before proposing a cut, search tests and contract markers with `rg` or an available equivalent for the
  affected wording, headings, counts and paths. Inspect each match in context.
  - Name each affected check and its constraint in the proposal. Preserve the constraint or raise the conflict
    in the decision round. A match authorizes no test edit.
  - If evidence is unavailable, record the gap and withhold any preservation claim.

## 2. Dispositions

- Removing filler, recaps and formatting noise, and collapsing duplication inside one document: change, behavior
  preserved.
- Deleting a whole section, choosing the canonical place across owners or audiences, or replacing volatile detail a
  reader relies on offline: present it with both sides' cost; the decision round decides.
- Duplication across repositories: propose defer with a destination.

## 3. Guards

- Never alter protected content: code blocks, inline code, identifiers, commands, flags, paths, URLs, link targets,
  frontmatter and tables of literal values, except a volatile-detail block the decision round replaces.
- Keep every fact: if a sentence carries one fact among filler, keep the fact.
- Keep the document's language and register; translate nothing and restyle no sentence that is already tight.
- Keep warnings, caveats and safety notes, however they sound.
- Never join lines or strip whitespace to make a document look shorter.
- Leave agent instruction files (`AGENTS.md`, `SKILL.md`) terse but intact; present removing their repetition as a
  decision, since it is sometimes deliberate emphasis.

## 4. Evidence an agreed change records

- A diff of each document showing no lost fact, command or link.
- Links into removed or merged sections still resolving.
- `git diff --check` clean.
