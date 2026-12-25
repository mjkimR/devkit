# Cleanup checklist

Find maintenance cost in code and agent guidance that agree with their contract: dead code, real duplication,
unneeded structure and AI slop. Propose consolidating or removing before adding structure. A question becomes a
finding only with a location and a named cost.

## 1. Review questions

### Where to look first

- Rank files by churn: `git log --since=6.months --name-only --format= | sort | uniq -c | sort -rn`; cross it with
  file length and read long, high-churn files first.
- Files that keep changing in the same commits point to shotgun surgery (one concept edited in many places, an
  extraction candidate) or divergent change (one module edited for unrelated reasons, a split candidate).

### Code

- Duplicated behavior: do two or more places implement the same behavior, so a change to one must be repeated? Count
  behavior, not similar lines; deliberate parallel structure (test arrangements, command boilerplate) is not
  duplication. Look for similar names (`rg -n 'def (get|load|parse)_'`), two clients for one API, two config loaders.
- Competing decisions: can different inputs, settings or policies independently determine the same outcome?
  Trace the same operation through each reachable path, even when names and implementations differ.
  Cite both decision points and show which value wins on a conflict, missing input or unmatched rule.
  For example, check whether a client default selects a reviewer when the server policy has no match.
  Distinguish a second decision from a client relaying or displaying the server's result.
  Report only a demonstrated cost or failure, such as two required policy edits or a caller gaining authority.
  If consolidation requires choosing who decides, surface that choice in the decision round.
- Repeated technical helpers: is one small operation (path handling, env parsing, formatting, retries) written in
  several modules, or does hand-rolled code duplicate an existing helper or the standard library?
- Unnecessary abstraction: does a helper, base class, protocol, factory, wrapper or option have one caller or
  implementation, only forward calls, or exist "for later"?
- Speculative compatibility: does a shim, legacy reader, version branch, `_old`/`legacy`/`v1` name or re-export kept
  "for compatibility" serve no current consumer?
- Unused code: are functions, classes, parameters, imports, dependencies or commented-out blocks unreached? A
  signature fixed by a callback, override or interface keeps its parameters.
- Unused parameters and flags: does no caller vary a parameter, does a boolean switch between two behaviors, or is a
  feature flag set to one value in every environment?
- Purposeless guards: does a catch-all handler, silent fallback or validation guard an unreachable state?
- Leftover files: `git ls-files | rg -i '(_v2|_new|_old|_copy|_backup)(\.[^/]*)?$|\.bak$|(^|/)(scratch|debug_|tmp_|fix_)[^/]*$'`,
  ad-hoc root scripts and committed generated output; count references by basename (`rg -n -F '<basename>'`).
- Configuration keys out of sync: compare the keys code reads (`os.environ`, `getenv`, `process.env.X`) with
  `.env.example`, compose files, CI configuration and docs, in both directions.
- Structure: import cycles and layering violations between top-level packages; use a tool only if the repository
  already configures one (import-linter, `madge --circular`, dependency-cruiser).

Unused code: if the repository already configures a dead-code tool (vulture, knip, `staticcheck`, `deadcode`,
`cargo udeps`), run it first and install none; work knip's order (unused files, unresolved imports, unused exports,
unused dependencies). If it reports live code, check its configuration (entry points, plugins, generated files,
dynamic imports) and record a gap there as a configuration finding. Without a tool, count references of each
candidate over the whole tracked tree, tests, scripts, configuration and docs included. Record each candidate with a
confidence tier:

- 100: unreachable code after `return`, `raise`, `throw` or `exit`; unused locals and imports; it becomes a finding
  on the reference count alone.
- 90: unused imports of modules with import-time side effects; unused dependencies; it becomes a finding once you
  record that no import-time side effect or indirect use (plugin, entry point, build step) depends on it.
- 60: unused functions, classes, methods, attributes, exports and parameters, or a flag set from configuration; it
  needs the reachability evidence of section 5 before it becomes a finding.

### AI slop

Patterns AI-assisted edits leave behind; each needs the same location and named cost as any finding:

- Comments that restate the code, narrate a change ("now uses X", "updated to") or clash with the file's style.
- Commented-out code: `rg -n '^\s*(#|//)\s*(def |class |return |import |if .*:|for .* in |const |let |function )'`.
- Placeholders and stubs: `rg -n -i -g '!*.md' 'in a real (implementation|app)|for now|simplified|placeholder (implementation|logic|value|data)|mock (data|impl)|NotImplementedError'`;
  inventory `TODO|FIXME|HACK|XXX` with their age from `git blame`.
- Debug leftovers no lint rule covers: `breakpoint()`, `pdb`, `debugger`, `dbg!`, `console.log`, and `print(` outside
  output paths.
