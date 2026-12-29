"""Source edits must invalidate the affected interpretation, even off a known route."""

import pytest
from spec_support.context_sources import CUES, cases, check_links, check_spans, discover, inventory


def test_complete_guidance_and_case_inventory() -> None:
    documents = discover()
    check_spans(documents)
    check_links(documents)
    assert CUES.keys() <= documents.keys()
    domain = cases()
    required = domain["s"] | domain["a"]
    for prefix in ("contract/", "development/"):
        # A generic identity check cannot cover a newly added case.
        covered = {
            key
            for name, (scope, _) in inventory().items()
            if name.startswith(prefix) and scope not in {"sdd", "adaptive", "static", "all"}
            for key in scope.split()
        }
        assert covered == required, prefix


def test_unlisted_file_and_unclassified_passage() -> None:
    documents = discover()
    with pytest.raises(AssertionError, match=r"unclassified.*extra.md"):
        check_spans({**documents, "development/context/extra.md": "Read this first"})
    key = "development/skills/spec/references/branches.md"
    with pytest.raises(AssertionError, match=r"branches.md: unclassified passage"):
        check_spans({**documents, key: documents[key] + "\nAlways load the study guide."})


def test_changed_obligation_with_delivery_fixed() -> None:
    documents = discover()
    key = "contract/CAP-DLV-adaptive-development"
    changed = documents[key].replace("before defining success", "after defining success")
    with pytest.raises(AssertionError, match=r"CAP-DLV-adaptive-development: .*Outcome.*Expected.tla"):
        check_spans({**documents, key: changed})


def test_harmless_reflow() -> None:
    documents = discover()
    key = "development/context/adaptive-dev.md"
    check_spans({**documents, key: documents[key].replace("before defining success", "before\ndefining success")})
