"""The shared needs vocabulary in the Sphinx configuration (HMD_CLI_BARTLEBY_NERD007).

The vocabulary -- need types, statuses, status aliases, link types and the
options every need carries -- is owned by the ``reqtrace`` module in
``hmd-cli-bartleby``. The image writes it to ``needs_vocabulary.json`` beside
``conf.py`` at build time, from ``reqtrace -vocabulary`` of the release it pins,
so nothing here lists a single value of it.

``conf.py`` sets the sphinx-needs settings from it (``shared_settings``) before
any repository config is applied, then applies each config with
``apply_config``, which extends the vocabulary and never redefines it:

* an entry the vocabulary does not hold is added;
* an entry that repeats a shared one is accepted, and named in a notice as one
  that can be removed;
* an entry that redefines a shared one stops the build with an error naming
  the root, the key, the repository's value and the shared value.

Presentation (colour, style) is not vocabulary and stays the repository's.
"""

import json
from pathlib import Path

VOCABULARY_FILE = "needs_vocabulary.json"

# Every key a vocabulary file must carry, with its JSON type.
_VOCABULARY_KEYS = {
    "version": int,
    "types": list,
    "statuses": list,
    "status_aliases": dict,
    "link_types": list,
    "required_options": list,
}

# The fields of a type and of a link type that are vocabulary. Anything else
# on an entry (color, style, ...) is presentation.
_TYPE_FIELDS = ("title", "prefix")
_LINK_FIELDS = ("outgoing", "incoming")


class VocabularyError(Exception):
    """The vocabulary file is missing, unreadable or malformed."""


class VocabularyConflict(Exception):
    """A config redefines part of the shared vocabulary."""


def load_vocabulary(path):
    """Read and check the vocabulary file. Never falls back to an empty one."""
    path = Path(path)
    try:
        vocabulary = json.loads(path.read_text())
    except OSError as exc:
        raise VocabularyError(
            f"Cannot read the shared needs vocabulary {path}: {exc}. The "
            "hmd-tf-bartleby image writes it at build time from "
            "`reqtrace -vocabulary`; rebuild the image."
        ) from exc
    except ValueError as exc:
        raise VocabularyError(
            f"The shared needs vocabulary {path} is not JSON: {exc}"
        ) from exc

    if not isinstance(vocabulary, dict):
        raise VocabularyError(f"The shared needs vocabulary {path} is not an object")
    for key, kind in _VOCABULARY_KEYS.items():
        if not isinstance(vocabulary.get(key), kind):
            raise VocabularyError(
                f"The shared needs vocabulary {path} has no {kind.__name__} {key!r}"
            )
    return vocabulary


def _status_names(vocabulary):
    return [status["name"] for status in vocabulary["statuses"]]


def shared_settings(vocabulary):
    """The sphinx-needs settings the vocabulary defines.

    Statuses are declared as the allowed values of the core ``status`` field,
    which is how sphinx-needs 8 declares them; its ``needs_statuses`` is
    deprecated and warns on every build. A status outside the list then gets
    the sphinx-needs schema warning, naming the need and the status, and the
    build still succeeds.
    """
    required = vocabulary["required_options"]
    return {
        "needs_types": [
            {"directive": t["directive"], **{f: t[f] for f in _TYPE_FIELDS}}
            for t in vocabulary["types"]
        ],
        "needs_extra_links": [dict(link) for link in vocabulary["link_types"]],
        "needs_fields": {
            "status": {"schema": {"enum": _status_names(vocabulary)}},
        },
        "needs_id_required": "id" in required,
        "needs_warnings": {
            f"need_without_{option}": f"{option} is None"
            for option in required
            if option != "id"
        },
    }


def _conflict(root, setting, key, field, theirs, ours):
    return VocabularyConflict(
        f"bartleby root {root!r}: {setting} entry {key!r} sets {field} {theirs!r}, "
        f"but the shared needs vocabulary has {ours!r}. Remove the entry to use "
        f"the shared one; a repository may add to the vocabulary, never redefine it."
    )


