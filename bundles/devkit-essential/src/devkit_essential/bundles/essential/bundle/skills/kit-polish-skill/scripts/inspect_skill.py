#!/usr/bin/env python3
"""Read-only skill inspection for Python 3.10+. Handles simple frontmatter and inline links."""

import argparse
import io
import re
import sys
from pathlib import Path
from urllib.parse import unquote


def trigger(lines: list[str], expected: str) -> list[str]:
    if not lines or lines[0] != "---" or "---" not in lines[1:]:
        return ["ERROR SKILL.md missing frontmatter"]
    header = lines[1 : lines.index("---", 1)]
    issues: list[str] = []
    for key, limit in (("name", 64), ("description", 1024)):
        indices = [i for i, line in enumerate(header) if line.startswith(key + ":")]
        if len(indices) != 1:
            issues.append(f"ERROR SKILL.md expected one {key}")
            continue
        index = indices[0]
        field = header[index].partition(":")[2]
        if field and not field[0].isspace():
            issues.append(f"MANUAL SKILL.md missing separator after {key}")
            continue
        raw = field.strip()
        continuation: list[str] = []
        for line in header[index + 1 :]:
            if line and not line[0].isspace():
                break
            continuation.append(line)
        if (
            raw in (">", ">-", "|", "|-")
            and all(line.strip() for line in continuation)
            and len({len(line) - len(line.lstrip()) for line in continuation}) <= 1
        ):
            separator = " " if raw.startswith(">") else "\n"
            value = separator.join(line.lstrip(" ") for line in continuation)
            if value and not raw.endswith("-"):
                value += "\n"
        elif (
            any(continuation)
            or raw.lower() in ("null", "~", "true", "false")
            or raw.startswith((">", "|", "&", "*", "[", "{", "!", "#"))
            or " #" in raw
        ):
            issues.append(f"MANUAL SKILL.md complex {key}")
            continue
        elif raw.startswith(("'", '"')):
            if len(raw) < 2 or raw[-1] != raw[0] or raw[0] in raw[1:-1] or "\\" in raw:
                issues.append(f"MANUAL SKILL.md quoted {key}")
                continue
            value = raw[1:-1]
        elif re.search(r":(?:\s|$)", raw):
            issues.append(f"MANUAL SKILL.md ambiguous plain {key}")
            continue
        else:
            value = raw
        print(f"FIELD {key} length={len(value)}")
        if not value.strip() or len(value) > limit:
            issues.append(f"ERROR SKILL.md invalid {key} length")
        elif key == "name" and (value != expected or not re.fullmatch("[a-z0-9-]+", value)):
            issues.append("ERROR SKILL.md invalid name or directory mismatch")
    return issues


def links(path: Path, lines: list[str], root: Path) -> list[str]:
    issues: list[str] = []
    fence = ""
    for number, line in enumerate(lines, 1):
        if fence:
            if line.strip().startswith(fence) and not line.strip().strip(fence[0]):
                fence = ""
            continue
        opening = re.match(r"^ {0,3}(`{3,}|~{3,})", line)
        if opening:
            fence = opening[1]
            continue
        location = f"{path.relative_to(root)}:{number}"
        text = re.sub(r"(`+)[^`]*?\1", "", line)
        if re.match(r"^\s*\[[^]]+\]:", text):
            issues.append(f"MANUAL {location} reference definition")
        for match in re.finditer(r"\]\(", text):
            simple = re.match(r"([^()\s]+)\)", text[match.end() :])
            if not simple:
                issues.append(f"MANUAL {location} complex link")
                continue
            target = simple[1]
            if target.startswith("<") and target.endswith(">") and len(target) > 2:
                target = target[1:-1]
            elif "<" in target or ">" in target:
                issues.append(f"MANUAL {location} complex link")
                continue
            if re.match(r"^[a-zA-Z][\w+.-]*:|^[/#?]", target):
                continue
            local = unquote(re.split("[?#]", target, maxsplit=1)[0])
            destination = (path.parent / local).resolve()
            if not destination.is_relative_to(root):
                issues.append(f"MANUAL {location} link outside target")
            elif not destination.exists():
                issues.append(f"ERROR {location} missing link {local}")
    return issues


def inspect(root: Path) -> int:
    if not (root / "SKILL.md").is_file():
        print("ERROR missing SKILL.md")
        return 1
    issues: list[str] = []
    for path in sorted(root.rglob("*.md")):
        if path.is_symlink():
            issues.append(f"MANUAL {path.relative_to(root)} symbolic link")
            continue
        if not path.is_file():
            continue
        data = path.read_bytes()
        text = data.decode("utf-8")
        lines = text.splitlines()
        print(f"SIZE {path.relative_to(root)} lines={len(lines)} words={len(text.split())} bytes={len(data)}")
        if path == root / "SKILL.md":
            issues.extend(trigger(lines, root.name))
        issues.extend(links(path, lines, root))
    for issue in issues:
        print(issue)
    if any(issue.startswith("ERROR") for issue in issues):
        return 1
    return 2 if issues else 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", type=Path)
    args = parser.parse_args()
    try:
        return inspect(args.target.resolve())
    except (OSError, ValueError, RuntimeError) as error:
        print(f"MANUAL inspection incomplete: {error}")
        return 2


if __name__ == "__main__":
    if isinstance(sys.stdout, io.TextIOWrapper):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
