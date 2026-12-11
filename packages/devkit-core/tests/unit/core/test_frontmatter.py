from __future__ import annotations

import datetime
import importlib
from collections.abc import Iterator

import pytest
import yaml
import yaml.parser
from devkit_core.core import FrontmatterError, YamlBindingUnavailableError, frontmatter
from devkit_core.core.frontmatter import locate, parse
from yaml.scanner import ScannerError


@pytest.fixture(autouse=True)
def require_libyaml_available() -> None:
    if not hasattr(yaml, "CSafeLoader"):
        pytest.skip("PyYAML has no libyaml")


def test_no_frontmatter_returns_whole_text() -> None:
    doc = parse("# Title\n\nbody\n")
    assert doc.data is None and doc.body == "# Title\n\nbody\n" and doc.body_line == 1
    assert locate("# Title\n") is None


@pytest.mark.parametrize("text", ["", "﻿", " ---\na: 1\n---\n", "----\na: 1\n---\n", "x\n---\na: 1\n---\n"])
def test_texts_without_an_opener(text: str) -> None:
    assert locate(text) is None
    assert parse(text).data is None


def test_bom_is_dropped_from_a_body_without_frontmatter() -> None:
    assert parse("﻿hello\n").body == "hello\n"


def test_basic_block() -> None:
    doc = parse("---\ntitle: Hello\ntags: [a, b]\n---\nbody line\n")
    assert doc.data == {"title": "Hello", "tags": ["a", "b"]}
    assert doc.body == "body line\n"
    assert doc.body_line == 5


def test_crlf_and_trailing_spaces_on_delimiters() -> None:
    text = "--- \r\ntitle: Hello\r\n---\t\r\nbody\r\n"
    doc = parse(text)
    assert doc.data == {"title": "Hello"} and doc.body == "body\r\n" and doc.body_line == 4
    block = locate(text)
    assert block is not None and block.newline == "\r\n" and block.closer == "---"


def test_dot_closer() -> None:
    doc = parse("---\na: 1\n...\nrest\n")
    assert doc.data == {"a": 1} and doc.body == "rest\n"
    block = locate("---\na: 1\n...\nrest\n")
    assert block is not None and block.closer == "..."


def test_bom_before_opener() -> None:
    text = "﻿---\nname: x\n---\nbody"
    block = locate(text)
    assert block is not None and block.start == 1 and text[block.start : block.header_start] == "---\n"
    doc = parse(text)
    assert doc.data == {"name": "x"} and doc.body == "body"


def test_closer_at_end_without_newline() -> None:
    doc = parse("---\na: 1\n---")
    assert doc.data == {"a": 1} and doc.body == "" and doc.body_line == 4


def test_empty_header_is_an_empty_mapping() -> None:
    for text in ("---\n---\nbody\n", "---\n\n  \n---\n"):
        assert parse(text).data == {}


def test_offsets_allow_byte_preserving_rewrites() -> None:
    text = "---\r\nb: 2 # keep\r\na: 1\r\n...\r\n\r\n# Body\r\n"
    block = locate(text)
    assert block is not None
    assert block.header == "b: 2 # keep\r\na: 1\r\n"
    assert text[block.header_start : block.header_end] == block.header
    assert text[block.header_end : block.end] == "...\r\n"
    assert text[block.end :] == "\r\n# Body\r\n"
    rebuilt = text[: block.header_start] + block.header.replace("a: 1", "a: 9") + text[block.header_end :]
    assert rebuilt == text.replace("a: 1", "a: 9")
    assert block.body_line == 5


@pytest.mark.parametrize("text", ["---\na: 1\n", "---\n", "---", "﻿---\r\na: 1\r\n"])
def test_unclosed_block_is_an_error(text: str) -> None:
    with pytest.raises(FrontmatterError, match="never closed"):
        locate(text)
    with pytest.raises(FrontmatterError):
        parse(text)


@pytest.mark.parametrize(
    ("header", "message"),
    [
        ("- a\n- b\n", "must be a YAML mapping, not list"),
        ("just text\n", "must be a YAML mapping, not str"),
        ("1: one\n", "keys must be strings"),
        ("a: [unclosed\n", "invalid YAML frontmatter"),
        ("a: 1\na: 2\n", "duplicate key 'a'"),
        ("outer:\n  x: 1\n  x: 2\n", "duplicate key 'x'"),
        ("? [a]\n: 1\n", "invalid YAML frontmatter"),
    ],
)
@pytest.mark.contract("CAP-DOCS-document-model#frontmatter-grammar")
def test_invalid_headers(header: str, message: str) -> None:
    with pytest.raises(FrontmatterError, match=message.replace("[", r"\[")):
        parse(f"---\n{header}---\n")


def test_duplicate_detection_compares_resolved_keys() -> None:
    with pytest.raises(FrontmatterError, match="duplicate key"):
        parse("---\nx:\n  1: a\n  0x1: b\n---\n")


