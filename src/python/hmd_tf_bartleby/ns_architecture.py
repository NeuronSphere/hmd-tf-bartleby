"""The ``ns-architecture`` directive (NERD036 SPEC008, hmd-cli-neuronsphere).

A documentation repository refers to an architecture view saved in the
NeuronSphere deployment service, by name, and every build fetches the view's
rendering from the deployment API, so the published document is as current as
the build that made it::

    .. ns-architecture:: c0007-device-librarian
       :output: architecture.puml
       :include: components.rst

The primary PlantUML output (or ``:output:``) is drawn through the existing
``uml`` directive; ``:include:`` inlines an RST output. A caption records the
view, template version, model digest and render time.

Every successful fetch is written to the cache directory -- in a Bartleby
transform, ``.ns-architecture-cache/`` beside the source documents in the
repository -- and an unreachable API falls back to it with a warning. With no
cache the build fails, unless ``ns_architecture_offline = "warn"``.

Configuration, environment first:

* ``HMD_DEPLOYMENT_API_URL`` / ``ns_architecture_api_url``: the deployment
  service base, e.g. ``http://host.docker.internal:8080/hmd_ms_deployment``
  locally;
* ``HMD_DEPLOYMENT_API_TOKEN``: an optional bearer token;
* ``NS_ARCHITECTURE_CACHE_DIR`` / ``ns_architecture_cache_dir``: where the cache
  lives, by default ``.ns-architecture-cache`` under the source directory.
"""

import json
import os
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Dict, Optional

from docutils import nodes
from docutils.parsers.rst import directives
from docutils.statemachine import StringList
from sphinx.errors import ExtensionError
from sphinx.util import logging
from sphinx.util.docutils import SphinxDirective
from sphinx.util.nodes import nested_parse_with_titles

logger = logging.getLogger(__name__)

TIMEOUT_SECONDS = 30


class ArchitectureFetchError(Exception):
    pass


def _cache_dir(app) -> Path:
    configured = (
        os.environ.get("NS_ARCHITECTURE_CACHE_DIR")
        or app.config.ns_architecture_cache_dir
    )
    if configured:
        return Path(configured)
    return Path(app.srcdir) / ".ns-architecture-cache"


def _cache_file(app, view: str) -> Path:
    return _cache_dir(app) / view / "response.json"


def fetch_rendering(api_url: str, view: str, token: Optional[str]) -> Dict:
    url = f"{api_url.rstrip('/')}/apiop/render_architecture_view/{urllib.parse.quote(view, safe='')}"
    request = urllib.request.Request(url, headers={"Accept": "application/json"})
    if token:
        request.add_header("Authorization", f"Bearer {token}")
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
            body = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        raise ArchitectureFetchError(
            f"{url} answered {e.code}: {e.read()[:300]!r}"
        ) from e
    except (urllib.error.URLError, OSError, ValueError) as e:
        raise ArchitectureFetchError(f"{url} could not be fetched: {e}") from e
    if not isinstance(body, dict) or not isinstance(body.get("outputs"), dict):
        raise ArchitectureFetchError(f"{url} returned no outputs: {str(body)[:300]}")
    return body


def load_rendering(app, view: str) -> Dict:
    """The view's rendering: fetched and cached, or the cached copy."""
    api_url = (
        os.environ.get("HMD_DEPLOYMENT_API_URL") or app.config.ns_architecture_api_url
    )
    token = os.environ.get("HMD_DEPLOYMENT_API_TOKEN") or None
    cache = _cache_file(app, view)
    problem = "no deployment API is configured (set HMD_DEPLOYMENT_API_URL)"
    if api_url:
        try:
            rendering = fetch_rendering(api_url, view, token)
            try:
                cache.parent.mkdir(parents=True, exist_ok=True)
                cache.write_text(json.dumps(rendering, indent=2, sort_keys=True))
            except OSError as e:
                logger.warning(
                    f"ns-architecture: could not cache {view} at {cache}: {e}"
                )
            return rendering
        except ArchitectureFetchError as e:
            problem = str(e)
    if cache.exists():
        logger.warning(
            f"ns-architecture: {view}: {problem}; using the cached rendering from {cache}"
        )
        return json.loads(cache.read_text())
    raise ArchitectureFetchError(
        f"{view}: {problem}, and there is no cached rendering at {cache}"
    )


def _primary_output(rendering: Dict) -> Optional[str]:
    outputs = rendering.get("outputs", {})
    pumls = sorted(p for p in outputs if p.endswith((".puml", ".plantuml", ".pu")))
    return pumls[0] if pumls else None


class ArchitectureDirective(SphinxDirective):
    required_arguments = 1
    has_content = False
    option_spec = {
        "output": directives.unchanged,
        "include": directives.unchanged,
        "caption": directives.unchanged,
    }

    def run(self):
        view = self.arguments[0]
        try:
            rendering = load_rendering(self.env.app, view)
        except ArchitectureFetchError as e:
            message = f"ns-architecture: {e}"
            if self.config.ns_architecture_offline == "warn":
                logger.warning(message, location=self.get_location())
                return [nodes.warning("", nodes.paragraph(text=message))]
            # A document that silently lacks its diagram is worse than no
            # document, so this stops the build rather than reporting.
            raise ExtensionError(message)

        outputs = rendering.get("outputs", {})
        output = self.options.get("output") or _primary_output(rendering)
        if output not in outputs:
            raise self.error(
                f"ns-architecture: {view} has no output {output!r}; it has {sorted(outputs)}"
            )

        caption = self.options.get("caption") or (
            f"{rendering.get('title') or view} -- view {view}, "
            f"{rendering.get('template_name')} {rendering.get('template_version')}, "
            f"model {str(rendering.get('model_digest', ''))[:12]}, "
            f"rendered {rendering.get('rendered_at')}"
        )
        lines = [".. uml::", f"   :caption: {caption}", ""]
        lines += [f"   {line}" for line in outputs[output].splitlines()]
        include = self.options.get("include")
        if include:
            if include not in outputs:
                raise self.error(f"ns-architecture: {view} has no output {include!r}")
            lines += [""] + outputs[include].splitlines()

        # The included output may carry its own section titles.
        container = nodes.container(classes=["ns-architecture"])
        nested_parse_with_titles(
            self.state, StringList(lines, source=f"ns-architecture:{view}"), container
        )
        return [container]


def setup(app):
    app.add_config_value("ns_architecture_api_url", "", "env")
    app.add_config_value("ns_architecture_cache_dir", "", "env")
    app.add_config_value("ns_architecture_offline", "error", "env")
    app.add_directive("ns-architecture", ArchitectureDirective)
    return {"version": "0.1", "parallel_read_safe": True, "parallel_write_safe": True}
