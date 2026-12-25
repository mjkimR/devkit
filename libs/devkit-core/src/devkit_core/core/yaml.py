"""Lazy, safe YAML reads through PyYAML's LibYAML implementation."""

from __future__ import annotations

from typing import Any

import yaml

from devkit_core.base.errors import YamlBindingUnavailableError


def require_libyaml(*, source: str = "YAML input") -> type[Any]:
    """Return PyYAML's C safe loader or raise an actionable runtime dependency error."""
    loader = getattr(yaml, "CSafeLoader", None)
    if loader is None:
        raise YamlBindingUnavailableError(source)
    return loader


# [SHARED: safe_load topic=yaml-and-json summary="Parse YAML text with the LibYAML safe loader"]
# [USE_WHEN: "reading a YAML record or data file"]
# [NOT_WHEN: "reading document frontmatter, which must refuse duplicate keys"]
def safe_load(text: str, *, source: str = "YAML input", loader: type[Any] | None = None) -> Any:
    """Load a YAML value with LibYAML, optionally using a C-safe-loader subclass."""
    base = require_libyaml(source=source)
    selected = loader or base
    if not issubclass(selected, base):
        raise TypeError("a custom YAML loader must subclass yaml.CSafeLoader")
    return yaml.load(text, Loader=selected)


# [SHARED: safe_compose topic=yaml-and-json summary="Compose YAML into nodes that keep line and column"]
# [USE_WHEN: "reporting the position of a YAML key or value"]
# [NOT_WHEN: "needing only the values"]
def safe_compose(text: str, *, source: str = "YAML input") -> yaml.Node | None:
    """Compose a YAML node with LibYAML, preserving native parser errors and marks."""
    return yaml.compose(text, Loader=require_libyaml(source=source))
