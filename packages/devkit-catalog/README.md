# devkit-catalog

Opt-in content bundles for `devkit sync`. Installing the wheel makes every bundle
below available, but none declares `auto_select`: a bundle is deployed only once
the project selects it with `devkit add`, and a preset picks its assets.

| Bundle | Presets (default first) | Contents |
| --- | --- | --- |
| `deep-research` | `core` | Explicit discovery for half-formed ideas and bounded research with retained evidence, under either development approach |
| `app-uiux-improve` | `core` | User-invoked UI/UX improvement for software interfaces: proportionate object framing, optional local perspectives or a user-selected Impeccable session, and implementation through the consumer workflow |
| `design-explore` | `core` | User-invoked general solution design with optional local premise exploration, mechanisms and tradeoffs; conversation-first result |
| `pilot-debrief` | `core` | User-invoked debrief of one agent session's workflow friction, with an optional start-mode observation log; conversation-first triage with proposed dispositions |
| `response-style` | `all` | Answer-first user-facing replies that keep decision-critical facts, with configurable conversation language |
| `maintenance` | `all` | A manual checklist sweep over CLI surface, refactoring, performance, tests and docs drift |
| `command-design` | `core` | Creation-time guidance for necessary justfile, CLI and MCP entry points; one conditional instruction, no always-loaded pointer |
| `cli-tool` | `all`, `guide` | Structure guide for agent-facing click tools on `devkit-cli`, with rules for the feature layout, layer imports, command boundaries, library output and heavy imports; `CAP-CLI-agent-cli-toolkit` |

```bash
uv add --dev "devkit-catalog @ git+https://github.com/mjkimR/devkit.git#subdirectory=packages/devkit-catalog"
uv run devkit status --bundles                       # catalog bundles are listed as unselected
uv run devkit add response-style                    # an opt-in catalog bundle
```

Adaptive development ships in [devkit-adaptive](../devkit-adaptive/README.md).

Catalog skills that delegate spawn the `role-worker` subagent that the `docs` bundle of devkit-docs ships. Without
that bundle (`[presets] docs = false`, or devkit-docs not installed) they stop the delegation and report the
deselected `docs` bundle as its cause.

## Deep research

`uv run devkit add deep-research` explicitly selects the research bundle. It installs with devkit-docs and catalog,
needs no devkit-spec and runs under either development approach without reading or changing it. Its entry declares
`invocation = "user"` and runs only when the user invokes it; no other skill, pointer or guide suggests or starts
the research entry. Installation guides strongly recommend selecting the bundle with `uv run devkit add deep-research`
as an optional addition; selection starts no research and adds no always-loaded guidance or registered research subagents. The
invoking agent coordinates optional direction-explorer, discovery-critic, discovery-planner and
research-investigator assignments in ignored transient run directories and retains each investigation as one
indexed material under `docs/materials/`, which proposals, specs, decisions and current context cite by its
`MAT-<slug>` ID. The entry never commits; its report tells the user to commit the material through the project's
Git policy. It creates no work unit, approval or envelope.

See `CAP-DLV-deep-research`.

## Idea discovery

`uv run devkit add deep-research` also deploys the explicitly invoked `/discovery <idea or request>` entry.
It recovers the desired change, audience/use scene, consequential constraints and intended session result from
context, asking only for missing owner decisions that change first proposals or avoid wasted exploration.
Once exploration is useful, it develops concrete proposals with optional local explorer, researcher and challenger
assignments. Criticism follows candidate development; inspectable facts stay with the agent and preferences stay
with the owner. No fixed team or option quota applies.

Remaining uncertainty selects a focused question, bounded research, an illustrative example or proposed experiment,
reframing/hold/rejection, or a concise brief. An experiment needs its own write/execution authority. Each further
round names what finding changes the recommendation. Results stay in conversation unless retention is requested;
clarified, validation-needed, held and rejected ideas are all valid outcomes. This entry can revisit the problem
and goal; general solution exploration starts from a supplied design problem. Selection starts no work, and
exploration starts no delivery Unit or implementation. See `CAP-DLV-idea-discovery`.

## UI/UX improvement

`uv run devkit add app-uiux-improve` selects the content-only bundle with no required spec package; its delegation
needs the `docs` bundle's `role-worker`. Explicitly invoke `/app-uiux-improve <goal>` to improve a software interface
or flow. Before restructuring views or
flows, the coordinator frames the affected objects, from the project's glossary, object register and UX documents
when they exist. It implements inline, optionally with the skill-local designer, unconventional-designer,
reference-researcher and critic roles, or, on the user's selection, briefs one separately installed Impeccable session
and accepts its changes against a recorded base. Implementation and checks follow the consumer's existing workflow;
review-only requests stay read-only. Installation, ignore entries and cleanup happen only on the user's request.
No fixed team, design score, research report or comparison experiment is required.
Selection starts no work and changes no development policy. The [usage guide](../../guides/bundles/app-uiux-improve.md)
covers setup, the per-task flow and troubleshooting. See `CAP-DLV-uiux-improvement`.

