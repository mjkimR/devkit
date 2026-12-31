<!-- devkit-docs managed guide sha256=71263174986e945c948d23529273ff65147956a3b599644558d7ccd4ffb508ac -->
> Managed by devkit-docs. Keep project notes in `LOCAL.md` beside this file. Read it when present. Do not edit this guide.

# Use Cases

Describe one goal an actor would pursue independently. Keep the steps together even if they cross
several features.

---

## 1. Directory Structure & File Naming

Use cases reside in subdirectories partitioned by goal area. The area represents a categorizing shelf and does not need to match `behavior/capabilities/` areas.

```text
usecases/
├── README.md
├── LOCAL.md                   # optional project notes
├── <area-1>/                  # e.g., onboarding, checkout, operations
│   └── UC-<slug>.md
└── <area-2>/
    └── UC-<slug>.md
```

- File name is `UC-<slug>.md` and frontmatter `id` matches the file stem without sequence numbers.
- Frontmatter `area` must match the parent directory name. Keep use cases in area directories.
  Reserve the project’s `docs/behavior/usecases/` root for the shared `README.md` and optional `LOCAL.md`.
- Reuse a matching goal area or create one for the first use case. When moving a use case,
  update `area` and relative links. Keep the `id` unchanged.
- Conventions are checked by `RULE-id-convention`, and `devkit rules fix` aligns `id`, `area`, and H1 heading token to the path.

## 2. Authoring Principles

`.devkit/managed/docs/instructions/usecase-writing.md` sets how to write the goal, steps, extensions, sequence
diagram and acceptance scenarios.
Number the success steps. Attach each exception to the step where the outcome changes.
For example, if step 2 checks the selected orders, extension 2a covers an empty selection.
Give a concrete Given/When/Then example for the result. Cite the relevant UX element at the step
where the actor uses it. Link each capability listed in `capabilities:` back through its `usecases:`.

---

## 3. Template & CLI Discovery
- **Authoring a New Use Case**: Copy and adapt `.devkit/managed/docs/templates/usecase.md`.
- **Listing Registered Use Cases**: Dynamically discover use cases via CLI frontmatter parsing grouped by area:
  ```bash
  devkit docs list usecase
  devkit docs list usecase --area <area>
  ```
