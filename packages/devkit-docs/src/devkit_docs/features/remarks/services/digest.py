"""Anchor digests (``CAP-DOCS-volatile-remarks#anchor-digests``): ``sha256:<hex>`` of a file's content.

Content that decodes as UTF-8 is hashed with every CRLF replaced by LF, so a line-ending conversion is no drift;
any other content is hashed as its raw bytes. No Git and no time budget are involved.
"""

from __future__ import annotations

import hashlib

from devkit_docs.features.remarks.models.remark import DIGEST_PREFIX


def content_digest(data: bytes) -> str:
    """The anchor digest of the file content ``data``."""
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        hashed = data
    else:
        hashed = text.replace("\r\n", "\n").encode("utf-8")
    return f"{DIGEST_PREFIX}{hashlib.sha256(hashed).hexdigest()}"