## General solution exploration

`uv run devkit add design-explore` selects the content-only bundle; dist and catalog suffice.
Explicitly invoke `/design-explore <problem>` for architecture, data models, module boundaries or workflows.
Optional solution-explorer instances use different premises; reference-researcher and design-critic serve concrete
questions. Local roles stay out of global specialist lists. Small questions can stay inline, with no required cast,
option count, score, research report or comparative-benefit experiment. The result stays in conversation unless a
destination is requested; only the coordinator writes it. Exploration grants no implementation, commit, approval
or publication authority. Selection starts no work and changes no development approach. See `CAP-DLV-design-exploration`.

## Pilot and session debrief

`uv run devkit add pilot-debrief` selects the content-only bundle; dist and catalog suffice and it works under either
development approach. Explicitly invoke `/pilot-debrief start [focus]` at session start to keep a lightweight
observation log in an ignored run directory under `.devkit/transient/pilot-debrief/` (or in conversation when that
path is not ignored), then `/pilot-debrief` to debrief; the debrief also runs without start mode. It audits the
visible session, the log, the working-tree diff and verification outcomes, groups friction by root cause and proposes
a feedback item, fix candidate or dismissal per group. It runs inline, reads no host transcript, applies no fix,
creates no lifecycle artifact and records only the dispositions the user selects: through `spec-feedback` where that
skill is projected under SDD, otherwise in the report or a destination the user names. Selection starts no work. See
`CAP-DLV-pilot-debrief`.

## Command design

`uv run devkit add command-design` selects one instruction for creating, configuring or extending justfile,
CLI and MCP interfaces. It asks for the operation and caller before adding an entry point, reuses suitable
commands and keeps detailed help conditional. It adds no runtime generator, automatic cleanup or guidance
pointer. `cli-tool` separately covers Python CLI implementation; the `maintenance` sweep's CLI surface and refactor
areas cover requested cleanup of existing interfaces. See `CAP-HARN-command-design`.

## Adding a bundle

A catalog bundle holds content only: instructions, playbooks, skills, documents,
guidance fragments, rules and declarative hooks using installed devkit handlers (its rules run where `devkit-agt` is
installed). A bundle that needs devkit code (a gate, a workflow check, a command) belongs in `devkit-agt` instead.
The tests load the bundles with the manifest reader of `devkit-dist`; rule tests use the rules engine of `devkit-agt`.

1. Create `src/devkit_catalog/<module>/__init__.py` (empty) and
   `src/devkit_catalog/<module>/bundle/bundle.toml` with the package version.
2. Register it under `[project.entry-points."devkit.bundles"]` with the bundle
   name as the entry point name.
3. Declare a `default_preset`; never declare `auto_select`.
4. Add a row to the table above and to the recommendation table in
   [Bundle Recommendations](../../guides/install/bundle-recommendations.md), with the signal that warrants it.

`tests/integration/bundles/test_bundles.py` enforces the entry point, version, opt-in and naming
rules. See `CAP-DIST-content-packages` and the
`CAP-DIST-manifest-spec`.

## Response style

`devkit add response-style` installs the `response-style` skill and an `AGENTS.md` line that every session sees: the
core rule for replies to the user (answer first, keep every number, condition or risk they need, cut the rest) and a
reminder to read and apply the skill first. Configure the default conversation language before syncing (the default `auto` follows the current request):

```toml
[bundles.response-style.variables]
language = "ko"
```

Run `devkit sync` after changing variables. Language values are natural-language names or codes understood by the
agent, not a closed locale registry. The language is rendered into the skill from `SKILL.md.jinja`; the root
reminder only references the skill. Documentation and code-comment language still follow repository requirements.

## Maintenance

`devkit add maintenance` deploys one playbook, `sweep`; the bundle has no other preset. Invoke it explicitly through
`devkit-playbook` or exact `devkit playbook get maintenance/sweep`, or confirm the one-line offer that `spec` intake
makes when a request names its operation; selection never executes it. The sweep reviews user-selected areas
(CLI surface, refactor, performance, tests, docs drift) against one checklist each, verifies and prioritizes findings,
decides them with the user in one round and routes agreed findings through the repository's development workflow
(`/spec` when the spec bundle is installed). Unattended runs apply nothing; no runtime, scheduler or history backend
is added. See `CAP-DLV-maintenance-sweep`.