def _merge_keyed(
    namespace, setting, entries, key_field, shared, vocab_fields, root, removable
):
    """Merge a list of dict entries into namespace[setting] by key_field.

    shared maps each key the vocabulary holds to its shared entry.
    """
    if not isinstance(entries, list):
        raise VocabularyConflict(f"bartleby root {root!r}: {setting} must be a list")
    merged = namespace.setdefault(setting, [])
    for entry in entries:
        if not isinstance(entry, dict) or not entry.get(key_field):
            raise VocabularyConflict(
                f"bartleby root {root!r}: {setting} entry {entry!r} has no {key_field!r}"
            )
        key = entry[key_field]
        if key in shared:
            for field in vocab_fields:
                if entry.get(field) != shared[key].get(field):
                    raise _conflict(
                        root,
                        setting,
                        key,
                        field,
                        entry.get(field),
                        shared[key].get(field),
                    )
            removable.append(f"{setting}[{key}]")
        # A shared entry repeated, or the repository's own: either way the
        # repository's presentation (colour, style) applies.
        existing = next((e for e in merged if e.get(key_field) == key), None)
        if existing is None:
            merged.append(dict(entry))
        else:
            existing.update(entry)


def _option_name(entry):
    if isinstance(entry, str):
        return entry
    if isinstance(entry, dict):
        return entry.get("name")
    return None


def apply_config(namespace, config, root, vocabulary):
    """Apply one config to the Sphinx namespace, extending the vocabulary.

    namespace must already hold shared_settings(vocabulary). Returns the
    notices to print: at most one, naming the entries that repeat the shared
    vocabulary and can be removed. Raises VocabularyConflict on a
    redefinition.
    """
    shared = shared_settings(vocabulary)
    required = set(vocabulary["required_options"])
    statuses = _status_names(vocabulary)
    removable = []

    for setting, value in config.items():
        if setting == "needs_types":
            shared_types = {t["directive"]: t for t in shared[setting]}
            _merge_keyed(
                namespace,
                setting,
                value,
                "directive",
                shared_types,
                _TYPE_FIELDS,
                root,
                removable,
            )
        elif setting == "needs_extra_links":
            shared_links = {link["option"]: link for link in shared[setting]}
            _merge_keyed(
                namespace,
                setting,
                value,
                "option",
                shared_links,
                _LINK_FIELDS,
                root,
                removable,
            )
        elif setting == "needs_statuses":
            names = [_option_name(s) for s in value]
            if sorted(map(str, names)) != sorted(statuses):
                raise _conflict(root, setting, "(list)", "statuses", names, statuses)
            # Repeating the shared list is accepted. The status field's allowed
            # values already declare it, so it is not set again.
            removable.append(setting)
        elif setting == "needs_fields":
            fields = namespace.setdefault(setting, {})
            for name, definition in value.items():
                if name in shared[setting]:
                    ours = shared[setting][name]["schema"]["enum"]
                    theirs = ((definition or {}).get("schema") or {}).get("enum")
                    if theirs is None or sorted(theirs) != sorted(ours):
                        raise _conflict(
                            root, setting, name, "allowed values", theirs, ours
                        )
                    fields[name] = {**definition, **shared[setting][name]}
                    removable.append(f"{setting}[{name}]")
                elif name in required:
                    raise _conflict(
                        root, setting, name, "definition", definition, "a core option"
                    )
                else:
                    fields[name] = definition
        elif setting == "needs_extra_options":
            options = namespace.setdefault(setting, [])
            for entry in value:
                name = _option_name(entry)
                if name in required:
                    raise _conflict(
                        root, setting, name, "definition", entry, "a core option"
                    )
                if name not in [_option_name(o) for o in options]:
                    options.append(entry)
        elif setting == "needs_warnings":
            warnings = namespace.setdefault(setting, {})
            for name, rule in value.items():
                if name in shared[setting]:
                    if rule != shared[setting][name]:
                        raise _conflict(
                            root, setting, name, "filter", rule, shared[setting][name]
                        )
                    removable.append(f"{setting}[{name}]")
                else:
                    warnings[name] = rule
        elif setting == "needs_id_required":
            if value != shared[setting]:
                raise _conflict(root, setting, setting, "value", value, shared[setting])
            removable.append(setting)
        else:
            namespace[setting] = value

    if not removable:
        return []
    return [
        f"bartleby root {root!r}: these needs_* entries repeat the shared needs "
        f"vocabulary and can be removed from the manifest: {', '.join(removable)}"
    ]