def test_merge_keys_may_be_overridden() -> None:
    doc = parse("---\nbase: &b {x: 1, y: 2}\nchild:\n  <<: *b\n  x: 3\n---\n")
    assert doc.data == {"base": {"x": 1, "y": 2}, "child": {"x": 3, "y": 2}}


def test_dates_stay_python_objects() -> None:
    doc = parse("---\nday: 2026-10-12\nat: 2026-10-12T08:30:00Z\n---\n")
    assert doc.data is not None
    assert doc.data["day"] == datetime.date(2026, 10, 12)
    assert isinstance(doc.data["at"], datetime.datetime)


def test_unicode_content() -> None:
    doc = parse("---\ntitle: 안녕 — ünïcode ✓\n---\n본문\n")
    assert doc.data == {"title": "안녕 — ünïcode ✓"} and doc.body == "본문\n"


def test_horizontal_rule_later_in_body_is_body() -> None:
    doc = parse("---\na: 1\n---\ntext\n---\nmore\n")
    assert doc.data == {"a": 1} and doc.body == "text\n---\nmore\n"


def test_only_newline_ends_a_line() -> None:
    # A form feed or a lone carriage return does not split lines.
    assert locate("---\x0ca: 1\n---\n") is None
    assert locate("---\ra: 1\n---\n") is None


@pytest.mark.parametrize("header", ["created: 2024-02-30\n", "created: 2024-13-01\n", "at: 2024-01-01 25:00:00\n"])
def test_an_impossible_date_is_a_frontmatter_error(header: str) -> None:
    with pytest.raises(FrontmatterError, match="invalid YAML frontmatter"):
        parse(f"---\n{header}---\nbody\n")


NESTING_LIMIT = 50


def nested(depth: int) -> str:
    return "[" * depth + "0" + "]" * depth


