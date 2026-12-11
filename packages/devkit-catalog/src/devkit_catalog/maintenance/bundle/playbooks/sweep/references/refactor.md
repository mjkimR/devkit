# Refactor checklist

Find maintenance cost in code and agent guidance that agree with their contract; propose consolidating or removing
before adding structure. A question becomes a finding only with a location and a named cost.

## 1. Review questions

### Code

- Duplicated behavior: do two or more places implement the same behavior, so a change to one must be repeated? Count
  behavior, not similar lines; deliberate parallel structure (test arrangements, command boilerplate) is not
  duplication.
- Repeated technical helpers: is one small operation (path handling, parsing, formatting) written in several modules?
- Unnecessary abstraction: does a helper, base class, protocol, factory or option have one caller or implementation,
  or exist "for later"?
- Speculative compatibility: does a shim, legacy reader, version branch or migration path serve no current consumer?
- Unused code: are functions, classes, parameters, imports or commented-out blocks unreached?
- Unused parameters and flags: does no caller vary a parameter, or does a boolean switch between two behaviors?
- Purposeless guards: does a catch-all handler, silent fallback or validation guard an unreachable state?

Unused code: if the repository already configures a dead-code tool (vulture, knip, `staticcheck`, `cargo udeps`), run
it first and install none. If it reports live code, check its configuration (entry points, plugins, dynamic imports)
and record a gap there as a configuration finding. Without a tool, count references of each candidate over the whole
tracked tree. Record each candidate with a confidence tier:

- 100: unreachable code after `return`, `raise` or `exit`; unused locals and imports; it becomes a finding on the
  reference count alone.
- 90: unused imports of modules with import-time side effects; unused dependencies; it becomes a finding once you
  record that no import-time side effect or indirect use (plugin, entry point, build step) depends on it.
- 60: unused functions, classes, methods, attributes, exports and parameters, or a flag set from configuration; it
  needs the reachability evidence of section 4 before it becomes a finding.

### Guidance (skills, playbooks, agent guides, instructions)

- Derivable: can the agent derive it from the repository (overviews, directory trees, standard conventions, README)?
- Duplicated: is one rule stated in several always-loaded or co-loaded files, where the copies can drift?
- Conflicting: can two directives not both hold, or is precedence between nested guides unclear?
- Obsolete: does a carve-out name removed code, a retired command or a temporary state?
- Always loaded: does content every turn loads serve only some tasks?
- Keep constraints, criteria and examples the agent cannot infer unless a ground of section 3 holds.

## 2. Consolidation

- Introduce a shared implementation only for at least two current callers with the same behavior.
- If implementations to consolidate differ in behavior, list each difference (accepted input, output, error or side
  effect) with the behavior kept; the decision round decides each one, and an approved difference is a behavior
  change.
- Place a consolidated helper at the lowest common owner every caller may depend on under the declared layering. A
  new cross-package or foundation module, or any placement without declared layering, is a decision in the round.
- Classify removing a compatibility path, or removing, renaming or consolidating a command, option or public
  interface, as a contract change, unless the declared compatibility policy states no external consumer exists. Either
  way name the inputs or callers no longer accepted; in-repository reachability never proves no external consumer.
- For a contract removal, list the decisions and contracts that state the removed behavior; the work item includes them.

## 3. Reduction grounds

Accept a reduction only on one recorded ground:

1. Derivable: the removed content is derivable from the repository.
2. Duplicated: a named canonical copy is kept.
3. Enforced: a check, rule or hook enforces it elsewhere.
4. Shown unnecessary: for code, a verification result plus reachability evidence; for guidance, a representative-task
   run with and without the text. Without that record this ground is unavailable.

Report the line or token delta, never as the justification. Propose a new rule only for an evidenced recurring failure,
as its own follow-up.

## 4. Preservation evidence

Each consolidation or removal finding names the evidence its work item must record:

- Reachability: static references and dynamic reach (entry points, plugin registries, configuration, documentation,
  string dispatch, scripts, task-runner recipes, CI workflows), each search named with its result; search a moved or
  renamed name over the whole tracked tree (`git grep`).
- Call-site options: each call site's arguments that differ from a shared helper's defaults, kept through a named
  parameter or returned to the decision round as a behavior change.
- Verification: the relevant checks passing before and after.
- Differential comparison: for a parser, scanner, matcher, file listing, serialized format or other function whose
  inputs can be enumerated, old and new code on the same inputs (the repository's corpus plus empty, malformed and
  unclosed input and symbolic link loops), with the input count and result; the old code runs from an extracted copy.
- A characterization test when a merged caller is exercised by no test.
- For guidance: a retained-constraint map listing where each constraint of the removed text remains.
- After a removal: what only the removed path reached (branches, parameters, types, errors, helpers), removed or
  recorded as kept.
