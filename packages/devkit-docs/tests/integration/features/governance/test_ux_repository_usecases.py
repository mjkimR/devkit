"""Use cases parse into numbered steps and keyed extensions with the screens each step cites (AC-08)."""

from __future__ import annotations

from pathlib import Path

from devkit_docs.features.documents import DocumentIndex, Kind
from devkit_docs.features.governance.services.ux import use_case

ROOT = next(parent for parent in Path(__file__).resolve().parents if (parent / "docs/usecases").is_dir())

USECASE = "docs/usecases/account/UC-sign-in.md"
LIST = "UX-account-list"
FORM = "UX-sign-in-form"


def _ux(identifier: str) -> str:
    return (
        f"---\nid: {identifier}\ntitle: {identifier}\nsummary: A screen.\narea: account\nelement: page\n"
        f"status: draft\nusecases:\n  - UC-sign-in\n---\n# [{identifier}] {identifier}\n"
    )


SIGN_IN = f"""---
id: UC-sign-in
title: Sign in
summary: A person signs in.
area: account
status: active
---
# [UC-sign-in] Sign in

## 2. Main Success Scenario

1. The person opens the account list (`{LIST}`).
2. The person chooses an account and the form opens
   (`{LIST}`, `{FORM}`).
3. The service checks the password. Off screen: the check runs on the server.
4. The person sees the signed-in list (`{FORM}`, `{LIST}`).

## 3. Extensions

- **1a.** No account exists: the list says so (`{LIST}`).
- **2a.** The form fails to load: the error names the account and
  resumes at step 1 (`{FORM}`).
- **2b.** The person cancels and resumes at the same step (`{LIST}`).
- **\\*a.** The session expires: the person signs in again (`{FORM}`).
"""


def _fixture(tmp_path: Path) -> DocumentIndex:
    files = {
        USECASE: SIGN_IN,
        f"docs/ux/account/{LIST}.md": _ux(LIST),
        f"docs/ux/account/{FORM}.md": _ux(FORM),
    }
    for path, text in files.items():
        target = tmp_path / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
    return DocumentIndex.load(tmp_path)


def test_steps_and_extension_keys_carry_the_screens_their_lines_cite(tmp_path: Path) -> None:
    index = _fixture(tmp_path)
    document = next(d for d in index.documents if d.path == USECASE)
    parsed = use_case(index, document, SIGN_IN)
    assert {step.key: step.screens for step in parsed.steps} == {
        "1": (LIST,),
        "2": (LIST, FORM),
        "3": (),
        "4": (FORM, LIST),
        "1a": (LIST,),
        "2a": (FORM,),
        "2b": (LIST,),
        "*a": (FORM,),
    }
    assert [step.key for step in parsed.main] == ["1", "2", "3", "4"]
    assert [step.key for step in parsed.steps if step.extension] == ["1a", "2a", "2b", "*a"]
    assert {step.key: step.resumes for step in parsed.steps if step.extension} == {
        "1a": None,
        "2a": "1",
        "2b": "2",
        "*a": None,
    }


def test_every_use_case_of_this_repository_parses() -> None:
    index = DocumentIndex.load(ROOT)
    usecases = [d for d in index.documents if d.kind is Kind.USECASE and d.path.startswith("docs/usecases/")]
    assert len(usecases) >= 10
    for document in usecases:
        parsed = use_case(index, document, (ROOT / document.path).read_text(encoding="utf-8"))
        keys = [step.key for step in parsed.main]
        assert keys == [str(n) for n in range(1, len(keys) + 1)] and keys, document.path
        assert any(step.extension for step in parsed.steps), document.path
