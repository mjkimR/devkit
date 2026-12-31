<!-- devkit-docs managed guide sha256=5b9d41bf9ab4f5f80122d045134fe113638f0ac709b42af04de5320d3be157d6 -->
> Managed by devkit-docs. Keep project notes in `LOCAL.md` beside this file. Read it when present. Do not edit this guide.

# Capabilities

Describe what a feature guarantees, its scope and the interface its callers use.
Read `capability-writing` in `.devkit/managed/docs/instructions/` before writing rules.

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
1. Keep interface commitments here. If the subject has an invariant document, list its ID in `invariants:`
   and edit its behavior rules only there. Otherwise keep those rules in the capability.
   For shared state or results, read `invariant-writing` before creating
   `docs/direction/invariants/<area>/INV-<slug>.md` from `invariant.md`.
2. Write one observable response per rule using EARS and an RFC 2119 keyword.
   For example, “WHEN the export completes, the exporter MUST report the number of rows written.”
   Give the rule a short bold name and cite its enforcing rule or test when available.
   Mark a future rule `[planned]` or use `status: planned` for a wholly proposed contract.
3. List each `UC-<slug>` that depends on this capability in `usecases:` and link back through `capabilities:`.
   If none depends on it, keep `usecases: []`.
