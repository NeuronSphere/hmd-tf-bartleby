# Configuration file for the Sphinx documentation builder.
#
# This file only contains a selection of the most common options. For a full
# list see the documentation:
# https://www.sphinx-doc.org/en/master/usage/configuration.html

# -- Path setup --------------------------------------------------------------

# If extensions (or modules to document with autodoc) are in another directory,
# add these directories to sys.path here. If the directory is relative to the
# documentation root, use os.path.abspath to make it absolute, like shown here.
#
import os
import sys
import json
from pathlib import Path
from urllib.parse import unquote
import datetime
from importlib import import_module
import inspect
import ast
import requests
import shutil

sys.path.insert(0, os.path.abspath("../packages"))

# -- Transform Context -------------------------------------------------------

transform_instance_context = json.loads(os.environ.get("TRANSFORM_INSTANCE_CONTEXT"))
print(transform_instance_context)

# -- Project information -----------------------------------------------------
company_name_acronym = os.environ.get("HMD_DOC_COMPANY_NAME", "HMD Labs")
repo_name = os.environ.get("HMD_DOC_REPO_NAME")
repo_version = os.environ.get("HMD_DOC_REPO_VERSION")
if len(repo_name.split(",")) == 1:
    project = "{}".format(repo_name)
    release = repo_version
else:
    project = f"{repo_name}"
    release = f"{os.environ.get('HMD_CUSTOMER_CODE', 'HMD')}-{os.environ.get('HMD_DID', 'aaa')}"

project = os.environ.get("DOCUMENT_TITLE", project)
# The footer reads "© Copyright <copyright>." Callers need the whole line, not
# just the company inside a fixed format: a repository documenting someone else's
# product needs their notice, and some need no year at all. HMD_DOC_COPYRIGHT
# replaces the line outright; HMD_DOC_COMPANY_NAME still fills the default.
copyright = os.environ.get("HMD_DOC_COPYRIGHT") or "{}, {}".format(
    datetime.date.today().year, company_name_acronym
)
author = os.environ.get("HMD_DOC_AUTHOR") or "{}".format(company_name_acronym)

# -- General configuration ---------------------------------------------------

root_doc = transform_instance_context.get("root_doc", "index")

# Add any Sphinx extension module names here, as strings. They can be
# extensions coming with Sphinx (named 'sphinx.ext.*') or your custom
# ones.
# TODO: add option to extend this list, along with requirements.txt
extensions = [
    "sphinx_revealjs",
    "sphinx_copybutton",
    "sphinxcontrib.plantuml",
    "sphinxcontrib.confluencebuilder",
    "sphinxcontrib.datatemplates",
    "sphinx.ext.autodoc",
    "sphinx.ext.autosummary",
    "nbsphinx",
    "myst_parser",
    "sphinx_needs",
    # NERD036: `.. ns-architecture:: <view>` draws a view the deployment
    # service renders; see hmd_tf_bartleby/ns_architecture.py.
    "hmd_tf_bartleby.ns_architecture",
]

# -- sphinx-needs ------------------------------------------------------------

# needs.json is the machine-readable copy of whatever requirements, specs and
# tests the documentation declares, and sphinx-needs writes it only when asked.
# A repository that has gone to the trouble of declaring them has the data in
# hand at the end of every build, so exporting it costs nothing, while leaving
# it switched off costs a second build with different settings to anything that
# wants to trace, publish or check them. It lands in the builder's output
# directory, beside the rendered document.
#
# A repository that does not want it sets "needs_build_json": false in its
# manifest config, which is applied after this file runs and wins.
needs_build_json = True

# The needs vocabulary -- need types, statuses, link types and the options
# every need carries -- is shared by every repository and owned by the reqtrace
# module in hmd-cli-bartleby (NERD007). The image writes it beside this file at
# build time, from `reqtrace -vocabulary` of the release it pins; it is
# generated and never edited by hand. A missing or unreadable file stops the
# build: an empty vocabulary would render every repository's needs wrongly
# without saying so.
from hmd_tf_bartleby.needs_vocabulary import (  # noqa: E402
    VOCABULARY_FILE,
    apply_config as _apply_needs_config,
    load_vocabulary as _load_needs_vocabulary,
    shared_settings as _shared_needs_settings,
)

