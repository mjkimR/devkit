"""``RULE-capability-rule-ids``: every rule of a capability has a valid slug of its own (``ADR-capability-rule-ids``).

A capability rule is a column-0 numbered item opening with a bold name; its ID is ``<CAP ID>#<slug>``, computed from
that name (``devkit_docs.features.documents.models.ids.rule_slug``). The rule reports, on each targeted current
capability:

- a rule whose name yields no slug (no ASCII letter or digit survives the normalization);
- a slug that two or more rules of the document share, at every rule sharing it (there is no automatic suffix).

Not fixable: the author renames a rule, and updates the citations of its old ID in the same change.
"""

from __future__ import annotations

from devkit_agt.features.rules import Phase, RuleContext, Severity, Violation
from devkit_agt.features.rules.services.builtins import BaseRule

from devkit_docs.features.documents import Kind
from devkit_docs.features.governance import document_index, reportable

RULE_ID = "RULE-capability-rule-ids"


class CapabilityRuleIdsRule(BaseRule):
    def __init__(self) -> None:
        super().__init__(
            id=RULE_ID,
            name="capability-rule-ids",
            description="Every bold-named capability rule yields a non-empty slug that no other rule of its document has.",
            phase=Phase.LINTER,
            severity=Severity.ERROR,
            guide="guide.md",
            related=("docs:capability-writing",),
        )

    def check(self, ctx: RuleContext) -> list[Violation]:
        index = document_index(ctx)
        found: list[Violation] = []
        for document in index.documents:
            if document.kind is not Kind.CAPABILITY or not reportable(ctx, index, document):
                continue
            lines: dict[str, list[int]] = {}
            for rule in document.rules:
                if not rule.slug:
                    found.append(
                        Violation(
                            rule_id=self.id,
                            file=document.path,
                            line=rule.line,
                            message=f"rule name {rule.name!r} yields no slug for a rule ID",
                            remediation="Name the rule with at least one ASCII letter or digit",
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
                            remediation="Rename one of the rules so each bold rule name of the document is unique, "
                            "then update the citations of the renamed rule's old ID",
                        )
                    )
        return found
