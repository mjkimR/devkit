# Docs drift checklist

Find where documentation or agent guidance disagrees with code, tests or another current document. The user, not code
or documentation, decides which side is intended. Changed paths, age, entrypoints and passing checks locate evidence
but prove neither drift nor consistency; a failing check proves only its own condition.

## 1. Scope

- Record the selected documents, contract IDs or area and the permitted code and guidance roots; split a large area
  into batches.
- Skip point-in-time records (changelogs, archives, completed specs, superseded decisions) and abstraction
  differences (a README summary against a detailed guide); report only claims that cannot both hold.

## 2. Checks in every repository

- Relative links and anchors resolve.
- Every documented command, option, path, environment variable and configuration key exists (search the literal;
  read `--help` or the argument parser).
- Versions, defaults and port numbers agree across documents, manifests and code.
- Documented interfaces, terminology and behavior match the implementation, tests and guidance; cite `file:line` on
  both sides. Without evidence on the code side it is no finding; record a suspicion as an investigation gap.
- Two current documents making incompatible claims about one rule: cite both, plus any code, test, decision or commit
  that settles which side is current.

## 3. Checks where the docs or spec bundles are installed

- Resolve each selected document and its outgoing references: `devkit docs resolve <ID>`, `devkit docs refs <ID>
  --direction out`; run `devkit rules check <path>`.
- Review each selected capability rule by rule and cite a mismatch by its rule ID. `devkit docs evidence <CAP ID>`
  lists each rule's collected `contract` tests; use them as supporting evidence for a rule, never as a requirement.
  Record a rule without a collected test as neither a mismatch nor a coverage gap.
- Read a rule marked `[planned]` or a document with `status: planned` as direction, not drift; report as a finding one
  whose behavior the implementation already shows (a stale marker). Entrypoints and Git age only select candidates
  for that check, never prove it.

## 4. Which side changes

Propose a side by the first rule that matches; the decision round decides:

1. The document states an invariant, contract or security property, and the code violates it: fix the code (with
   regression evidence), or report a bug when the fix is not local.
2. User-facing reference (README, help, changelog) where the code behavior is tested or changed on purpose (commit,
   decision): fix the document.
3. Missing documentation for public behavior: add it next to related content; add nothing for internal behavior.
4. A conflict between two current documents settled by code or tests: fix the other document; record a changed
   decision as a new decision record, never by editing an accepted one.
5. Otherwise, or when no test, commit or decision shows intent, the code looks accidental or either change breaks
   callers: present both sides without a recommendation.

Keep each correction to the drifted lines, and never delete a decision record or specification to resolve drift.

Record per finding expected and observed behavior and `deterministic` or `semantic-assessment` with its uncertainty;
record a missing tool, document or evidence as a coverage gap.
