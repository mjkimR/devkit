"""Notices for the configuration tables of removed features (``DEPRECATED_TABLES``)."""

from __future__ import annotations

from pathlib import Path

from devkit.advisory import AdvisoryError

from devkit_dist.features.project.models.deprecation import DEPRECATED_TABLES, ConfigTableDeprecatedNotice
from devkit_dist.features.project.repositories.local_config import (
    LOCAL_CONFIG_PATH,
    read_local_config,
    read_shared_config,
)
from devkit_dist.features.project.repositories.receipt import CONFIG_PATH


def deprecated_table_notices(root: Path) -> list[AdvisoryError]:
    """``CONFIG_TABLE_DEPRECATED`` for each deprecated table present: ``.devkit/config.toml`` first, then
    ``.devkit/config.local.toml``, each table in ``DEPRECATED_TABLES`` order.

    Both files are read and validated as the effective configuration reads them; a caller has read them already.
    """
    files = ((CONFIG_PATH, read_shared_config(root) or {}), (LOCAL_CONFIG_PATH, read_local_config(root)))
    return [
        ConfigTableDeprecatedNotice.of(table, path)
        for path, data in files
        for table in DEPRECATED_TABLES
        if table in data
    ]
