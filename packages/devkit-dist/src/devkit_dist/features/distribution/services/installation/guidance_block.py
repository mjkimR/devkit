"""Host guidance block: the managed orientation index in the root ``AGENTS.md``.

``devkit sync`` writes one marker-delimited block into the consumer's root
``AGENTS.md`` so that any agent session, including one started without a
skill, learns that devkit-managed assets exist and how to load their context.
Everything outside the markers belongs to the project and is preserved byte
for byte. The receipt records the block's SHA-256; a block edited by hand is
a conflict, exactly like a modified managed file. Line endings are not
content: a file checked out with CRLF keeps CRLF, and the digest is taken over
the block with LF line endings.
"""

from __future__ import annotations

import re

from devkit_dist.base.invocation import devkit_command
from devkit_dist.features.distribution.models.content import sha256
from devkit_dist.features.distribution.models.errors import GuidanceBlockError
from devkit_dist.features.distribution.services.installation.workspace import AGENTS_FILE
from devkit_dist.features.project.repositories.receipt import GUIDANCE_END, GUIDANCE_START

START = GUIDANCE_START
END = GUIDANCE_END

_START_LINE = re.compile(rf"^{re.escape(START)}[ \t]*\r?$", re.MULTILINE)
_END_LINE = re.compile(rf"^{re.escape(END)}[ \t]*\r?$", re.MULTILINE)


def render(
    bundles: list[str],
    fragments: list[str] | tuple[str, ...] = (),
    *,
    context_bundles: list[str],
    context_exempt: bool = False,
) -> str:
    """Return the block text (markers included, no trailing newline) for a selection.

    Every agent and subagent session loads the block, so devkit's own lines carry only what no skill description,
    constitution or command output already tells the agent. ``fragments`` are the selection's rendered ``guidance``
    assets, placed after devkit's own lines in the order the caller fixes (bundle, then asset ID).
    The context line names only ``context_bundles`` and says other installed bundles need no load; with no context
    bundle it says no installed bundle needs one. ``context_exempt`` marks a selection where a context bundle's selected
    skill omits the context prerequisite; the context line then ends saying such a skill needs no load.
    """
    if not bundles:
        context = (
            f"- No bundle is selected. `{devkit_command('status --bundles')}` shows installed bundles;"
            f" `{devkit_command('add <bundle>')}` selects one."
        )
    elif context_bundles:
        context = (
            "- Before using assets of "
            + ", ".join(f"`{b}`" for b in context_bundles)
            + f", run `{devkit_command('get-context <bundle>')}` once per agent context and again after context loss"
        )
        if set(bundles) - set(context_bundles):
            context += "; other installed bundles need no load"
        context += "."
        if context_exempt:
            context += " A skill without a context prerequisite needs no load."
    else:
        context = "- No installed bundle needs a context load."
    lines = [
        START,
        "## devkit",
        "",
        context,
        "- `devkit sync` manages this block: edit only outside its markers, and never edit `.devkit/managed/` or"
        " projected agent files; change the source bundle or use `devkit override`.",
        *fragments,
        END,
    ]
    return "\n".join(lines)


def normalize(block: str) -> str:
    """The block with LF line endings: what is compared and hashed."""
    return block.replace("\r\n", "\n")


def digest(block: str) -> str:
    return sha256(normalize(block).encode("utf-8"))


def _locate(text: str) -> tuple[int, int] | None:
    starts = list(_START_LINE.finditer(text))
    ends = list(_END_LINE.finditer(text))
    if not starts and not ends and START not in text and END not in text:
        return None
    if (
        len(starts) != 1
        or len(ends) != 1
        or text.count(START) != 1
        or text.count(END) != 1
        or ends[0].start() < starts[0].end()
    ):
        raise GuidanceBlockError(
            f"malformed guidance block in {AGENTS_FILE}: expected exactly one {START} line and one {END} line,"
            " each on a line of its own"
        )
    end = ends[0].end()
    if text[end - 1 : end] == "\r":
        end -= 1
    return starts[0].start(), end


def decode(data: bytes | None) -> str | None:
    if data is None:
        return None
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise GuidanceBlockError(f"{AGENTS_FILE} is not UTF-8") from exc


def extract(text: str | None) -> str | None:
    """Return the current block (markers included) or ``None`` when the file has none."""
    if text is None:
        return None
    span = _locate(text)
    if span is None:
        return None
    return text[span[0] : span[1]]


def compose(text: str | None, block: str) -> str:
    """Create, append or replace the block, preserving every byte outside the markers.

    The block is written with the file's line ending (CRLF when the file uses it).
    """
    if text is None:
        return block + "\n"
    newline = "\r\n" if "\r\n" in text else "\n"
    block = normalize(block).replace("\n", newline)
    span = _locate(text)
    if span is None:
        if not text:
            return block + newline
        separator = "" if text.endswith(newline * 2) else (newline if text.endswith(newline) else newline * 2)
        return text + separator + block + newline
    return text[: span[0]] + block + text[span[1] :]


def strip(text: str) -> str | None:
    """Remove the block; ``None`` means nothing but the block was in the file.

    Only the separator ``compose`` adds goes with it: text on both sides stays
    apart by a blank line when one stood next to the block, so paragraphs
    around it never merge.
    """
    span = _locate(text)
    if span is None:
        return text
    newline = "\r\n" if "\r\n" in text else "\n"
    before, after = text[: span[0]], text[span[1] :]
    if after.startswith(newline):
        after = after[len(newline) :]
    head, tail = before.rstrip("\r\n"), after.lstrip("\r\n")
    if head and tail:
        blank = before.endswith(newline * 2) or after.startswith(newline)
        remainder = head + newline * (2 if blank else 1) + tail
    else:
        remainder = head + newline if head else tail
    if remainder.strip() == "":
        return None
    if not remainder.endswith("\n"):
        remainder += newline
    return remainder
