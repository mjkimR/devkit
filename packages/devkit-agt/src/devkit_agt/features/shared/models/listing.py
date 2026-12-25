"""What ``devkit shared map`` returns."""

from __future__ import annotations

from dataclasses import dataclass, field

from devkit_agt.features.shared.models.errors import MarkerInvalidWarning
from devkit_agt.features.shared.models.marker import Marker


@dataclass(frozen=True)
class SharedSymbol:
    """A marked symbol and the workspace-relative file that holds it."""

    path: str
    marker: Marker

    def to_dict(self) -> dict[str, object]:
        return {
            "symbol": self.marker.symbol,
            "topic": self.marker.topic,
            "kind": self.marker.kind,
            "path": self.path,
            "line": self.marker.line,
            "summary": self.marker.summary,
            "use_when": self.marker.use_when,
            "not_when": self.marker.not_when,
        }


@dataclass(frozen=True)
class Module:
    """A Python file, relative to the package's source directory, with its unmarked top-level functions."""

    path: str
    functions: tuple[str, ...]


@dataclass(frozen=True)
class SharedMap:
    """The visible symbols and, for the target package, the unmarked functions.

    ``modules`` is ``None`` unless function names were asked for; ``too_many`` says that they exceed the limit, so only
    ``features`` holds their counts.
    """

    target: str
    configured: bool
    package: str | None
    source: str | None
    topics: tuple[str, ...] = ()
    symbols: tuple[SharedSymbol, ...] = ()
    features: tuple[tuple[str, int], ...] = ()
    functions: int = 0
    python: bool = False
    modules: tuple[Module, ...] | None = None
    too_many: bool = False
    selected: tuple[str, ...] = ()
    notices: tuple[MarkerInvalidWarning, ...] = field(default=())

    def by_topic(self) -> list[tuple[str, list[SharedSymbol]]]:
        """The topics with a visible symbol, in configured order."""
        grouped = [(name, [item for item in self.symbols if item.marker.topic == name]) for name in self.topics]
        return [(name, items) for name, items in grouped if items]

    def to_dict(self) -> dict[str, object]:
        chosen = [item for item in self.symbols if item.marker.topic in self.selected]
        return {
            "for": self.target,
            "configured": self.configured,
            "package": self.package,
            "source": self.source,
            "topics": [
                {"name": name, "symbols": [item.marker.symbol for item in items]} for name, items in self.by_topic()
            ],
            "features": [{"path": path, "count": count} for path, count in self.features],
            **({"symbols": [item.to_dict() for item in chosen]} if self.selected else {}),
            **(
                {
                    "python": self.python,
                    "too_many": self.too_many,
                    "modules": [{"path": item.path, "functions": list(item.functions)} for item in self.modules],
                }
                if self.modules is not None
                else {}
            ),
            "notices": [item.to_dict() for item in self.notices],
        }
