# Capabilities

A directory managing the durable system capabilities (WBS Functional Decomposition) provided by the system.

---

## 1. Directory Structure & File Naming
Create subdirectories by functional area, and write individual capability documents within them:

```text
capabilities/
├── README.md
├── <area-1>/                  # e.g., auth, billing, notification, etc.
│   └── CAP-<AREA>-<slug>.md   # <AREA> is uppercase abbreviation of area (e.g., auth -> AUTH)
└── <area-2>/
    └── CAP-<AREA>-<slug>.md
```

- File name is `CAP-<AREA>-<slug>.md` and frontmatter `id` matches the file stem without sequence numbers.
- Frontmatter `area` must match the parent directory name.
- Conventions are checked by `RULE-id-convention`, and `devkit rules fix` aligns `id`, `area`, and H1 heading token to the path.
- **Authoring a New Capability**: Copy and adapt `.devkit/managed/docs/templates/capability.md`.
- **Listing Registered Capabilities**: Dynamically discover capabilities via CLI frontmatter parsing:
  ```bash
  devkit docs list capability
  devkit docs list capability --area <area>
  ```

## 2. Authoring Principles
1. Express supported guarantees with RFC 2119 keywords (`MUST`, `SHOULD`, `MAY`). Omit incidental behavior.
2. List each `UC-<slug>` that depends on this capability in `usecases:` and link back through `capabilities:`.
   If none depends on it, keep `usecases: []`.
