<!-- devkit-docs managed guide sha256=7cdd03f15e06789cbf4bde65efa55d0348ff4336adf111e9c4de3f1bb3fcb380 -->
> Managed by devkit-docs. Keep project notes in `LOCAL.md` beside this file. Read it when present. Do not edit this guide.

# Reference and Research Materials

Keep source reports, clippings and experiments in their original form. A source can be worth saving
before you know where it will be used. Leave routine run output in local logs or build artifacts.

## Finding and retaining evidence

Use a short reading path and a directory pattern for material without IDs. For example, run
`git ls-files -- docs/reference/materials/` to find tracked files. Avoid maintaining a second
inventory by hand.

For a result another person will rely on, keep the build or input identity, observation, limits and
source location together. Update the same claim when retesting it. Preserve a meaningful original
failure and its decisive recheck. An unchanged pass needs no new entry. If a local artifact is
missing, identify the gap before relying on that claim.

## From evidence to knowledge

Keep project terms in `reference/background/glossary.md`. When the user requests curation or a
workflow explicitly enables it, read `knowledge-writing`. In `docs/reference/knowledge/<topic>/`,
use `knowledge.md` for a verified finding or `knowledge-glossary.md` for short definitions.
Copy the template from `.devkit/managed/docs/templates/`. Cite the supporting passage and state the
limits of the finding.

---

## Formats
- **Format-Agnostic**: Store reference materials in any format, including Markdown (`.md`), JSON, plain text, code snippets, or diagrams.
- **No Mandatory Metadata**: Creation dates and modification histories are managed by Git commit history; unnecessary frontmatter metadata is not enforced.
- **Project Autonomy**: File naming conventions and subfolder structures can be determined freely to suit each project's context.

---

## Source notes
So readers and agents know why a material is kept, follow these recommendations:

1. **Top Purpose Note (for Markdown files)**:
   - Add a 1-2 line note at the top of the file stating the collection purpose or source.
   ```markdown
   > **Purpose**: Scraped official documentation to verify webhook timeout retry policies.
   ```

2. **Accompanying Meta Files (for raw or read-only data)**:
   - For raw files that cannot be edited (`schema.sql`, `openapi.json`, etc.), place a `<filename>.meta.md` alongside to briefly describe the collection purpose and source links.
