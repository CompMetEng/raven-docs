"""One page for MATLAB and Python, with one switch in the header. The file is the same in raven-docs and gecko-docs.

* A tab set with the labels MATLAB and Python becomes two named blocks. The page
  shows both blocks, or one of them with the other as a closed line below it.
  Tab sets with other labels stay tabs.
* ``:::{matlab} SENTENCE`` and ``:::{python} SENTENCE`` hold a part of a page that
  exists in one language. The sentence is for the reader of the other language.
* ``:::{difference} SUMMARY`` explains a difference between the languages. It is
  always visible.
* "`name` (Python `name`)" on a guide or installation page is shown as one name
  after a language is chosen.

docs/_static/language-sync.js changes the language, and
docs/_templates/language-switch.html is the switch.
"""

from __future__ import annotations

import re
from pathlib import Path

from docutils import nodes
from sphinx.transforms.post_transforms import SphinxPostTransform
from sphinx.util.docutils import SphinxDirective

NAMES = {"matlab": "MATLAB", "python": "Python"}
# Pages on which a pair of names is shown as one name. The migration pages compare the names.
ONE_NAME = ("index", "guide/", "installation/")
# Applies the stored language before the page is drawn; language-sync.js does the rest.
EARLY = """(function () {
  var asked = (new URLSearchParams(location.search).get("lang") || "").toLowerCase(), stored = null;
  try { stored = localStorage.getItem("docs-language"); } catch (error) { /* storage is blocked */ }
  var language = [asked, stored].filter(function (value) { return /^(both|matlab|python)$/.test(value); })[0];
  document.documentElement.dataset.language = language || "both";
})();"""


class LanguageBlock(nodes.General, nodes.Element):
    """The content for one language: language, and only=True for a part that exists in one language."""


def visit_block(self, node):
    language = node["language"]
    name = NAMES[language]
    opened, closed = (f"{name} only", f"Show the {name} part") if node["only"] else (name, name)
    kind = "only" if node["only"] else "example"
    self.body.append(
        f'<details class="language {language} {kind}" open><summary><span class="when-open">{opened}</span>'
        f'<span class="when-closed">{closed}</span></summary>\n'
    )


def depart_block(self, node):
    self.body.append("</details>\n")


def skip(self, node):
    """Other builders print the content without a name."""


class OneLanguage(SphinxDirective):
    """A part of a page for the language that the directive is named after."""

    required_arguments = 1
    final_argument_whitespace = True
    has_content = True

    def run(self):
        self.assert_has_content()
        text, messages = self.state.inline_text(self.arguments[0], self.lineno)
        name = NAMES[self.name]
        sentence = nodes.paragraph("", "", nodes.strong("", f"{name} only."), nodes.Text(" "), *text)
        block = LanguageBlock(language=self.name, only=True)
        self.set_source_info(block)
        self.state.nested_parse(self.content, self.content_offset, block)
        return [nodes.container("", sentence, classes=["other-language", self.name]), block, *messages]


class Difference(SphinxDirective):
    """A difference between MATLAB and Python, with a summary in the first line."""

    required_arguments = 1
    final_argument_whitespace = True
    has_content = True

    def run(self):
        self.assert_has_content()
        text, messages = self.state.inline_text(self.arguments[0], self.lineno)
        lead = nodes.strong("", "MATLAB and Python differ: ")
        note = nodes.container("", nodes.paragraph("", "", lead, *text), classes=["difference"])
        self.state.nested_parse(self.content, self.content_offset, note)
        return [note, *messages]


def is_component(node, name):
    return isinstance(node, nodes.Element) and node.get("design_component") == name


class ExamplePairs(SphinxPostTransform):
    """Replace the tab sets of MATLAB and Python before sphinx-design turns them into tabs."""

    default_priority = 199
    formats = ("html",)

    def run(self, **kwargs):
        for tabs in list(self.document.findall(lambda node: is_component(node, "tab-set"))):
            items = [item for item in tabs.children if is_component(item, "tab-item")]
            labels = [re.sub(r"^\W+", "", item.children[0].astext()).lower() for item in items]
            if not labels or not set(labels) <= set(NAMES):
                continue
            pair = nodes.container("", classes=["example-pair"])
            for label, item in zip(labels, items, strict=True):
                block = LanguageBlock(language=label, only=False)
                for content in item.children[1:]:
                    block += content.children
                pair += block
            tabs.parent.replace(tabs, pair)


