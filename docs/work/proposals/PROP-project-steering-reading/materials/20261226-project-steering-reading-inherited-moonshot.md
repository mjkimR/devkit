# Brief-only design comparison

isolation: brief only

The alternative designer used only the brief, with no tools, repository access or edits.
The host does not enforce that boundary. The following is the designer's return.

> **Recommended design — compile a decision index from the Markdown.** Direction setters read the full flat collection before defining options. Each choice has a stable ID, source passage, applicability statement, and zero or more links to broader purposes. The designer describes the intended behavior and affected capabilities in ordinary work terms. A lightweight reader matches those facts against applicability statements, records why each choice applies or is excluded, and follows purpose links separately. A visited set handles shared ancestors. A cycle produces a diagnostic pointing to the offending passages. An optional graph engine can accelerate the same operations.
>
> Keep the full reading and index in context until the collection changes or context is lost. Reuse existing scope evaluation for literal file requests, scope modes, and package limits. Leave legacy records intact and allow the Markdown to reference their original passages. Report conflicts with explicit human commitments first, regardless of specificity.
>
> **Assumptions.** Work descriptions can distinguish relevant capabilities before file selection. Existing scope rules and legacy passages are accessible through a reader. The collection is small enough to read fully and detect changes cheaply. If applicability depends on an unknown fact, identify that fact and keep the choice unresolved, outside the confirmed set. Exact selection is impossible from indistinguishable inputs. The unresolved list creates no gate.
>
> **Alternative — publish worked examples alongside each choice.** Direction setters write paired examples of work that falls inside and outside each choice. Designers use those examples to classify their own work and cite the decisive passage. Keep the same purpose traversal, reading reuse, compatibility handling, and human precedence. This replaces formal matching with explicit human or agent judgment. It assumes examples distinguish boundary cases and reviewers can reproduce the judgment. It costs less to implement but makes exact coverage harder to verify.
>
> **Constraint check.** Both designs keep one flat Markdown collection, separate applicability from acyclic multi-parent purpose links, and require full reading only by direction setters. Neither introduces caps, phases, gates, mandatory graph infrastructure, interface changes, destructive migration, secret handling, or live trials. The recommended design stays medium in scope if it reuses existing scope evaluation and avoids a new expression language.

## Planning disposition

- Adopt the separation of pending facts from confirmed scope. The no-file case in the request requires this.
  Reuse the Markdown snapshot, qualified keys and source extents in `DESIGN-choice-identity`.
  Full reading, reuse, precedence, shared ancestors and cycle evidence agree with the design.
- Lacked context. The existing reader already computes an index per call. Stable record keys exist.
  Physical coordinates are intentionally snapshot-local. A separate durable ID or cache would duplicate ownership.
  The current engine's three-hop budget in `CAP-DOCS-document-lookup#cypher-depth` makes acceleration unnecessary
  for a complete walk. A projection for short audits remains an alternative in the spike.
- No better. A prose classifier or examples alone cannot reproduce overlapping path reasons.
  `ADR-intent-records` already calls for examples. Keep those for checking Situation against the actual effect.
  The brief's ordinary descriptions can guide that review, without an inferred match becoming a declared link.
  No proposed improvement requires an exception to adopt.
