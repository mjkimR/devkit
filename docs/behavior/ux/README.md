<!-- devkit-docs managed guide sha256=84d52a02b5ef39c87dd01aaddc134a89c5e219542ae750662bbd21976467eadc -->
> Managed by devkit-docs. Keep project notes in `LOCAL.md` beside this file. Read it when present. Do not edit this guide.

# UX Documents

A directory managing what a person sees and operates: one document per screen, modal or panel, with its purpose,
content, states and interactions. A use case step cites the screen it happens on; each interaction names the step
it serves. If the project has no user interface, keep the shared `README.md` and skip UX documents.

---

## 1. Directory Structure & File Naming

UX documents reside in subdirectories partitioned by area, like use cases.

```text
ux/
├── README.md
├── LOCAL.md                   # optional project notes
└── <area>/                    # e.g., account, checkout
    └── UX-<slug>.md
```

- File name is `UX-<slug>.md` and frontmatter `id` matches the file stem without sequence numbers.
- Frontmatter `area` must match the parent directory name; `element` is `screen`, `modal` or `panel`.
- Conventions are checked by `RULE-id-convention`; links to use case steps by `RULE-ux-links` and
  `RULE-ux-coverage`.

## 2. Authoring Principles

1. **One element per document**: the use case carries the task flow; the Interactions table's targets give the
   transitions.
2. **Text contract**: content is written as prose regions and a content tree, never as a character-cell layout; the
   wireframe medium stays the project's, linked from the optional Evidence section.
3. **Objects**: name objects by glossary terms; their representations and calls to action per role live in the
   root background file `docs/reference/background/ux-objects.md` for shared rows, created only when shared rows are needed.
   For namespace UX, read the existing root and `docs/packages/<name>/reference/background/ux-objects.md` registers together;
   create the namespace register only for needed local rows and put namespace-specific rows there.

---

## 3. Template & CLI Discovery
- **Authoring a New UX Document**: Copy and adapt `.devkit/managed/docs/templates/ux.md`, following the `ux-writing`
  instruction.
- **Listing Registered UX Documents**:
  ```bash
  devkit docs list ux
  devkit docs list ux --area <area>
  ```
