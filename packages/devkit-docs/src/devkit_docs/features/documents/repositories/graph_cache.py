"""One disposable, checksummed HEAD projection. A cache miss never changes the comparison."""

from __future__ import annotations

import hashlib
import json
import os
from dataclasses import asdict
from pathlib import Path
from typing import Any, get_args, get_type_hints

from devkit_core.base.errors import GitError
from devkit_core.core import atomic_write_bytes
from devkit_core.core.git import ignored_paths, run_git
from devkit_core.core.memo import safe_memo_path

from devkit_docs.features.documents.models.graph import EDGE_PROPERTIES, RELATIONS, Edge, Graph, Node, Unresolved, View
from devkit_docs.features.documents.repositories import memo

SCHEMA = 1
_PARTS = ("docs", "document-graph.json")
_FULL = View(history=True)


def _path(root: Path, *, create: bool) -> Path | None:
    relative = Path(".devkit", "transient", *_PARTS)
    # The temporary sibling must be ignored too. Check before creating even an empty directory.
    paths = {relative.parent.as_posix() + "/", relative.as_posix()}
    if ignored_paths(root, paths) != paths:
        return None
    # A temporary commit index can conceal a tracked path in the worktree's own index.
    if "GIT_INDEX_FILE" in os.environ and run_git(root, "ls-files", "-z", "--", relative.as_posix(), isolated_env=True):
        return None
    path = safe_memo_path(root, _PARTS, create=create)
    return path if isinstance(path, Path) else None


def _key(root: Path, identity: str) -> dict[str, object] | None:
    # The parse memo fingerprints all document model and repository modules, including the extractor.
    extractor = memo.fingerprint()
    if extractor is None:
        return None
    return {
        "schema": SCHEMA,
        "extractor": extractor,
        "worktree": hashlib.sha256(os.fsencode(root)).hexdigest(),
        "identity": identity,
    }


def _json(value: object) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("ascii")


def _encode_edge(edge: Edge) -> dict[str, object]:
    return {
        "source": edge.source.path,
        "target": edge.target.path if isinstance(edge.target, Node) else asdict(edge.target),
        "relation": edge.relation,
        **{name: getattr(edge, name) for name in EDGE_PROPERTIES},
    }


def save(root: Path, identity: str, graph: Graph) -> bool:
    """Publish only the full HEAD view, after the caller has revalidated both snapshots."""
    if graph.view != _FULL:
        return False
    try:
        root = root.resolve(strict=True)
        key = _key(root, identity)
        if key is None:
            return False
        payload = {
            "key": key,
            "nodes": [asdict(node) for node in graph.nodes],
            "edges": [_encode_edge(edge) for edge in graph.edges],
        }
        checksum = hashlib.sha256(_json(payload)).hexdigest()
        data = _json({"checksum": checksum, "payload": payload})
        if (path := _path(root, create=True)) is None:
            return False
        atomic_write_bytes(path, data)
    except (GitError, OSError, ValueError, RuntimeError):
        return False
    return True


def _types(model: type) -> dict[str, tuple[type, ...]]:
    """Exact JSON scalar types, including optional fields. A boolean cannot be an integer offset."""
    return {name: get_args(hint) or (hint,) for name, hint in get_type_hints(model).items()}


_NODE = _types(Node)
_UNRESOLVED = _types(Unresolved)
_EDGE = _types(Edge)
del _EDGE["source"], _EDGE["target"]


def _fields(record: object, types: dict[str, tuple[type, ...]]) -> dict[str, Any]:
    if not isinstance(record, dict) or record.keys() != types.keys():
        raise ValueError("unexpected graph fields")
    if any(type(record[name]) not in kinds for name, kinds in types.items()):
        raise ValueError("invalid graph field type")
    return record


def _decode_edge(record: object, nodes: dict[str, Node]) -> Edge:
    if not isinstance(record, dict):
        raise ValueError("invalid edge")
    source = nodes[record.pop("source")]
    target = record.pop("target")
    if isinstance(target, str):
        target = nodes[target]
    else:
        target = Unresolved(**_fields(target, _UNRESOLVED))
        if target.reason not in ("missing", "ambiguous") or target.written != record["written"]:
            raise ValueError("invalid unresolved target")
    edge = Edge(source=source, target=target, **_fields(record, _EDGE))
    if edge.relation not in RELATIONS or min(edge.line, edge.column) < 1 or not 0 <= edge.start <= edge.end:
        raise ValueError("invalid citation")
    return edge


def load(root: Path, identity: str) -> Graph | None:
    """Read a single complete generation matching this worktree, extractor and HEAD capture."""
    try:
        root = root.resolve(strict=True)
        key = _key(root, identity)
        if key is None or (path := _path(root, create=False)) is None:
            return None
        data = json.loads(path.read_text(encoding="ascii"))
        if not isinstance(data, dict) or data.keys() != {"checksum", "payload"}:
            return None
        payload = data["payload"]
        if not isinstance(payload, dict) or payload.keys() != {"key", "nodes", "edges"}:
            return None
        if _json(payload["key"]) != _json(key) or data["checksum"] != hashlib.sha256(_json(payload)).hexdigest():
            return None
        if not isinstance(payload["nodes"], list) or not isinstance(payload["edges"], list):
            return None
        nodes = tuple(Node(**_fields(item, _NODE)) for item in payload["nodes"])
        by_path = {node.path: node for node in nodes}
        if len(by_path) != len(nodes):
            return None
        edges = tuple(_decode_edge(item, by_path) for item in payload["edges"])
        if len({edge.occurrence for edge in edges}) != len(edges):
            return None
        return Graph(_FULL, nodes, edges)
    except (GitError, OSError, ValueError, RuntimeError, KeyError, TypeError):
        return None
