---
id: ADR-rule-markers
title: Planned and partial markers on capability rule titles
summary: 'Capability rules mark accepted direction with [planned: <PROP or SPEC ID>] and lasting limits with [partial] right after the bold name, parsed only on rule lines, with the work ID kept as a reference and non-blocking hygiene notices for missing or ended work.'
proposal: SPEC-planned-rule-markers
status: accepted
created_at: 2026-12-03
---

# [ADR-rule-markers] Planned and partial markers on capability rule titles

Superseded in part by `ADR-paired-development-installation`: the distribution registering the planned-rule hygiene provider only.

Superseded in part by `ADR-bare-planned-markers`: clause 1, the canonical `[planned: <ID>]` form; clause 2, the work ID of a planned marker; clause 4, the planned lookalike forms; clause 6, the `work` field; clause 7, the marker reference; and clause 8, the codes `SPEC_PLANNED_WITHOUT_WORK` and `SPEC_PLANNED_WORK_ENDED`.

Superseded in part by `ADR-review-rule-status`: Decision Outcome clause 1, the two marker keywords; clause 4, the lookalike keywords, which gain `review`; clause 6, the rule record's marker values; and clause 8, the hygiene notice list, which gains `SPEC_REVIEW_MALFORMED`. Its planned, partial, slug and reference clauses remain in force.

## 1. Context & Problem Statement

The user decided that accepted direction is written in capability bodies with a visible marker on the rule title,
for example `[planned: PROP-…|SPEC-…]`, that a planned rule with no work reference or a terminal one yields a
non-blocking hygiene notice, and that `partial` gets a short explicit marker (`SPEC-planned-rule-markers` directions 5
and 6; `SPEC-reconcile-rule-evidence` direction 3 names a platform-limited rule as the `partial` case).
`ADR-capability-rule-ids` (accepted with `SPEC-capability-rule-ids`) defines a rule as a column-0 numbered item that starts with
a bold span, derives its slug from the bold span only, and never yields rules from fenced or indented code or HTML
comments. This decision fixes the marker grammar, what a marker may name, how the work reference is stored, which
states raise a notice, under which codes and on which surface.

At the Planning head no capability document holds `[planned` or `[partial` text, so no existing text is
reinterpreted.

## 2. Decision Drivers

- A raw read of the file must show that the rule is not current behavior (direction 5).
- Examples, fences, prose and other documents must never parse as markers.
- When a proposal is handed off, its markers must follow the proposal ID to the spec ID without manual edits, and
  `devkit docs refs <work ID>` must find the rules a work item plans.
- Nothing about markers may block a commit, CI or integration; problems surface only (user: light, trust-based
  checks; terminal references included).
- Every condition an agent acts on has a stable `UPPER_SNAKE` code (`ARCH-08-1-agent-output`).
- `SPEC-rule-status-lookup` computes `planned` and `partial` status from the marker, so the parsed marker must be
  available on the rule record.

## 3. Considered Options

Marker position and form:

| Option | Raw readability | Parsing risk | Cost |
| --- | --- | --- | --- |
| A. Bracket right after the bold name and its colon: `N. **Name**: [planned: <ID>] …` | Visible on the title | Only rule lines are scanned, at one position | Parser change in the document model |
| B. Trailing tag at the end of the rule text | Visible only at the end of a long rule | Rule extent must be computed first; lookalikes in rule prose | Same |
| C. HTML comment `<!-- planned: <ID> -->` | Invisible in rendered views | Comments are masked today | Contradicts direction 5 |

Work reference storage:

| Option | Handoff | Lookup | Effect on `RULE-document-reference` |
| --- | --- | --- | --- |
| A. The marker's ID is a parsed reference flagged as a marker | Rewritten `PROP-` to `SPEC-` by the existing handoff ID rewrite | `devkit docs refs <ID> --direction in` lists the rules | Must skip marker references to stay non-blocking |
| B. Plain text, resolved only by the hygiene check | Stays `PROP-<slug>` after handoff; the check maps it to `SPEC-<slug>` | Text search only | None |

`partial`: (a) a bare `[partial]` for a lasting limitation stated in the rule; (b) `[partial: <ID>]` with the rest
as pending work. A pending remainder is already expressible as a separate planned rule, so (b) would add a second
way to say the same thing.

Surface: (a) a `RULE-*` rule in the `hygiene` phase at `notice` severity, whose violations carry only the rule ID and
a message; (b) a `devkit.hygiene` extension of devkit-spec returning advisories with their own codes, the mechanism
`SPEC_PROPOSAL_REJECTED_PENDING` already uses.

## 4. Decision Outcome

Chosen: position A, storage A, `partial` (a), surface (b).

