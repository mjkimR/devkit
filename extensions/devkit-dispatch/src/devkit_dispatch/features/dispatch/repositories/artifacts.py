"""Bounded local PNG input and private, attempt-scoped artifact copies."""

from __future__ import annotations

import base64
import hashlib
import os
import stat
import struct
import uuid
import zlib
from collections.abc import Callable
from contextlib import ExitStack, suppress
from pathlib import Path
from types import TracebackType
from typing import Self

_LIMIT = 8 * 1024 * 1024
_TOTAL = 4 * _LIMIT
_MAX_SCANLINES = 64 * 1024 * 1024
_SIGNATURE = b"\x89PNG\r\n\x1a\n"
# Channels and allowed sample depths by PNG color type.
_FORMATS = {0: (1, (1, 2, 4, 8, 16)), 2: (3, (8, 16)), 3: (1, (1, 2, 4, 8)), 4: (2, (8, 16)), 6: (4, (8, 16))}
# First pixel and strides in each Adam7 pass.
_ADAM7 = ((0, 0, 8, 8), (4, 0, 8, 8), (0, 4, 4, 8), (2, 0, 4, 4), (0, 2, 2, 4), (1, 0, 2, 2), (0, 1, 1, 2))


class _Rejected(ValueError):
    """Only fixed reasons from this exception may reach an attempt report."""


def _paeth(left: int, above: int, diagonal: int) -> int:
    prediction = left + above - diagonal
    a, b, c = abs(prediction - left), abs(prediction - above), abs(prediction - diagonal)
    if a <= b and a <= c:
        return left
    return above if b <= c else diagonal


def _indexed_pass(
    raw: bytes, start: int, end: int, stride: int, pixels: int, depth: int, palette: int, check: Callable[[], None]
) -> None:
    """Undo byte filters before testing packed palette indices. Each Adam7 pass starts a new row history."""
    mask = (1 << depth) - 1
    previous = bytearray(stride - 1)
    budget = 0
    for offset in range(start, end, stride):
        method = raw[offset]
        row = bytearray(raw[offset + 1 : offset + stride])
        left = diagonal = 0
        for column, delta in enumerate(row):
            if budget == 0:
                check()
                budget = 16384
            budget -= 1
            above = previous[column]
            if method == 1:
                delta += left
            elif method == 2:
                delta += above
            elif method == 3:
                delta += (left + above) // 2
            elif method == 4:
                delta += _paeth(left, above, diagonal)
            left = row[column] = delta & 255
            diagonal = above
            # Discard padding bits in the last byte of a short packed row.
            used = min(8, pixels * depth - column * 8)
            for shift in range(8 - depth, 7 - used, -depth):
                if (left >> shift) & mask >= palette:
                    raise _Rejected("invalid_png")
        previous = row


def _scanlines(header: bytes, compressed: bytearray, palette: int, check: Callable[[], None]) -> None:
    width, height, depth, color, compression, method, interlace = struct.unpack(">IIBBBBB", header)
    if not width or not height or compression or method or interlace > 1:
        raise _Rejected("invalid_png")
    if color not in _FORMATS or depth not in _FORMATS[color][1]:
        raise _Rejected("invalid_png")
    bits = depth * _FORMATS[color][0]
    passes = []
    expected = 0
    for x, y, dx, dy in _ADAM7 if interlace else ((0, 0, 1, 1),):
        if x >= width or y >= height:
            continue
        pixels = (width - x + dx - 1) // dx
        stride = 1 + (pixels * bits + 7) // 8
        rows = (height - y + dy - 1) // dy
        expected += rows * stride
        passes.append((stride, expected, pixels))
    if expected > _MAX_SCANLINES:
        raise _Rejected("oversize")
    decoder = zlib.decompressobj()
    try:
        raw = decoder.decompress(compressed, expected + 1)
    except zlib.error:
        raise _Rejected("invalid_png") from None
    if len(raw) != expected or not decoder.eof or decoder.unused_data:
        raise _Rejected("invalid_png")
    start = 0
    for stride, end, pixels in passes:
        if max(raw[start:end:stride]) > 4:
            raise _Rejected("invalid_png")
        if color == 3 and palette < 1 << depth:
            _indexed_pass(raw, start, end, stride, pixels, depth, palette, check)
        start = end


