# Docs drift checklist

Find where documentation or agent guidance disagrees with code, tests or another current document.
Use changed paths, age, entrypoints and passing checks to locate evidence. A failing check proves only its own condition.

## 1. Scope

- Record the selected documents, contract IDs or area and the permitted code and guidance roots; split a large area
  into batches.
- Skip point-in-time records (changelogs, retrospectives, archives, completed specs, superseded decisions) and
  abstraction differences (a README summary against a detailed guide); report only claims that cannot both hold.

## 2. Checks in every repository

- Where `devkit rules check` runs the built-in link and CLI rules, run `devkit rules check <path>` on the selected
  documents; its findings cover broken relative links and invalid `devkit` command citations, so do not recheck those
  by hand. Otherwise check relative links and `devkit` citations by hand.
- Every documented anchor, path, project command and option, environment variable and configuration key the rules do
  not check exists (search the literal; read `--help` or the argument parser).
- Compare help, public docstrings and recovery hints with the parser and actual behavior. A valid command name
  can hide a missing required argument.
- Even when a link resolves, check that its visible label describes the destination.
- Trace a documented status from producer through consumer filtering and display. Show the omitted or mislabeled
  case against the current promise. Exclude intentional aliases that honor it.
- Require a conflicting current claim and code evidence for these findings. Leave code-only mismatches out of drift.
- Every public subcommand, flag and configuration key in the code is documented where a user would look.
- Versions, defaults and ports agree across documents, manifests and code.
- Code fences are balanced and labeled.
- Documented interfaces, terminology and behavior match the implementation, tests and guidance; cite `file:line` on
  both sides. Without evidence on the code side it is no finding; record a suspicion as an investigation gap.
- For incompatible claims in two current documents, cite both and check the decision behind each claim.
- Volatile detail: a file list, directory tree, count or option enumeration that the code already defines drifts with
  every change; report one that already disagrees, and propose a pointer to the source or the stable rule behind it.

## 3. Checks where the docs or development bundles are installed

- Resolve each selected document and its outgoing references: `devkit docs resolve <ID>`, `devkit docs refs <ID>
  --direction out`.
- Review each selected capability or invariant document rule by rule and cite a mismatch by its rule ID.
  `devkit docs evidence <ID>` lists each rule's collected `contract` tests; use them as supporting evidence for a
  rule, never as a requirement. Record a rule without a collected test as neither a mismatch nor a coverage gap.
- Read a rule marked `[planned]` or a document with `status: planned` as direction, not drift; report as a finding one
  whose behavior the implementation already shows (a stale marker). Entrypoints and Git age only select candidates
  for that check, never prove it.

## 4. Which side changes

1. Check the decision in force, including explicit user instructions, scope, exceptions and later replacements.
   Code and tests alone show behavior, and a disputed statement alone cannot settle intent.
2. If the decision settles the mismatch, cite it and recommend the correction without asking again.
   - If the code violates the decision, recommend a code fix even when tests expect the defect.
   - For a stale document, recommend that the author correct the document, including a conflict between two documents.
   - For unbuilt design, preserve the intent and propose marking the design as unimplemented.
   - For missing public documentation, propose adding it beside related content. Add nothing for internal behavior.
3. Ask about intent only if it remains unclear which side is wrong or intent would have to change.
   Show both sides and leave the disputed choice open. For a changed decision, propose a new record and keep the accepted one.
4. Flag any risk to callers, security, permissions or data. Preserve independent approvals.
   If the decision settles the outcome but leaves a risk unresolved, withhold the risky remedy and state the limit.
   Propose defer for a redesign or a fix in another repository.
5. Use the one decision round for the user's disposition and any open intent question on presented findings.
   Leave unanswered findings pending. Apply nothing.

Limit proposed edits to the drifted lines. Never propose deleting a decision record or specification to resolve drift. Leave surrounding prose
to docs compress.

Record per finding one label, expected and observed behavior and `deterministic` or `semantic-assessment` with its
uncertainty; record a missing tool, document or evidence as a coverage gap. Labels:

- `WRONG`: the document states behavior the code does not have.
- `STALE`: it held at an earlier revision and the code changed later (`git log -S` on the symbol shows when).
- `MISSING`: public behavior without documentation, or a documented feature missing a required detail.
- `CONFLICT`: two current documents make incompatible claims about one rule.

Evidence an agreed correction records: the section 2 checks rerun on every touched document, the relevant tests
passing for a code fix, and each changed line reread against its cited counterpart.