_needs_vocabulary_path = Path(__file__).resolve().parent / VOCABULARY_FILE
_needs_vocabulary = _load_needs_vocabulary(_needs_vocabulary_path)
globals().update(_shared_needs_settings(_needs_vocabulary))

source_suffix = {
    ".rst": "restructuredtext",
    ".txt": "markdown",
    ".md": "markdown",
}

autodoc_default_options = {
    "members": True,
    "undoc-members": True,
    "private-members": False,
    "imported-members": False,
    "show_inheritance": False,
    "exclude-members": "__init__",
    "member-order": "bysource",
}

# autodoc check for signatures within source code
autodoc_docstring_signature = True

autosummary_generate = True

nbsphinx_requirejs_path = (
    "https://cdnjs.cloudflare.com/ajax/libs/require.js/2.3.6/require.min.js"
)


# docstring processing
def extra_processing(app, what, name, obj, options, lines):
    repo = name.split(".")[0]
    mod_name = repo.replace("-", "_")
    module = import_module(f"{mod_name}.{mod_name}")
    if hasattr(module, "setup"):
        setup = getattr(module, "setup")
    else:
        return lines
    custom_ops = dict(
        [
            [x.name, x]
            for x in ast.walk(ast.parse(inspect.getsource(setup)))
            if type(x).__name__ == "FunctionDef"
        ]
    )
    for op in custom_ops:
        decs = custom_ops[op].decorator_list
        decs_dict = {}
        for dec in decs:
            kws = dec.keywords
            kw_dict = {}
            for kw in kws:
                if kw.arg == "rest_path":
                    kw_dict.update({f"**{kw.arg}**": ast.parse(kw.value).value})
                elif kw.arg == "rest_methods":
                    try:
                        kw_dict.update(
                            {f"**{kw.arg}**": ast.parse(kw.value).elts[0].value}
                        )
                    except Exception as e:
                        pass
                elif kw.arg == "args":
                    try:
                        kw_dict.update(
                            {
                                f"**{kw.arg}**": {
                                    ast.parse(kw.value)
                                    .keys[0]
                                    .value: ast.parse(kw.value)
                                    .values[0]
                                    .value
                                }
                            }
                        )
                    except Exception as e:
                        pass
            decs_dict.update({op: kw_dict})
        if op == method_name and len(decs_dict.get(op, {})) > 0:
            decorator = decs_dict[op]
            new_line = ""
            for key, value in decorator.items():
                new_line += f"{key}: *{value}*  "
            lines.insert(0, new_line)
            lines.insert(1, "")
    return lines


# signature processing - used to identify which methods are being processed for the docstring processing (method_name)
def signature_processing(app, what, name, obj, options, signature, return_annotation):
    global method_name
    method_name = name.split(".")[len(name.split(".")) - 1]


# identify members to skip in the autosummary - used for microservices to ensure only the service ops are included
def skip_members(app, what, name, obj, skip, options):
    if name == "__init__":
        return True
    if what == "method":
        class_name = obj.__qualname__.split(".")[0]
        if class_name != "object":
            mod = obj.__module__
            if mod:
                repo = mod.split(".")[0].replace("_", "-")
                print(repo)
                if repo == repo_name:
                    mod_name = repo.replace("-", "_")
                    module = import_module(f"{mod_name}.{mod_name}")
                    if hasattr(module, "setup"):
                        setup = getattr(module, "setup")
                    else:
                        return None
                    custom_ops = dict(
                        [
                            [x.name, x]
                            for x in ast.walk(ast.parse(inspect.getsource(setup)))
                            if type(x).__name__ == "FunctionDef"
                        ]
                    )
                    svc_ops = []
                    for op in custom_ops:
                        decs = custom_ops[op].decorator_list
                        for dec in decs:
                            kws = dec.keywords
                            if len(kws) == 3:
                                svc_ops.append(op)
                    if name not in svc_ops:
                        return True


