# Use Cases

A directory managing how each actor reaches a goal through the system: the main success scenario, its extensions,
postconditions and concrete acceptance criteria.

---

## 1. Directory Structure & File Naming

Use cases reside in subdirectories partitioned by goal area. The area represents a categorizing shelf and does not need to match `capabilities/` areas.

```text
usecases/
├── README.md
├── <area-1>/                  # e.g., onboarding, checkout, operations
│   └── UC-<slug>.md
└── <area-2>/
    └── UC-<slug>.md
```

- File name is `UC-<slug>.md` and frontmatter `id` matches the file stem without sequence numbers.
- Frontmatter `area` must match the parent directory name. Only `README.md` resides directly under `usecases/`.
- Create a new area once 3 or more use cases cluster around the same goal area; before that, place use cases in the closest existing area. Moving a use case between areas only requires moving the file and updating `area`; the `id` remains unchanged.
- Conventions are checked by `RULE-id-convention`, and `devkit rules fix` aligns `id`, `area`, and H1 heading token to the path.

## 2. Authoring Principles

1. Follow one primary actor to an independent goal in numbered steps, even across APIs or packages.
2. Key each refusal, failure or alternative to its step. Name the applicable stable code and where the flow resumes or ends.
3. Give each distinct outcome a Given/When/Then example naming the main scenario or extensions it covers.
   Group inputs only when the result and the actor's next action match.
4. List the capabilities the steps rely on in `capabilities:` and link back through `usecases:`.
   Keep detailed contracts in the capability.

Add a Mermaid sequence diagram only when it clarifies a handoff.
The steps remain authoritative. See [devkit use case examples](https://github.com/mjkimR/devkit/blob/main/docs/usecases/README.md).

---

## 3. Template & CLI Discovery
- **Authoring a New Use Case**: Copy and adapt `.devkit/managed/docs/templates/usecase.md`.
- **Listing Registered Use Cases**: Dynamically discover use cases via CLI frontmatter parsing grouped by area:
  ```bash
  devkit docs list usecase
  devkit docs list usecase --area <area>
  ```