- Docstrings or annotations on untouched code in a style the file does not use.
- Error handling on trusted internal paths, for cases that cannot happen, or errors swallowed or logged and ignored
  (`rg -U -n 'except[^:\n]*:\s*\n\s*pass|catch\s*(\([^)]*\))?\s*\{\s*\}'`).
- Casts or ignores added only to silence a checker: `as any`, `# type: ignore`, `@ts-ignore`, `noqa`, `eslint-disable`.
- Deep nesting early returns would flatten; nested ternaries; check-then-act where handling the error would do.
- Features, flags or options nobody asked for; raw values where a constant or enum exists; redundant or derived
  state; code that ignores the file's conventions (naming, error handling, logging, imports).

### Guidance (skills, playbooks, agent guides, instructions)

- Derivable: can the agent derive it from the repository (overviews, directory trees, standard conventions, README)?
- Duplicated: is one rule stated in several always-loaded or co-loaded files, where the copies can drift?
- Conflicting: can two directives not both hold, or is precedence between nested guides unclear?
- Obsolete: does a carve-out name removed code, a retired command or a temporary state?
- Always loaded: does content every turn loads serve only some tasks?
- Keep constraints, criteria and examples the agent cannot infer unless a ground of section 4 holds.

## 2. Guards

- For unused code, drop a candidate reached dynamically through reflection, `getattr`, string dispatch, plugin
  registries, framework hooks, templates or entry points.
  If reachability remains uncertain, propose removal as a contract change.
- Before proposing a deletion, search the name as a string (`rg -n "'<name>'|\"<name>\""`) and in tests, scripts,
  docs and CI configuration.
- Keep dependencies used without an import: runner and linter plugins, type stubs, peer dependencies, tools invoked
  from scripts or CI.
- `|| true` under `set -e` and a top-level `except Exception` in a CLI entry point are deliberate.
- Keep an abstraction that organizes code, however thin. Explicit beats compact: fewer lines, dense one-liners and
  nested ternaries are no simplification.
- Propose removal and consolidation only; add no docstrings, types or comments.
- Removing a cast or suppression counts only if lint and type checks pass afterwards.

## 3. Consolidation

- Introduce a shared implementation only for at least two current callers with the same behavior that change
  together; three similar lines beat a premature abstraction.
- Before proposing a consolidation, search the whole tracked tree, also outside the selected roots, for an existing owner
  of the behavior. Name it in the finding or state that none was found.
- List every caller of the behavior to consolidate, with a reason for each that stays on its own version.
- Say from Git history whether each duplicate was written after its owner
  (`git log -S '<name>' --reverse --format='%h %ad %s'`; a move shows a later date than the first version).
- If implementations to consolidate differ in behavior, list each difference (accepted input, output, error or side
  effect) with the behavior kept; the decision round decides each one, and an approved difference is a behavior
  change.
- Place a consolidated helper at the lowest common owner every caller may depend on under the declared layering. A
  new cross-package or foundation module, or any placement without declared layering, is a decision in the round.
- Classify removing a compatibility path, or removing, renaming or consolidating a command, option or public
  interface, as a contract change, unless the declared compatibility policy states no external consumer exists. Either
  way name the inputs or callers no longer accepted; in-repository reachability never proves no external consumer.
- For a contract removal, list the decisions and contracts that state the removed behavior.

## 4. Reduction grounds

Accept a reduction only on one recorded ground:

1. Derivable: the removed content is derivable from the repository.
2. Duplicated: a named canonical copy is kept.
3. Enforced: a check, rule or hook enforces it elsewhere.
4. Shown unnecessary: for code, a verification result plus reachability evidence; for guidance, a representative-task
   run with and without the text. Without that record this ground is unavailable.

Report the line or token delta, never as the justification. Propose a new rule only for an evidenced recurring failure,
as its own follow-up.

## 5. Preservation evidence

Each consolidation or removal finding names the evidence its change must record:

- Reachability: static references and dynamic reach (entry points, plugin registries, configuration, documentation,
  string dispatch, scripts, task-runner recipes, CI workflows), each search named with its result; search a moved or
  renamed name over the whole tracked tree (`git grep`).
- Call-site options: each call site's arguments that differ from a shared helper's defaults, kept through a named
  parameter or returned to the decision round as a behavior change.
- Verification: the relevant checks passing before and after, and the dead-code tool's count dropping with no new
  unresolved import.
- Differential comparison: for a parser, scanner, matcher, file listing, serialized format or other function whose
  inputs can be enumerated, old and new code on the same inputs (the repository's corpus plus empty, malformed and
  unclosed input and symbolic link loops), with the input count and result; the old code runs from an extracted copy.
- A characterization test when a merged caller is exercised by no test.
- For guidance: a retained-constraint map listing where each constraint of the removed text remains.
- After a removal: what only the removed path reached (branches, parameters, types, errors, helpers), removed or
  recorded as kept.
