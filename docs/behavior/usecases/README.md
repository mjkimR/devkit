<!-- devkit-docs managed guide sha256=c8120ffd4fc5f27f9626c507070bf7ba26c26c3b9cc06089ba0fd1c339bad4d5 -->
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
├── <area-1>/                  # e.g., onboarding, checkout, operations
│   └── UC-<slug>.md
└── <area-2>/
    └── UC-<slug>.md
```

- File name is `UC-<slug>.md` and frontmatter `id` matches the file stem without sequence numbers.
- Frontmatter `area` must match the parent directory name. Only `README.md` resides directly under `behavior/usecases/`.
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
