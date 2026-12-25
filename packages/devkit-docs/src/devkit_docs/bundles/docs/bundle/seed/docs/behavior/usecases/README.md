# Use Cases

A directory managing how each actor reaches a goal through the system: the main success scenario, its extensions,
postconditions and concrete acceptance criteria.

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
- Create a new area once 3 or more use cases cluster around the same goal area; before that, place use cases in the closest existing area. Moving a use case between areas only requires moving the file and updating `area`; the `id` remains unchanged.
- Conventions are checked by `RULE-id-convention`, and `devkit rules fix` aligns `id`, `area`, and H1 heading token to the path.

## 2. Authoring Principles

`.devkit/managed/docs/instructions/usecase-writing.md` sets how to write the goal, steps, extensions, sequence
diagram and acceptance scenarios.
Link each capability listed in `capabilities:` back through its `usecases:`.

---

## 3. Template & CLI Discovery
- **Authoring a New Use Case**: Copy and adapt `.devkit/managed/docs/templates/usecase.md`.
- **Listing Registered Use Cases**: Dynamically discover use cases via CLI frontmatter parsing grouped by area:
  ```bash
  devkit docs list usecase
  devkit docs list usecase --area <area>
  ```
