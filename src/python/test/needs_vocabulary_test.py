"""Unit tests for the shared needs vocabulary merge (HMD_CLI_BARTLEBY_NERD007).

The vocabulary used here is a synthetic one in the same format: the tests are
about how a repository's config merges with *a* vocabulary, so they neither
need nor copy the real one, which only the reqtrace module defines.
"""

import json

import pytest

from hmd_tf_bartleby.needs_vocabulary import (
    VocabularyConflict,
    VocabularyError,
    apply_config,
    load_vocabulary,
    shared_settings,
)

VOCABULARY = {
    "version": 3,
    "types": [
        {"directive": "alpha", "title": "Alpha", "prefix": "A_"},
        {"directive": "beta", "title": "Beta", "prefix": "B_"},
    ],
    "statuses": [
        {"name": "one", "description": "First.", "closing": False},
        {"name": "two", "description": "Second.", "closing": True},
    ],
    "status_aliases": {"uno": "one"},
    "link_types": [{"option": "joins", "outgoing": "joins", "incoming": "joined by"}],
    "required_options": ["id", "status"],
}


@pytest.fixture
def namespace():
    return dict(shared_settings(VOCABULARY))


def test_shared_settings_declare_the_vocabulary():
    settings = shared_settings(VOCABULARY)
    assert settings["needs_types"] == [
        {"directive": "alpha", "title": "Alpha", "prefix": "A_"},
        {"directive": "beta", "title": "Beta", "prefix": "B_"},
    ]
    assert settings["needs_extra_links"] == VOCABULARY["link_types"]
    assert settings["needs_fields"]["status"]["schema"]["enum"] == ["one", "two"]
    assert settings["needs_id_required"] is True
    assert settings["needs_warnings"] == {"need_without_status": "status is None"}
    # needs_statuses is deprecated in sphinx-needs 8: the status enum carries it.
    assert "needs_statuses" not in settings


def test_missing_vocabulary_names_the_path(tmp_path):
    path = tmp_path / "needs_vocabulary.json"
    with pytest.raises(VocabularyError, match=str(path)):
        load_vocabulary(path)
    path.write_text("{not json")
    with pytest.raises(VocabularyError, match=str(path)):
        load_vocabulary(path)
    path.write_text(json.dumps({"version": 1}))
    with pytest.raises(VocabularyError, match=str(path)):
        load_vocabulary(path)
    path.write_text(json.dumps(VOCABULARY))
    assert load_vocabulary(path) == VOCABULARY


def test_a_new_type_is_added_beside_the_shared_ones(namespace):
    notices = apply_config(
        namespace,
        {
            "needs_types": [
                {
                    "directive": "gamma",
                    "title": "Gamma",
                    "prefix": "G_",
                    "color": "#fff",
                }
            ]
        },
        "main",
        VOCABULARY,
    )
    assert [t["directive"] for t in namespace["needs_types"]] == [
        "alpha",
        "beta",
        "gamma",
    ]
    assert notices == []


def test_an_identical_copy_is_accepted_with_a_notice_and_keeps_its_presentation(
    namespace,
):
    notices = apply_config(
        namespace,
        {
            "needs_types": [
                {
                    "directive": "alpha",
                    "title": "Alpha",
                    "prefix": "A_",
                    "color": "#BFD8D2",
                }
            ]
        },
        "main",
        VOCABULARY,
    )
    assert [t["directive"] for t in namespace["needs_types"]] == ["alpha", "beta"]
    assert namespace["needs_types"][0]["color"] == "#BFD8D2"
    assert len(notices) == 1
    assert "root 'main'" in notices[0]
    assert "can be removed" in notices[0]
    assert "needs_types[alpha]" in notices[0]


def test_a_redefinition_names_root_key_and_both_values(namespace):
    with pytest.raises(VocabularyConflict) as caught:
        apply_config(
            namespace,
            {
                "needs_types": [
                    {"directive": "alpha", "title": "Not Alpha", "prefix": "A_"}
                ]
            },
            "main",
            VOCABULARY,
        )
    message = str(caught.value)
    for part in ("root 'main'", "needs_types", "'alpha'", "Not Alpha", "Alpha"):
        assert part in message


def test_link_types_merge_by_option(namespace):
    apply_config(
        namespace,
        {
            "needs_extra_links": [
                {"option": "blocks", "outgoing": "blocks", "incoming": "blocked by"}
            ]
        },
        "main",
        VOCABULARY,
    )
    assert [l["option"] for l in namespace["needs_extra_links"]] == ["joins", "blocks"]
    with pytest.raises(VocabularyConflict, match="joined by"):
        apply_config(
            namespace,
            {
                "needs_extra_links": [
                    {"option": "joins", "outgoing": "joins", "incoming": "attached to"}
                ]
            },
            "main",
            VOCABULARY,
        )


def test_statuses_cannot_be_extended(namespace):
    notices = apply_config(
        namespace,
        {"needs_statuses": [{"name": "two"}, {"name": "one"}]},
        "main",
        VOCABULARY,
    )
    assert "needs_statuses" not in namespace
    assert "needs_statuses" in notices[0]
    with pytest.raises(VocabularyConflict, match="needs_statuses"):
        apply_config(
            namespace,
            {"needs_statuses": [{"name": "one"}, {"name": "three"}]},
            "main",
            VOCABULARY,
        )


def test_fields_and_extra_options_extend(namespace):
    apply_config(
        namespace,
        {"needs_fields": {"owner": {"description": "Who."}}},
        "main",
        VOCABULARY,
    )
    assert set(namespace["needs_fields"]) == {"status", "owner"}
    apply_config(namespace, {"needs_extra_options": ["team"]}, "main", VOCABULARY)
    assert namespace["needs_extra_options"] == ["team"]
    with pytest.raises(VocabularyConflict, match="needs_fields"):
        apply_config(
            namespace,
            {"needs_fields": {"status": {"schema": {"enum": ["one"]}}}},
            "main",
            VOCABULARY,
        )
    with pytest.raises(VocabularyConflict, match="needs_extra_options"):
        apply_config(namespace, {"needs_extra_options": ["status"]}, "main", VOCABULARY)


def test_shared_warnings_and_id_requirement_cannot_be_overridden(namespace):
    apply_config(
        namespace,
        {"needs_warnings": {"untested": "type == 'alpha'"}},
        "main",
        VOCABULARY,
    )
    assert set(namespace["needs_warnings"]) == {"need_without_status", "untested"}
    with pytest.raises(VocabularyConflict, match="need_without_status"):
        apply_config(
            namespace,
            {"needs_warnings": {"need_without_status": "False"}},
            "main",
            VOCABULARY,
        )
    with pytest.raises(VocabularyConflict, match="needs_id_required"):
        apply_config(namespace, {"needs_id_required": False}, "main", VOCABULARY)


def test_other_settings_are_the_repositorys(namespace):
    apply_config(
        namespace,
        {"needs_id_regex": "^X_.*$", "html_theme": "alabaster"},
        "main",
        VOCABULARY,
    )
    assert namespace["needs_id_regex"] == "^X_.*$"
    assert namespace["html_theme"] == "alabaster"
