"""Project-owned documentation starter origins, shared by sync and explicit repair."""

from __future__ import annotations

import json
import re

from devkit_core.core.paths import is_safe_relpath

from devkit_dist.features.project.models.strict_json import strict_json_loads

LEDGER = ".devkit/docs-skeleton.json"


def parse_origins(raw: bytes) -> dict[str, str]:
    """Reject malformed ledger entries before either writer merges new hashes."""
    try:
        data = strict_json_loads(raw.decode("utf-8"), reject_constants=True)
        if isinstance(data, dict) and all(
            key.startswith("docs/")
            and "\\" not in key
            and is_safe_relpath(key, canonical=True)
            and isinstance(value, str)
            and re.fullmatch("[0-9a-f]{64}", value)
            for key, value in data.items()
        ):
            return data
    except (ValueError, RecursionError):
        pass
    raise ValueError(f"{LEDGER} must map project-relative docs paths to SHA-256 digests")


def encode_origins(data: dict[str, str]) -> bytes:
    return (json.dumps(data, sort_keys=True, indent=2) + "\n").encode()
