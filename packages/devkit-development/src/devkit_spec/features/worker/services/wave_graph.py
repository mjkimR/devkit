"""Admit opted-in task graphs in declaration order before consulting the filesystem."""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from devkit_spec.base.errors import WaveGraphInvalidError
from devkit_spec.features.entrypoints.repositories.bundle import (
    TASK_ID,
    TaskBoundary,
    is_wave_marker,
    parse_boundaries,
    parse_wave_handoffs,
    task_prose,
)

_WAVE = re.compile(r"^##[ \t]+Wave\b")
_FIELD = re.compile(r"^(?:[-*+]\s+)?\**_(Boundary|Requirements|Depends-On|Exit-Check|Expected-Red)\b")
_EXPECTED_RED = re.compile(r"`[^`\s][^`]*`(?:\s*,\s*`[^`\s][^`]*`)*\s+until\s+(T-[0-9]{2,})")


@dataclass
class _Task:
    id: str
    wave: int
    indent: int
    boundary: TaskBoundary
    fields: set[str] = field(default_factory=set)
    expected_red: tuple[int, str] | None = None

    def add_field(self, name: str, line: str, number: int, earlier: dict[str, int]) -> None:
        child = line.removeprefix(" " * (self.indent + 2) + "- ")
        if child == line:
            raise WaveGraphInvalidError(f"line {number}: {name} must be a direct child of {self.id}")
        if name == "Boundary":
            if reason := self.boundary.wave_errors_by_line.get(number):
                raise WaveGraphInvalidError(f"line {number}: invalid boundary on {self.id}: {reason}")
            if not re.match(r"^\**_Boundary\**\s*:", child) or not self.boundary.values:
                raise WaveGraphInvalidError(f"line {number}: invalid literal boundary on {self.id}")
        else:
            label = f"_{name}:"
            if not child.startswith(label) or not child.endswith("_"):
                raise WaveGraphInvalidError(f"line {number}: malformed {name} on {self.id}")
            value = child[len(label) : -1].strip()
            if not value:
                raise WaveGraphInvalidError(f"line {number}: empty {name} on {self.id}")
            if name == "Requirements" and not all(re.fullmatch(r"AC-[0-9]{2,}", ac.strip()) for ac in value.split(",")):
                raise WaveGraphInvalidError(f"line {number}: invalid Requirements on {self.id}: {value}")
            if name == "Depends-On":
                if name in self.fields:
                    raise WaveGraphInvalidError(f"line {number}: duplicate Depends-On on {self.id}")
                if value != "none":
                    dependencies: set[str] = set()
                    for raw in value.split(","):
                        target = raw.strip()
                        if target in dependencies or earlier.get(target, self.wave) >= self.wave:
                            raise WaveGraphInvalidError(f"line {number}: invalid dependency {self.id} -> {target}")
                        dependencies.add(target)
            if name == "Expected-Red":
                if name in self.fields:
                    raise WaveGraphInvalidError(f"line {number}: duplicate Expected-Red on {self.id}")
                if not (expected := _EXPECTED_RED.fullmatch(value)):
                    raise WaveGraphInvalidError(f"line {number}: invalid Expected-Red on {self.id}: {value}")
                self.expected_red = (number, expected[1])
        self.fields.add(name)

    def finish(self) -> None:
        for name in ("Boundary", "Requirements", "Depends-On", "Exit-Check"):
            if name not in self.fields:
                raise WaveGraphInvalidError(f"{self.id} is missing {name}")


def wave_declarations(text: str) -> list[tuple[int, str, str]] | None:
    """Return validated (wave, task ID, path) declarations, or None for a sequential list."""
    lines = list(task_prose(text))
    if not any(is_wave_marker(line) for line in lines):
        parse_wave_handoffs(text, ())
        return None

    boundaries = {task.index: task for task in parse_boundaries(text)}
    wave_count = 0
    last_task_wave = 0
    task_waves: dict[str, int] = {}
    declarations: list[tuple[int, str, str]] = []
    wave = 0
    ordinal = 0
    current: _Task | None = None
    tasks: list[_Task] = []
    for line in lines:
        content = line.text.rstrip()
        if not content:
            continue
        stripped = content.lstrip()
        indent = len(content) - len(stripped)
        if current is not None and (line.task is not None or indent <= current.indent):
            current.finish()
            current = None
        if _WAVE.match(content):
            if wave_count != last_task_wave:
                raise WaveGraphInvalidError(f"Wave {wave_count} declares no tasks")
            wave_count += 1
            if content != f"## Wave {wave_count}":
                raise WaveGraphInvalidError(f"line {line.number}: expected ## Wave {wave_count}, found {content}")
            wave = wave_count
        elif re.match(r"^#{1,2}[ \t]", content):
            wave = 0
        elif line.task is not None:
            ordinal += 1
            ids = TASK_ID.findall(line.task.title)
            if not wave or len(ids) != 1 or ids[0] in task_waves:
                raise WaveGraphInvalidError(
                    f"line {line.number}: expected a unique [T-NN] in a wave: {line.task.title}"
                )
            task_id = ids[0]
            boundary = boundaries[ordinal]
            current = _Task(task_id, wave, indent, boundary)
            tasks.append(current)
            last_task_wave = wave
            task_waves[task_id] = wave
            declarations.extend((wave, task_id, path) for path in boundary.values)
        elif match := _FIELD.match(stripped):
            if current is None:
                raise WaveGraphInvalidError(f"line {line.number}: {match[1]} has no enclosing task")
            current.add_field(match[1], content, line.number, task_waves)
    if current is not None:
        current.finish()
    if wave_count != last_task_wave:
        raise WaveGraphInvalidError(f"Wave {wave_count} declares no tasks")
    for task in tasks:
        if task.expected_red is not None:
            number, target = task.expected_red
            if task_waves.get(target, task.wave) <= task.wave:
                raise WaveGraphInvalidError(
                    f"line {number}: Expected-Red on {task.id} is not cleared by a later-wave task: {target}"
                )
    parse_wave_handoffs(text, range(1, wave_count + 1))
    return declarations
