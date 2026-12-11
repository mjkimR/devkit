"""Reading the Codex models cache.

The cache is Codex's own ``~/.codex/models_cache.json`` (``DEVKIT_CODEX_MODELS_CACHE`` overrides the path): a JSON
object whose ``models`` list holds entries with a ``slug``, an optional ``visibility``, ``priority`` and
``supported_reasoning_levels``.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from devkit_dispatch.features.codex.models.errors import CodexModelInvalidError

CACHE_ENV = "DEVKIT_CODEX_MODELS_CACHE"
_REFRESH = "Run the Codex CLI once to refresh its models cache, or pass a concrete model slug with --model"


def models_cache_path() -> Path:
    """``DEVKIT_CODEX_MODELS_CACHE``, else Codex's own ``~/.codex/models_cache.json``."""
    raw = os.environ.get(CACHE_ENV, "").strip()
    return Path(raw).expanduser() if raw else Path.home() / ".codex" / "models_cache.json"


def read_models(cache_path: Path) -> list[dict[str, Any]] | None:
    """The cache's model entries that carry a ``slug``, or ``None`` when ``cache_path`` is not a file.

    A file that cannot be read or parsed, or that holds no ``models`` list, is ``CODEX_MODEL_INVALID``.
    """
    if not cache_path.is_file():
        return None
    try:
        payload = json.loads(cache_path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, ValueError, RecursionError) as exc:
        raise CodexModelInvalidError(
            f"the Codex models cache {cache_path} cannot be read: {exc}", target_files=[str(cache_path)], fix=_REFRESH
        ) from exc
    models = payload.get("models") if isinstance(payload, dict) else None
    if not isinstance(models, list):
        raise CodexModelInvalidError(
            f"the Codex models cache {cache_path} holds no models list", target_files=[str(cache_path)], fix=_REFRESH
        )
    return [entry for entry in models if isinstance(entry, dict) and isinstance(entry.get("slug"), str)]