def _validate_png(data: bytes, check: Callable[[], None] = lambda: None) -> None:
    if not data.startswith(_SIGNATURE):
        raise _Rejected("invalid_png")
    offset = len(_SIGNATURE)
    header = b""
    compressed = bytearray()
    palette = 0
    transparent = False
    has_idat = False
    previous = b""
    while offset + 12 <= len(data):
        length, tag = struct.unpack_from(">I4s", data, offset)
        end = offset + 8 + length
        if end + 4 > len(data) or not tag.isalpha() or not tag[2:3].isupper():
            raise _Rejected("invalid_png")
        if zlib.crc32(data[offset + 4 : end]) != int.from_bytes(data[end : end + 4], "big"):
            raise _Rejected("invalid_png")
        body = data[offset + 8 : end]
        offset = end + 4
        if not header:
            if tag != b"IHDR" or length != 13:
                raise _Rejected("invalid_png")
            header = body
        elif tag == b"PLTE":
            if palette or transparent or has_idat or header[9] in (0, 4):
                raise _Rejected("invalid_png")
            if length % 3 or not 0 < length <= 768:
                raise _Rejected("invalid_png")
            palette = length // 3
            if header[9] == 3 and palette > 1 << header[8]:
                raise _Rejected("invalid_png")
        elif tag == b"tRNS":
            if transparent or has_idat:
                raise _Rejected("invalid_png")
            color = header[9]
            if not (
                (color == 0 and length == 2) or (color == 2 and length == 6) or (color == 3 and 0 < length <= palette)
            ):
                raise _Rejected("invalid_png")
            transparent = True
        elif tag == b"IDAT":
            if (has_idat and previous != tag) or (header[9] == 3 and not palette):
                raise _Rejected("invalid_png")
            has_idat = True
            compressed.extend(body)
        elif tag == b"IEND":
            if length or offset != len(data) or not compressed:
                raise _Rejected("invalid_png")
            _scanlines(header, compressed, palette, check)
            return
        elif tag[:1].isupper():
            raise _Rejected("invalid_png")
        previous = tag
    raise _Rejected("invalid_png")


def _check_file(initial: os.stat_result, current: os.stat_result) -> None:
    if not stat.S_ISREG(current.st_mode) or current.st_nlink != 1:
        raise _Rejected("unsafe_file")
    if not os.path.samestat(initial, current) or initial.st_ctime_ns != current.st_ctime_ns:
        raise _Rejected("changed_file")
    if initial.st_size != current.st_size or initial.st_mtime_ns != current.st_mtime_ns:
        raise _Rejected("changed_file")


def _read(name: str, directory: int | None, limit: int) -> bytes:
    before = os.stat(name, dir_fd=directory, follow_symlinks=False)
    _check_file(before, before)
    if before.st_size > limit:
        raise _Rejected("oversize")
    fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=directory)
    with os.fdopen(fd, "rb") as stream:
        _check_file(before, os.fstat(fd))
        data = stream.read(before.st_size + 1)
        if len(data) != before.st_size:
            raise _Rejected("changed_file")
        _check_file(before, os.fstat(fd))
        _check_file(before, os.stat(name, dir_fd=directory, follow_symlinks=False))
    return data


def read_image(path: str) -> str:
    """Capture the exact PNG once for reuse across assignments."""
    try:
        if "://" in path or path.startswith("//"):
            raise _Rejected("unsafe_path")
        data = _read(path, None, _LIMIT)
        _validate_png(data)
    except (OSError, ValueError):
        raise ValueError("invalid local PNG") from None
    return base64.b64encode(data).decode("ascii")


