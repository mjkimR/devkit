"""``RULE-capability-rule-ids``: every rule of a capability or invariant document has a valid ID of its own (``ADR-capability-rule-ids``,
``ADR-explicit-rule-ids``).

A rule is a column-0 numbered item opening with a bold name; its ID is ``<document ID>#<slug>``, the slug
written in an explicit ``{#<id>}`` suffix right after the bold name or else computed from the name
(``devkit_docs.features.documents.models.ids.effective_rule_slug``). The rule reports, on each targeted current
capability or invariant document (the kinds whose table row has ``rules``):

- an explicit ID that is not a valid slug (the rule then has no ID);
- a rule without an explicit ID whose name yields no slug (no ASCII letter or digit survives the normalization), with
  the exact explicit ID to add;
- a slug that two or more rules of the document share, explicit or derived, at every rule sharing it (there is no
  automatic suffix).

Not fixable: the author writes or corrects an explicit ID, or renames a rule, and updates the citations of a changed
ID in the same change.
"""

from __future__ import annotations

from devkit_agt.features.rules import Phase, RuleContext, Severity, Violation
from devkit_agt.features.rules.services.builtins import BaseRule

from devkit_docs.features.documents import Document, Rule, definition
from devkit_docs.features.documents.models.ids import rule_slug
from devkit_docs.features.governance import document_index, reportable

RULE_ID = "RULE-capability-rule-ids"
# The ID grammar as an agent reads it in a remediation.
_GRAMMAR = "lower-case ASCII letters and digits joined by single '-'"


def _missing(document: Document, rule: Rule) -> tuple[str, str]:
    """The message and remediation for a rule without an explicit ID whose name yields no slug."""
    return (
        f"rule name {rule.name!r} yields no ASCII slug for a rule ID",
        f"Add an explicit ASCII ID right after the bold name: **{rule.name}** {{#<id>}}, the ID {_GRAMMAR} and unique "
        f"in the document (for example {{#damage-formula}}); then cite the rule as {document.id}#<id>",
    )


def _malformed(rule: Rule) -> tuple[str, str]:
    """The message and remediation for an explicit ID that is not a valid slug."""
    declared = rule.declared or ""
    suggestion = rule_slug(declared) or rule_slug(rule.name) or "<id>"
    return (
        f"explicit rule ID '{{#{declared}}}' is not a valid slug ([a-z0-9] words joined by '-')",
        f"Write the explicit ID in {_GRAMMAR}, for example {{#{suggestion}}}",
    )


class CapabilityRuleIdsRule(BaseRule):
    def __init__(self) -> None:
        super().__init__(
            id=RULE_ID,
            name="capability-rule-ids",
            description="Every bold-named rule of a capability or invariant document has a valid ID, explicit or derived from its name, that no "
            "other rule of its document has.",
            phase=Phase.LINTER,
            severity=Severity.ERROR,
            guide="guide.md",
            related=("docs:capability-writing",),
        )

    def check(self, ctx: RuleContext) -> list[Violation]:
        index = document_index(ctx)
        found: list[Violation] = []
        for document in index.documents:
            if not definition(document.kind).rules or not reportable(ctx, index, document):
                continue
            lines: dict[str, list[int]] = {}
            for rule in document.rules:
                if not rule.slug:
                    message, remediation = _malformed(rule) if rule.declared is not None else _missing(document, rule)
                    found.append(
                        Violation(
                            rule_id=self.id,
                            file=document.path,
                            line=rule.line,
                            message=message,
                            remediation=remediation,
                        )
                    )
                    continue
                lines.setdefault(rule.slug, []).append(rule.line)
            for slug, shared in lines.items():
                if len(shared) < 2:
                    continue
                for line in shared:
                    others = ", ".join(str(other) for other in shared if other != line)
                    found.append(
                        Violation(
                            rule_id=self.id,
                            file=document.path,
                            line=line,
                            message=f"rule ID {document.id}#{slug} is shared with the rule at line {others}",
                            remediation="Rename one of the rules, or give one an explicit ID {#<id>} right after its "
                            "bold name, so each rule ID of the document is unique; then update the citations of the "
                            "changed rule's old ID",
                        )
                    )
        return found
