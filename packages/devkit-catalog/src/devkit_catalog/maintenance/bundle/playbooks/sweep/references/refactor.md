# Refactor checklist

Find maintenance cost in code, agent guidance and CLI commands that agree with their contract; consolidation and
reduction come first. A question becomes a finding only with a location and a named cost.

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
- Purposeless boilerplate: does a catch-all handler, silent fallback or validation guard a state internal code cannot
  reach?

### Guidance (skills, playbooks, agent guides, instructions)

- Derivable: can the agent derive it from the repository (overviews, directory trees, standard conventions, README)?
- Duplicated: is one rule stated in several always-loaded or co-loaded files, where the copies can drift?
- Conflicting: can two directives not both hold, or is precedence between nested guides unclear?
- Obsolete: does a carve-out name removed code, a retired command or a temporary state?
- Always loaded: does content load on every turn that only some tasks need, or bury critical directives?
- Keep constraints, criteria and examples the agent cannot infer unless a ground of section 3 holds.

### CLI

- Overlap: do two commands or options serve one purpose, or does a catch-all default hide one?
- Unneeded: is a command or option unused by documented workflows and callers?
- Fragmented: does one user goal need several commands in a fixed sequence?
- Naming: do the same concepts use different flag names or ordering across commands?
- Output volume: does a frequent command's default output echo its inputs, repeat text or print what its files
  already hold? Name the bytes each run adds to the agent's input.
- Help: does help text describe actual behavior and lead with the common usage?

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
- A characterization test only when a merged caller is exercised by no test.
- For guidance: a retained-constraint map listing where each constraint of the removed text remains.
- After a removal: what only the removed path reached (branches, parameters, types, errors, helpers), removed or
  recorded as kept.