def _inline(value: str, limit: int) -> bytes:
    if len(value) > 4 * ((limit + 2) // 3):
        raise _Rejected("oversize")
    try:
        data = base64.b64decode(value, validate=True)
    except ValueError:
        raise _Rejected("invalid_base64") from None
    if len(data) > limit:
        raise _Rejected("oversize")
    if base64.b64encode(data).decode("ascii") != value:
        raise _Rejected("invalid_base64")
    return data


def _check_directory(path: Path, fd: int) -> None:
    info = path.lstat()
    if not os.path.samestat(os.fstat(fd), info) or info.st_mode & 0o077:
        raise _Rejected("unsafe_directory")


class Collector:
    """Pin fresh private directories before launching the peer. Never reopen them by path."""

    def __init__(self, output: Path, evidence: Path, check: Callable[[], None] = lambda: None) -> None:
        self._check = check
        self._output = output.absolute()
        self._evidence = evidence.absolute()
        self._remaining = _TOTAL
        self._stack = ExitStack()

    def __enter__(self) -> Self:
        with ExitStack() as stack:
            self._output.mkdir(mode=0o700)
            self._evidence.mkdir(mode=0o700)
            flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
            self._source = os.open(self._output, flags)
            stack.callback(os.close, self._source)
            self._store = os.open(self._evidence, flags)
            stack.callback(os.close, self._store)
            self._stack = stack.pop_all()
        return self

    def __exit__(
        self, exc_type: type[BaseException] | None, exc: BaseException | None, tb: TracebackType | None
    ) -> None:
        self._stack.close()

    def _candidate(self, event: dict[str, object]) -> bytes:
        limit = min(_LIMIT, self._remaining)
        if "data" in event and "path" not in event and isinstance(value := event["data"], str):
            return _inline(value, limit)
        if "data" in event or not isinstance(path := event.get("path"), str):
            raise _Rejected("invalid_report")
        name = path.removeprefix(f"{self._output}/")
        if name in ("", ".", "..") or any(char in name for char in "/\\:\0"):
            raise _Rejected("unsafe_path")
        _check_directory(self._output, self._source)
        data = _read(name, self._source, limit)
        _check_directory(self._output, self._source)
        return data

    def _save(self, kind: str, data: bytes) -> dict[str, object]:
        _check_directory(self._evidence, self._store)
        name = uuid.uuid4().hex + (".png" if kind == "image" else ".bin")
        path = self._evidence / name
        digest = hashlib.sha256(data).hexdigest()
        flags = os.O_RDWR | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW
        fd = os.open(name, flags, 0o600, dir_fd=self._store)
        try:
            with os.fdopen(fd, "w+b") as stream:
                stream.write(data)
                stream.seek(0)
                saved = stream.read(len(data) + 1)
                info = os.fstat(fd)
                if info.st_size != len(data) or hashlib.sha256(saved).hexdigest() != digest:
                    raise _Rejected("copy_failed")
                _check_file(info, path.lstat())
                _check_directory(self._evidence, self._store)
        except (OSError, ValueError):
            with suppress(OSError):
                os.unlink(name, dir_fd=self._store)
            raise
        return {"kind": kind, "sha256": digest, "size": len(data), "path": str(path)}

    def collect(self, event: dict[str, object]) -> dict[str, object]:
        """Keep raw paths, inline data and operating system diagnostics out of rejection records."""
        kind = event.get("kind")
        if not isinstance(kind, str) or kind not in ("image", "file"):
            return {"kind": "invalid", "reason": "invalid_report"}
        try:
            data = self._candidate(event)
            if not data:
                raise _Rejected("empty")
            self._remaining -= len(data)
            if kind == "image":
                _validate_png(data, self._check)
            return self._save(kind, data)
        except _Rejected as error:
            return {"kind": kind, "reason": str(error)}
        except (OSError, ValueError):
            return {"kind": kind, "reason": "unavailable"}
