"""The kernel's current-context headings: the H2 headings every current-context record carries, in template order.

The adaptive-dev bundle's current-context template uses exactly these headings, followed by the extension headings
(``current_context.headings``) of the resolved adaptive extensions.
"""

from __future__ import annotations

DEFAULT_PATH = ".devkit/adaptive-dev.md"

KERNEL_HEADINGS: tuple[str, ...] = (
    "Goal and intended usage",
    "Retained decisions and current choices",
    "Documents",
    "Run and verify",
    "In flight",
    "Open questions and limitations",
    "Next useful action",
)