class NamePairs(SphinxPostTransform):
    """Mark "`name` (Python `name`)", so that one of the names can be shown."""

    default_priority = 199
    formats = ("html",)

    @staticmethod
    def is_name(node):
        if isinstance(node, nodes.literal):
            return True
        return isinstance(node, (nodes.reference, nodes.inline)) and len(node.children) == 1 and NamePairs.is_name(node[0])

    def run(self, **kwargs):
        if not self.env.docname.startswith(ONE_NAME):
            return
        for between in list(self.document.findall(nodes.Text)):
            if between.astext() not in (" (Python ", " (Python: ") or between.parent is None:
                continue
            parent = between.parent
            at = next(i for i, node in enumerate(parent.children) if node is between)
            if not 0 < at < len(parent) - 2:
                continue
            matlab, python, after = parent[at - 1], parent[at + 1], parent[at + 2]
            if not (self.is_name(matlab) and self.is_name(python)):
                continue
            if not isinstance(after, nodes.Text) or not after.astext().startswith(")"):
                continue
            parent[at - 1 : at + 3] = [
                nodes.inline("", "", matlab, classes=["paired-name", "matlab"]),
                nodes.inline("", " (Python ", classes=["paired-name", "bracket"]),
                nodes.inline("", "", python, classes=["paired-name", "python"]),
                nodes.inline("", ")", classes=["paired-name", "bracket"]),
                nodes.Text(after.astext()[1:]),
            ]


def read_partners(app):
    """The function pairs of the generated page matlab-vs-python.md: {page: {anchor: (page, anchor)}}."""
    partners = {}
    path = Path(app.srcdir) / "matlab-vs-python.md"
    text = path.read_text(encoding="utf-8") if path.is_file() else ""
    link = r"\((api/{}/\w+)\.md#([\w-]+)\)"
    for page, anchor, other, other_anchor in re.findall(link.format("matlab") + ".*?" + link.format("python"), text):
        here, there = (page, anchor.replace("_", "-")), (other, other_anchor.replace("_", "-"))
        partners.setdefault(here[0], {}).setdefault(here[1], there)
        partners.setdefault(there[0], {}).setdefault(there[1], here)
    return partners


def partner_page(app, pagename, partners):
    """The page with the same content for the other language."""
    if pagename in app.config.language_partners:
        return app.config.language_partners[pagename]
    pages = [page for page, _ in partners.get(pagename, {}).values()]
    if pages:
        return max(sorted(set(pages)), key=pages.count)
    return "api/python/index" if pagename.startswith("api/matlab/") else "api/matlab/index"


def tabs_name_both(body):
    """Whether the tabs of a page, such as "MATLAB (Add-Ons)" and "Python (pip)", name both languages."""
    labels = " ".join(re.findall(r'class="sd-tab-label"[^>]*>([^<]*)', body))
    return all(name in labels for name in NAMES.values())


def page_context(app, pagename, templatename, context, doctree):
    """Tell language-switch.html which switch the page needs."""
    body = context.get("body") or ""
    settings = {"kind": "none"}
    one = [name for start, name in app.config.language_pages.items() if pagename.startswith(start)]
    if one:
        settings = {"kind": "one", "language": one[0]}
        both = app.config.language_guides.get(pagename)
        if both:
            settings["guide"] = context["pathto"](both)
            settings["title"] = app.env.titles[both].astext()
    elif pagename.startswith(("api/matlab/", "api/python/")) or pagename in app.config.language_partners:
        if not hasattr(app, "language_functions"):
            app.language_functions = read_partners(app)
        functions = app.language_functions
        language = "python" if "python" in pagename else "matlab"
        other = "matlab" if language == "python" else "python"
        settings = {
            "kind": "pages",
            "language": language,
            "pages": {language: "#", other: context["pathto"](partner_page(app, pagename, functions))},
            "functions": {
                anchor: context["pathto"](page) + "#" + target
                for anchor, (page, target) in functions.get(pagename, {}).items()
            },
        }
    elif 'class="language ' in body or "paired-name" in body or tabs_name_both(body):
        settings = {"kind": "examples"}
    context["language_switch"] = settings


def setup(app):
    app.add_config_value("language_pages", {}, "html")
    app.add_config_value("language_guides", {}, "html")
    app.add_config_value("language_partners", {}, "html")
    app.add_node(
        LanguageBlock,
        html=(visit_block, depart_block),
        **{builder: (skip, skip) for builder in ("latex", "text", "man", "texinfo")},
    )
    app.add_directive("matlab", OneLanguage)
    app.add_directive("python", OneLanguage)
    app.add_directive("difference", Difference)
    app.add_post_transform(ExamplePairs)
    app.add_post_transform(NamePairs)
    app.connect("html-page-context", page_context)
    app.add_js_file(None, body=EARLY, priority=1)
    return {"version": "1", "parallel_read_safe": True, "parallel_write_safe": True}
