# Capabilities

A directory managing the durable system capabilities (Living Spec) provided by devkit.

---

## 1. Directory Structure & File Naming

Capabilities are partitioned into subdirectories by functional area:

```text
capabilities/
├── README.md
├── distribution/
│   └── CAP-DIST-<slug>.md
├── governance/
│   └── CAP-GOV-<slug>.md
├── delivery/
│   └── CAP-DLV-<slug>.md
├── worktree/
│   └── CAP-WT-<slug>.md
├── gate/
│   └── CAP-GATE-<slug>.md
├── compact/
│   └── CAP-CMP-<slug>.md
├── search/
│   └── CAP-SRCH-<slug>.md
├── host/
│   └── CAP-HOST-<slug>.md
├── integration/
│   └── CAP-INT-<slug>.md
├── generated/
│   └── CAP-GEN-<slug>.md
├── advisory/
│   └── CAP-ADV-<slug>.md
├── cli/
│   └── CAP-CLI-<slug>.md
├── collaboration/
│   └── CAP-COLL-<slug>.md
├── documents/
│   └── CAP-DOCS-<slug>.md
├── harness/
│   └── CAP-HARN-<slug>.md
├── traceability/
│   └── CAP-TRACE-<slug>.md
└── viewer/
    └── CAP-VIEW-<slug>.md
```

- File name is `CAP-<AREA>-<slug>.md` and frontmatter `id` matches the file stem without sequence numbers.
- Frontmatter `area` matches the parent directory name.
- First heading opens with the token `[CAP-<AREA>-<slug>]`.

### Areas and owning packages

The owning package is the package whose source implements the area's capabilities, read from their `entrypoints`;
packages after the first own some of the area's capabilities. Areas are grouped by the layer of their first owning
package, following `ARCH-05-1-containers`.

#### Foundation and runtime libraries

| Area | Prefix | Owning packages |
| --- | --- | --- |
| `advisory` | `CAP-ADV` | `devkit-advisory`; the `advisory` bundle and its rules in `devkit-dist` |
| `cli` | `CAP-CLI` | `devkit-cli`; the `cli-tool` bundle in `devkit-catalog` |

#### Platform and delivery

| Area | Prefix | Owning packages |
| --- | --- | --- |
| `distribution` | `CAP-DIST` | `devkit-dist`; the `essential` bundle in `devkit-essential` |
| `host` | `CAP-HOST` | `devkit-dist` |
| `search` | `CAP-SRCH` | `devkit-dist` |
| `governance` | `CAP-GOV` | `devkit-agt`; lifecycle rules in `devkit-development` |
| `gate` | `CAP-GATE` | `devkit-agt` |
| `worktree` | `CAP-WT` | `devkit-agt` |
| `compact` | `CAP-CMP` | `devkit-agt` |
| `generated` | `CAP-GEN` | `devkit-agt` |
| `integration` | `CAP-INT` | `devkit-agt`; the `git-operator` subagent of the `development` bundle in `devkit-development` |
| `harness` | `CAP-HARN` | `devkit-agt`, `devkit-docs`, `devkit-development`; the `command-design` bundle in `devkit-catalog` |
| `delivery` | `CAP-DLV` | `devkit-agt` (workflow engine), `devkit-development` (SDD and Adaptive), `devkit-dispatch`, `devkit-dev` (release handbook); content bundles in `devkit-essential` and `devkit-catalog` |
| `documents` | `CAP-DOCS` | `devkit-docs` |
| `collaboration` | `CAP-COLL` | `devkit-development` |
| `traceability` | `CAP-TRACE` | `devkit-development`, `devkit-docs` |

#### Optional CLI extensions

| Area | Prefix | Owning packages |
| --- | --- | --- |
| `viewer` | `CAP-VIEW` | `devkit-viewer` |

## 2. Authoring Principles

1. **Durable Functional Specification**: Define permanent system capabilities and responsibilities, not transient tickets.
2. **M:N Association with Use Cases**: Reference associated use cases using `UC-<slug>` identifiers in the frontmatter `usecases:` list.
3. **Normative Force**: Express contracts explicitly using RFC 2119 keywords (`MUST`, `SHOULD`, `MAY`).
4. **Summary**: Provide a 1-2 sentence English summary in frontmatter (embedded by document search).

## 3. Module References

Capabilities define behavior and contracts. System structure belongs in `../architecture/`; CLI/API usage,
configuration tables, and executable examples live in [Module References](../../reference/development/reference/README.md).
