"""Shared text helpers: character classification."""

import unicodedata


# [SHARED: foreign_letters topic=documents summary="List the letters of a text outside the Latin script"]
# [USE_WHEN: "checking that a document is written in English"]
# [NOT_WHEN: "telling English from another language in Latin script"]
def foreign_letters(text: str) -> list[str]:
    """The distinct letters of ``text`` outside the Latin script, in order of appearance."""
    found: list[str] = []
    for char in text:
        if char.isalpha() and "LATIN" not in unicodedata.name(char, "") and char not in found:
            found.append(char)
    return found
