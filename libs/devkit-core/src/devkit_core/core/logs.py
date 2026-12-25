"""The ``devkit`` logger hierarchy.

Application namespaces share this logging hierarchy independently of their Python
package names. Every devkit module takes its logger from ``get_logger``; importing
this module adds a ``NullHandler`` to the ``devkit`` logger once, so records never reach Python's
last-resort handler on stderr. ``devkit_dist.adapters.cli`` attaches the stderr handler
that prints them as ``[INFO]`` lines under ``--verbose``.
"""

from __future__ import annotations

import logging

ROOT = "devkit"

logging.getLogger(ROOT).addHandler(logging.NullHandler())


# [SHARED: get_logger topic=diagnostics summary="Return the logger of a devkit module, shown with -v"]
# [USE_WHEN: "adding diagnostic logging to a module"]
# [NOT_WHEN: "printing a result, or a warning that the user or agent must see"]
def get_logger(name: str) -> logging.Logger:
    """The logger of the devkit module ``name`` (its ``__name__``)."""
    if name.split(".", 1)[0].startswith("devkit_"):
        name = f"{ROOT}.{name}"
    return logging.getLogger(name)