1. **Grammar**: a marker is a square-bracket span on a rule's item line (the rule population of
   `ADR-capability-rule-ids`), after the closing `**` of the leading bold span, separated from it by whitespace or
   by one `:` and whitespace, with nothing else between, and not followed by `:`. The canonical written form is
   `N. **Name**: [planned: <ID>] <rule text>`; `N. **Name.** [planned: <ID>] <rule text>` and
   `N. **Name** [planned: <ID>] <rule text>` are also read. A bracket followed by `:` (`**Name** [planned: <ID>]:`)
   is a link label that `CAP-DOCS-document-model#prose-exclusions` masks, so it is never a marker and
   `CAP-DOCS-document-model#prose-exclusions` stays as written; `capability-writing` shows only the canonical form. Two
   keywords exist, lower case: `planned` and `partial`, each followed by `]`, `:` or whitespace, so a word such as
   `[partially` is not a keyword. At most one marker per rule; a second bracket after it is rule text. Markers are read
   from the masked lines, like other body references.
2. **`planned`**: `[planned: <ID>]` with exactly one document ID. The rule states behavior that is not current; the ID
   names the work that will deliver it. The base branch carries only rules whose ID names an accepted proposal or a
   spec that is not completed; a proposal under review writes them on its own Planning branch
   (`ADR-planned-direction-placement`).
3. **`partial`**: `[partial]` with no argument. The rule holds only in part as a lasting state (for example on some
   platforms); the rule text states the limitation in one sentence. Remaining work is a separate planned rule, never
   a `partial` argument.
4. **Lookalikes**: a bracket that starts with `[planned` or `[partial` at the marker position but does not match rule
   1-3 (no ID, several IDs, a wrong separator, an argument on `partial`) is still a marker of that keyword with no
   valid work, so it surfaces (rule 8) instead of silently reading as current behavior. Text anywhere else, in other
   document kinds, in fenced or indented code, in HTML comments, or in nested and unnamed items is never a marker.
5. **Slug**: the marker is outside the bold span and never changes the rule ID (slug from the bold span only, `ADR-capability-rule-ids`).
6. **Rule record**: the index's rule record (`ADR-rule-references`) gains `marker`: `planned`, `partial` or
   null, and `work`: the marker's ID as written or null. The parse memo stores both.
7. **Reference**: a valid document ID in a `planned` marker, of any prefix, is a body reference of the capability,
   with offsets covering the ID only and a new reference field `marker` set to `planned` (null on every other
   reference; an additive JSON key of `devkit docs refs` and of the document model's reference record). Handoff's
   ID rewrite and `devkit docs refs` treat it like any other reference. `RULE-document-reference` never reports a
   marker reference, so a missing work item never blocks; its fix still rewrites a marker reference written with an
   alias or naming a handed-off `PROP-<slug>`, as for any reference.
8. **Hygiene notices**: devkit-spec registers the `devkit.hygiene` extension `spec-planned-rules`, run by a
   whole-workspace `devkit rules check -p hygiene`. It loads the document index once and returns one `NOTICE`
   advisory per affected rule, naming `<CAP ID>#<slug>`, the path and line in `[TARGET]`:
   - `SPEC_PLANNED_WITHOUT_WORK`: a `planned` marker with no valid ID (rule 4), or with an ID that is neither a
     `PROP-` nor a `SPEC-` document ID.
   - `SPEC_PLANNED_WORK_ENDED`: a `planned` marker whose ID resolves (through aliases, `DocumentIndex.canonical`) to a
     proposal with `status: rejected` or a spec with `status: completed`, or resolves to nothing. A missing
     `PROP-<slug>` whose `SPEC-<slug>` exists counts as that spec, as `RULE-document-reference`'s fixer resolves it.
   - `SPEC_PARTIAL_MALFORMED`: a `partial` marker with an argument.
   Draft, reviewing and accepted proposals and draft, planned and in-progress specs raise nothing. The extension
   never changes files and never fails the run; the commit gate, CI and the `linter` phase never call it.

## 5. Consequences

- Good: a planned rule is visible on its title in any viewer, and `devkit docs refs PROP-<slug> --direction in`
  lists the rules a proposal plans, before and after handoff.
- Good: no new rule ID, no new feature edge (`devkit_spec.features.governance` already depends on
  `devkit_docs.features.documents`) and no blocking path.
- Bad: the reference record and its JSON gain a `marker` key, and the document model's prose-reference rule gains an
  exception that `RULE-document-reference` must honor.
- Bad: notices appear only in a whole-workspace hygiene run; a targeted `rules check` of one capability is silent.
- Neutral: a planned rule whose proposal is still `draft` or `reviewing` on the base (outside convention) raises no
  notice; review catches it.

## 6. Confirmation

Unit tests of the marker parser (each accepted position, both keywords, lookalikes, fences, indented code, comments,
nested and unnamed items, a second bracket, slug unchanged); a memo round trip with markers; a handoff integration
test showing a marker's `PROP-<slug>` rewritten to `SPEC-<slug>`; `RULE-document-reference` tests showing a missing
marker work item unreported; extension tests for the three codes and for each non-terminal status raising nothing;
`devkit rules check -p hygiene` on a fixture workspace printing the notices with exit `0`.
