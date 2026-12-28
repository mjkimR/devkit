# Entry and loader trial

At `26cdd023f4c0c420719ef855d5d3d96923e15c4d` the materials rule begins at
`CAP-GOV-spec-rules#materials`. The relevant background, global selection and reader clauses
are `CAP-DOCS-document-model#steering-documents`, `CAP-DOCS-namespaces` section 3.3 and
`CAP-DOCS-document-model#memo-writes`. These replace the draft's shifting line references.

## Simulated source

These invented records test a template. No claim about a real tool follows.

- `MAT-export-demo` revision 1, Placement. In unrotated frames with top-left coordinates,
  the pivot locates the character. The anchor lies 12 pixels right of the canvas origin.
  The frame starts 5 pixels right of that origin. Subtract the offset when placing the anchor.
- `MAT-export-demo` revision 2, Placement. The exporter already returns frame coordinates.
  Subtracting the offset twice shifts the sprite.
- `MAT-rotation-demo` revision 1, Mount. On the bench fixture, the pivot is the pin around which
  the arm turns. No pin geometry was tested elsewhere.

## Template examples

Read the first as `animation/glossary.md` in global scope and the second as
`equipment/glossary.md` in a registered package. Here and below paths start under
`reference/knowledge/`. The last example is `animation/KN-trim-offset.md`.

```markdown
---
id: KN-animation-glossary
type: glossary
title: Sprite placement
summary: "Defines terms used to align a sprite with a canvas."
when: ["Placing a trimmed character frame"]
---
# [KN-animation-glossary] Sprite placement

## Pivot {#pivot}
Definition: The reference point used to position the character.
Terms: Placement point
Equivalent: 피벗
When: A sprite jumps between frames.
Evidence: `MAT-export-demo` | Placement | 1 | 2026-12-28 | Unrotated sprites only

## Frame origin {#origin}
Definition: The upper left corner of a trimmed frame.
When: Converting coordinates.
Evidence: `MAT-export-demo` | Placement | 1 | 2026-12-28 | Top-left coordinates only
```

```markdown
---
id: KN-equipment-glossary
type: glossary
title: Bench fixture
summary: "Describes parts of an articulated test fixture."
when: ["Inspecting a rotating arm"]
---
# [KN-equipment-glossary] Bench fixture

## Pivot {#pivot}
Definition: The pin about which the arm turns.
Equivalent: 회전축
When: Identifying the joint.
Evidence: `MAT-rotation-demo` | Mount | 1 | 2026-12-28 | Bench fixture only
```

```markdown
---
id: KN-trim-offset
type: method
title: Trim offset
terms: [Frame displacement]
summary: "Converts a canvas anchor to frame coordinates after a trim."
when: ["Feet move after cropping transparent margins."]
related: [KN-animation-glossary]
---
# [KN-trim-offset] Trim offset

Equivalent: 잘라낸 여백의 오프셋

## Canvas input

For `KN-animation-glossary#pivot` take the canvas x coordinate and subtract the
trimmed frame's x offset. With 12 and 5 pixels the result is 7. Adding 5 recovers 12.
Evidence: `MAT-export-demo` | Placement | 1 | 2026-12-28 | Unrotated, same scale and orientation

## Frame input

Keep the given coordinate. Subtraction here would move the character twice.
Evidence: `MAT-export-demo` | Placement | 2 | 2026-12-28 | Already in frame coordinates
```

## Walkthrough

1. Match `pivot` inside each document. The same word selects two different sources.
   A display-derived key changes to `sprite-pivot` on editing the first heading.
   With the suffix intact, both citations retain their original targets.
2. Promote the first entry into `KN-sprite-pivot`. Use `concept`, move its term and situation
   into `terms` and `when`, and keep the equivalent and evidence in its body. Change the
   method's prose citation to the new page ID. Its `related` still points to a valid glossary.
   The graph now has one incoming method citation for the new page. The equipment entry
   and `origin` are unchanged. The old animation fragment fails resolution.
3. Move the page to `placement/`. Its incoming citation survives and only its topic and
   path change. Changing a display-derived identity instead would have needed link repairs
   in step 1. A parallel catalog would have needed edits in steps 2 and 3.

## Planning check

Using the shared `devkit_core.core.frontmatter.parse` on the three fenced examples yielded
three complete headers. In-memory heading and evidence checks found three distinct addresses
and five evidence rows. The heading edit preserved its key. Replacing the sibling key with
`pivot` produced two matches in one file. Replacing the one incoming method citation with
the promoted ID left no occurrence of the old address there. These checks model the proposed
syntax. The production parser does not implement entry lookup yet.

## Boundary cases from review

The materials path check in `governance/services/documents.py:147-149` matches any
`/materials/`. Reserve that topic before checking the exemption. A package whose name is
`materials` is distinguishable by its registered docs root. Test it separately.

For a staged promotion, first leave the method link unchanged. The removed key is the
changed construct. Report its old location with the method citation as evidence.
For a deleted glossary use the deleted declaration, even when the only remaining pointer
is in an ID-free quick reference. For deletion of a cited material report the removed
material identity with the remaining knowledge source row. Repair each live reference and
expect no residual finding. A topic move preserves resolution throughout.
`governance/services/documents.py:140-144` explains why an ordinary targeted check alone
cannot detect the untouched source. `ADR-change-scoped-rule-notices` provides deletion spans
independently of severity.

## Read path checked against source

Paths below are relative to `packages/devkit-docs/src/devkit_docs/features/` except where noted.

- `documents/repositories/index.py:272-297` rebuilds global maps with a supplied reader.
  `documents/repositories/memo.py:493-513` permits a lazy read and disables creation.
  `evidence/usecases/area.py:214-221` already uses this distinction. Preserve the default
  UTF-8 newline handling to keep offsets exact.
- `documents/usecases/browse.py:316,338,399,428` and `evidence/usecases/show.py:299,343`
  reach the default loader or call extensions. `documents/usecases/search.py:221`
  uses the same default loader for the generic kind filter. `documents/services/active_work.py:42-57`
  passes documents to the provider. In `packages/devkit-development/src/devkit_spec/features/scope/services/active_work.py:120,142`
  the checkout loads again. A supplied reader on the first call alone therefore fails the
  no-write guarantee. Bind the same reader for nested default loads during this invocation,
  preserving explicit reader/file arguments. Restore the binding on failure and success.
- `evidence/repositories/collection.py:3-23` starts a separate pytest process and writes
  a contract index. `evidence/usecases/validate.py:64` can load the default index there.
  An in-process reader binding cannot cover that subprocess. Keep mixed rule and knowledge
  reads separate. Existing rule calls retain all evidence guarantees.
- `documents/models/ids.py:47-70` derives rule prefixes from kinds with rules. Keep that
  distinction for contract markers. Carry an entry field alongside the existing rule field.

The Scout considered a ban on memo reads. Only generation is prohibited. This trace and the
fixture exercise are Planning evidence. Instrument filesystem effects in Development.
