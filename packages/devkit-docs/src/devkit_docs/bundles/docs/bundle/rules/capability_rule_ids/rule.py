"""``RULE-capability-rule-ids``, loaded by ``devkit rules`` from this synchronized copy.

The implementation is ``devkit_docs.features.governance.usecases.capability_rule_ids`` in the installed devkit-docs
package; the class defined here is what ``devkit rules`` instantiates, and the guide beside this file is what
``devkit rules explain`` prints.
"""

from devkit_docs.features.governance.usecases.capability_rule_ids import CapabilityRuleIdsRule as _Implementation


class CapabilityRuleIdsRule(_Implementation):
    """Every bold-named rule of a capability or invariant document has a valid slug of its own."""
