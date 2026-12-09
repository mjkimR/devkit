"""Codes of volatile remarks: ``AdvisoryError`` subclasses of ``DocsError`` (``CAP-DOCS-volatile-remarks``).

``REMARK_INPUT_INVALID`` refuses an ``add`` or ``renew`` whose input fails, naming every failing input;
``REMARK_INVALID`` reports a remark file every reader skips; ``REMARK_SIGNAL`` carries one signal of one remark and
never changes an exit code. ``add`` with an area no indexed document carries reuses ``DOCS_AREA_UNKNOWN``.
"""

from __future__ import annotations

from devkit.advisory import Level
from devkit_dist.base.invocation import AGENT_INVOCATION as DEVKIT

from devkit_docs.base.errors import DocsError


class RemarkInputInvalidError(DocsError):
    """An ``add`` or ``renew`` input fails (``INPUT_ERROR``): the message names every failing input, ``target_files``
    lists them, and nothing is written."""

    code = "REMARK_INPUT_INVALID"
    input_error = True
    fix = f"Correct each input the message names, then rerun ({DEVKIT} docs remarks list shows the remarks)"


class RemarkInvalidWarning(DocsError):
    """A Markdown file under a docs root's ``remarks/`` is no valid remark and was skipped (``WARNING``); the message
    names the file and the reason."""

    code = "REMARK_INVALID"
    level = Level.WARNING
    fix = (
        "Edit the named file into a valid remark (the reason names what fails; CAP-DOCS-volatile-remarks lists the "
        "location, stem and fields), or delete it"
    )


class RemarkSignalNotice(DocsError):
    """One signal of one remark (``NOTICE``): the message names the remark, the signal and its detail, the ``fix`` the
    authored change that settles it. It never changes the exit code, also under ``--strict``."""

    code = "REMARK_SIGNAL"
    level = Level.NOTICE
    brief = True  # each notice carries its signal's own fix