def _write_needs_vocabulary(app):
    # The vocabulary this build used goes beside needs.json, so whatever reads
    # needs.json (reqtrace -verify) can refuse needs rendered with another one.
    outdir = Path(app.outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(_needs_vocabulary_path, outdir / VOCABULARY_FILE)


def setup(app):
    app.connect("builder-inited", _write_needs_vocabulary)
    if not _disable_default_styles:
        app.add_css_file("styles.css")
    app.connect("autodoc-process-docstring", extra_processing)
    app.connect("autodoc-process-signature", signature_processing)
    app.connect("autodoc-skip-member", skip_members)


# Add any paths that contain templates here, relative to this directory.
templates_path = ["_templates"]

# List of patterns, relative to source directory, that match files and
# directories to ignore when looking for source files.
# This pattern also affects html_static_path and html_extra_path.
# _static holds assets, not documents. The font licence in there is a .txt that
# MyST happily parses as a document, which put two warnings in every build every
# consumer has ever run.
exclude_patterns = ["_static/**"]

# path to jar file used for generating puml diagrams
plantuml = "java -jar /usr/local/bin/plantuml.jar"

# -- Options for HTML output -------------------------------------------------

# The theme to use for HTML and HTML Help pages.  See the documentation for
# a list of builtin themes.
#
# html_theme = "alabaster"

# Add any paths that contain custom static files (such as style sheets) here,
# relative to this directory. They are copied after the builtin static files,
# so a file named "default.css" will overwrite the builtin "default.css".
html_static_path = ["_static"]
# html_logo = f"./{html_static_path[0]}/Neuron_Sphere_Symbol_Color2.png"

default_logo = os.environ.get(
    "DEFAULT_LOGO", f"./{html_static_path[0]}/NeuronSphereSwoosh.jpg"
)


# A documentation build should not be able to hang on a logo. requests without a
# timeout blocks indefinitely, and it did: a suite run stalled for 61 minutes on
# an unresponsive host before failing. The timeout is (connect, read).
#
# The download also went straight into the destination file, so a failure left a
# zero-byte image behind that the build would then use as the logo. It is
# written beside it and moved into place only once it has arrived whole.
LOGO_TIMEOUT = (5, 30)


def _download_logo(url, setting):
    """Fetch a logo into the static directory and return its filename."""
    filename = unquote(url).split("?")[0].split("/")[-1]
    destination = Path(f"./{html_static_path[0]}/{filename}")
    partial = destination.with_suffix(destination.suffix + ".partial")

    try:
        resp = requests.get(url, stream=True, timeout=LOGO_TIMEOUT)
    except requests.RequestException as exc:
        raise Exception(
            f"Cannot download {setting} {url}: {exc}. "
            "Point it at a file in the repository to build without network access."
        ) from exc

    if not resp.ok:
        raise Exception(f"Cannot download {setting} {url}: HTTP {resp.status_code}")

    try:
        with partial.open("wb") as handler:
            for chunk in resp.iter_content(1024):
                if not chunk:
                    break
                handler.write(chunk)
        partial.replace(destination)
    finally:
        partial.unlink(missing_ok=True)

    return filename


# In case empty string is passed
if not default_logo:
    default_logo = f"./{html_static_path[0]}/NeuronSphereSwoosh.jpg"

# These were the same variable, with the PDF value assigned second — so
# HTML_DEFAULT_LOGO did nothing and the HTML sidebar logo was whatever
# PDF_DEFAULT_LOGO said. They are separate settings and are now read separately.
default_html_logo = os.environ.get("HTML_DEFAULT_LOGO") or default_logo

if default_html_logo.startswith("http"):
    default_html_logo = _download_logo(default_html_logo, "HTML logo")
else:
    default_html_logo = default_html_logo.removeprefix(f"./{html_static_path[0]}")

html_theme_options = {
    "logo": default_html_logo,
    "logo_name": True,
    "page_width": "1100px",
    "sidebar_width": "270px",
    "sidebar_header": "#180075",
    "sidebar_link": "#180075",
    "narrow_sidebar_bg": "#180075",
    "narrow_sidebar_link": "#3DBCD8",
    "link": "#180075",
    "link_hover": "#A70B52",
    "show_powered_by": False,
    "head_font_family": "Source Sans Pro Bold",
    "font_family": "Source Sans Pro",
    "caption_font_family": "Source Sans Pro Italic",
    # 'pre_bg': '#3DBCD8',
    # 'note_bg': '#FFE4E1',
    "note_border": "#A70B52",
}

# -- Options for LaTeX output -------------------------------------------------

# The theme to use for LaTeX pages.  See the documentation for
# a list of builtin themes.
#
latex_theme = "howto"

# other elements used in latex pdf generation
latex_elements = {
    "extraclassoptions": "openany,oneside",
    "figure_align": "H",
    "preamble": r"\usepackage{enumitem}\setlistdepth{99}\usepackage{charter}\usepackage[defaultsans]{lato}\usepackage{inconsolata}\setlength{\fboxsep}{6pt}",
    "makeindex": r"\usepackage[columns=1]{idxlayout}\makeindex",
    "sphinxsetup": r"VerbatimColor={RGB}{235,236,240}, verbatimwithframe=false, noteBorderColor={RGB}{167,11,82}, InnerLinkColor={RGB}{24,0,117}, TitleColor={RGB}{24,0,117}, vmargin={0.75in,0.75in}",
}

print(os.environ.get("CONFIDENTIALITY_STATEMENT", None))
if os.environ.get("CONFIDENTIALITY_STATEMENT", None) is not None:
    latex_elements["atendofbody"] = (
        r"\vspace*{\fill}\textit{"
        + os.environ.get("CONFIDENTIALITY_STATEMENT")
        + r"}\pagebreak"
    )


latex_logo = os.environ.get("PDF_DEFAULT_LOGO", default_logo)

if latex_logo.startswith("http"):
    latex_logo = f"./{html_static_path[0]}/{_download_logo(latex_logo, 'PDF_DEFAULT_LOGO')}"

# set document naming
doc_name = os.environ.get("DOCUMENT_TITLE", f"{repo_name}-{repo_version}")
if not os.environ.get("NO_TIMESTAMP_TITLE"):
    doc_name = doc_name + datetime.datetime.now().strftime("%Y-%m-%d_%H_%M_%S")
latex_documents = [("index", f"{doc_name}.tex", project, author, "manual")]

# -- Options for RevealJS output -------------------------------------------------

revealjs_js_files = []
revealjs_css_files = []
revealjs_static_path = ["_static"]
revealjs_script_conf = '{"controls": true}'

# Apply global style overrides (from $HMD_HOME/bartleby/styles/<shell>/conf_overrides.json)
_global_conf_overrides_raw = os.environ.get("BARTLEBY_GLOBAL_CONF_OVERRIDES", "{}")
_global_conf_overrides = json.loads(_global_conf_overrides_raw)
for _notice in _apply_needs_config(
    globals(), _global_conf_overrides, "global conf_overrides", _needs_vocabulary
):
    print(_notice)

# Apply per-repo config overrides (from manifest.json) — these win over global.
# The needs vocabulary is the exception: a repository may add to it, never
# redefine it, and a redefinition stops the build (NERD007).
extra_config = transform_instance_context.get("config", {})
_root_name = transform_instance_context.get("name") or root_doc
for _notice in _apply_needs_config(globals(), extra_config, _root_name, _needs_vocabulary):
    print(_notice)

# Sphinx and the theme have separate logo mechanisms, and both were live: this
# file always set html_theme_options["logo"], which alabaster renders in its
# sidebar, while a repository setting html_logo got Sphinx's own sidebar logo
# block as well. The result was two logos stacked — the repository's above the
# NeuronSphere default, with nothing turning the default off.
#
# A repository that sets html_logo means it, so the theme's logo steps aside.
_repo_logo = globals().get("html_logo")
_theme_options = globals().get("html_theme_options")
if _repo_logo and isinstance(_theme_options, dict) and _theme_options.get("logo"):
    _theme_options.pop("logo", None)
    print(f"html_logo is set to {_repo_logo}; dropping the theme's default logo")

# Support disable_default_styles flag from either level
_disable_default_styles = globals().get("disable_default_styles", False)