@pytest.fixture
def forced_nesting_limit(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    """Give LibYAML a nesting limit of ``NESTING_LIMIT`` on every PyYAML release.

    PyYAML 6.0.4 exposes LibYAML's limit, which is lowered and restored. An earlier release has none, so a loader raises
    the error 6.0.4 raises: the open bracket that reaches the limit fails the scan with LibYAML's own wording.
    """
    binding = importlib.import_module("yaml._yaml")
    set_limit = getattr(binding, "_set_max_nest_level", None)
    if set_limit is not None:
        previous = binding._get_max_nest_level()
        set_limit(NESTING_LIMIT)
        try:
            yield
        finally:
            set_limit(previous)
        return

    class LimitedLoader(yaml.CSafeLoader):
        def __init__(self, stream: str) -> None:
            depth, line, column = 0, 0, 0
            for index, char in enumerate(stream):
                if char in "[{":
                    depth += 1
                    if depth >= NESTING_LIMIT:
                        mark = yaml.Mark("<unicode string>", index, line, column, None, 0)
                        raise ScannerError("while increasing flow level", mark, "exceeded maximum nesting depth", mark)
                elif char in "]}":
                    depth -= 1
                line, column = (line + 1, 0) if char == "\n" else (line, column + 1)
            super().__init__(stream)

    monkeypatch.setattr(yaml, "CSafeLoader", LimitedLoader)
    yield


@pytest.mark.contract("CAP-DOCS-document-model#frontmatter-grammar")
@pytest.mark.usefixtures("forced_nesting_limit")
def test_nesting_past_the_parser_limit_is_invalid_yaml() -> None:
    # The bracket that reaches the limit sits at header column 3 + 49, so document column 53.
    header = f"title: t\nk: {nested(NESTING_LIMIT + 10)}\n"
    expected = r"(?s)^invalid YAML frontmatter at document line {line}, column 53: .*exceeded maximum nesting depth"
    with pytest.raises(FrontmatterError, match=expected.format(line=3)) as raised:
        parse(f"---\n{header}---\nbody\n")
    assert '"<unicode string>"' not in str(raised.value)
    with pytest.raises(FrontmatterError, match=expected.format(line=2)):
        frontmatter.load_header(header)
    assert frontmatter.load_header(f"k: {nested(NESTING_LIMIT - 1)}\n")["k"]


@pytest.mark.contract("CAP-DOCS-document-model#frontmatter-grammar")
def test_deep_nesting_is_parsed_or_invalid_yaml_without_switching_parsers(monkeypatch: pytest.MonkeyPatch) -> None:
    def refuse(*_args: object, **_kwargs: object) -> None:
        raise AssertionError("the pure-Python YAML parser was used")

    monkeypatch.setattr(yaml.parser.Parser, "__init__", refuse)
    try:
        data = frontmatter.load_header(f"k: {nested(10_000)}\n")
    except FrontmatterError as error:  # PyYAML 6.0.4 and later: LibYAML's nesting limit
        assert str(error).startswith("invalid YAML frontmatter")
    else:  # PyYAML 6.0.3: no nesting limit
        assert "k" in data


def test_nesting_within_the_limit_parses() -> None:
    value = frontmatter.load_header(f"k: {nested(100)}\n")["k"]
    for _ in range(100):
        assert isinstance(value, list) and len(value) == 1
        value = value[0]
    assert value == 0


@pytest.mark.parametrize(
    "header",
    [
        "a: 1\na: 2\n",
        "outer:\n  x: 1\n  x: 2\n",
        "x:\n  1: a\n  0x1: b\n",
        "a: [unclosed\n",
        "? [a]\n: 1\n",
        "created: 2024-02-30\n",
        "k: !!python/object:builtins.object {}\n",
        "- a\n- b\n",
        "1: one\n",
    ],
)
def test_libyaml_rejects_invalid_header(header: str) -> None:
    with pytest.raises(FrontmatterError):
        frontmatter.load_header(header)


@pytest.mark.contract("CAP-DOCS-document-model#frontmatter-grammar")
def test_parser_mark_uses_document_line_and_column() -> None:
    with pytest.raises(FrontmatterError, match=r"document line 4, column"):
        parse("---\na: 1\nb: [unclosed\n---\n")


@pytest.mark.parametrize("header", ["a:\t1\n", "a: [b?,c]\n", "a: |#\n  b\n", "a: b\n\ufeff"])
def test_libyaml_acceptance_defines_frontmatter_grammar(header: str) -> None:
    assert isinstance(frontmatter.load_header(header), dict)


def test_recursive_aliases_keep_identity() -> None:
    data = frontmatter.load_header("k: &loop [*loop]\n")
    assert data["k"][0] is data["k"]


@pytest.mark.contract("CAP-DOCS-document-model#frontmatter-grammar")
def test_missing_libyaml_is_a_distinct_dependency_error(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delattr(yaml, "CSafeLoader", raising=False)
    assert locate("---\ntitle: plain\n---\n") is not None
    with pytest.raises(YamlBindingUnavailableError) as error:
        frontmatter.load_header("day: 2026-10-22\n")
    assert error.value.code == "YAML_BINDING_UNAVAILABLE"


def test_tabs_inside_quoted_scalars_remain_valid() -> None:
    assert frontmatter.load_header('k: "a\tb"\n') == {"k": "a\tb"}


@pytest.mark.parametrize("character", ["?", "#", "\ufeff"])
def test_guarded_characters_inside_quoted_scalars_remain_valid(character: str) -> None:
    assert frontmatter.load_header(f'k: "a{character}b"\n') == {"k": f"a{character}b"}


@pytest.mark.parametrize(
    ("value", "rendered"),
    [
        ("plain title", "plain title"),
        ("off", "'off'"),
        ("null", "'null'"),
        ("true", "'true'"),
        ("yes", "'yes'"),
        ("2024-01-01", "'2024-01-01'"),
        ("PROP-x: y", "'PROP-x: y'"),
        (" leading", "' leading'"),
        ("trailing ", "'trailing '"),
        ("has # hash", "'has # hash'"),
        ("a#b", "a#b"),
        ('say "hi"', 'say "hi"'),
        ("it's", "it's"),
        ("'quoted'", "'''quoted'''"),
        ("- item", "'- item'"),
        ("line\nbreak", '"line\\nbreak"'),
        ("a\u2028b", '"a\\Lb"'),
        ("한글 제목 é", "한글 제목 é"),
        ("", "''"),
    ],
)
def test_scalar_renders_one_line_that_reads_back(value: str, rendered: str) -> None:
    assert frontmatter.scalar(value) == rendered
    assert "\n" not in rendered
    assert parse(f"---\nk: {rendered}\nl:\n  - {rendered}\n---\n").data == {"k": value, "l": [value]}


@pytest.mark.parametrize(
    ("value", "options", "rendered"),
    [
        ("off", {"quote": '"'}, '"off"'),
        ("Read", {"quote": '"'}, "Read"),
        ("PROP-x: y", {"quote": '"'}, '"PROP-x: y"'),
        ("", {"quote": '"'}, '""'),
        ("Read", {"always_quote": True}, "'Read'"),
        ("Read", {"quote": '"', "always_quote": True}, '"Read"'),
        ('say "hi"', {"quote": '"', "always_quote": True}, '"say \\"hi\\""'),
        ("line\nbreak", {"always_quote": True}, '"line\\nbreak"'),
        ("tab\tand\\", {"quote": '"', "always_quote": True}, '"tab\\tand\\\\"'),
    ],
)
def test_scalar_quote_options(value: str, options: dict, rendered: str) -> None:
    assert frontmatter.scalar(value, **options) == rendered
    assert parse(f"---\nk: {rendered}\nl:\n  - {rendered}\n---\n").data == {"k": value, "l": [value]}


def test_scalar_refuses_another_quote_character() -> None:
    with pytest.raises(ValueError):
        frontmatter.scalar("x", quote="`")  # type: ignore[arg-type]
