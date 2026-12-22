"""One page for MATLAB and Python, with one switch in the header. The file is the same in raven-docs and gecko-docs.

* A tab set with the labels MATLAB and Python becomes two named blocks. The page
  shows both blocks, or one of them with the other as a closed line below it.
  Tab sets with other labels stay tabs.
* ``:::{matlab} SENTENCE`` and ``:::{python} SENTENCE`` hold a part of a page that
  exists in one language. The sentence is for the reader of the other language.
* ``:::{difference} SUMMARY`` explains a difference between the languages. It is
  always visible.
* "`name` (Python `name`)" and "`name` / `name`" on a guide or installation page
  are shown as one name after a language is chosen. The same applies to the lists
  "`a`, `b` and `c` (Python `a`, `b` and `c`)".
* A longer note "(Python: ...)" or "(MATLAB: ...)" on these pages is hidden after
  the other language is chosen. A note that names both languages stays.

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
ONE_NAME = ("index", "guide/", "installation/", "parameter-tuning/", "gecko3-upgrade-project", "gecko4-")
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
    """Mark the two names of a pair and the notes for one language, so that one of the names can be shown."""

    default_priority = 199
    formats = ("html",)

    @staticmethod
    def is_name(node):
        if isinstance(node, nodes.literal):
            return True
        return isinstance(node, (nodes.reference, nodes.inline)) and len(node.children) == 1 and NamePairs.is_name(node[0])

    @staticmethod
    def is_pair(matlab, python):
        """Whether "`matlab` / `python`" is one name in two languages, and not two names of one language."""
        if not (matlab != matlab.lower() and re.fullmatch(r"[a-z]\w*|[A-Z]+", matlab) and re.fullmatch(r"\w+", python)):
            return False
        return "_" in python or python[0].isupper() or matlab.lower() == python

    def run(self, **kwargs):
        if not self.env.docname.startswith(ONE_NAME):
            return
        self.brackets()
        self.lists()
        self.slashes()
        for parent in list(self.document.findall(nodes.TextElement)):
            if not isinstance(parent, (nodes.literal, nodes.FixedTextElement)):
                self.notes(parent)

    def lists(self):
        """Mark "`a`, `b` and `c` (Python `a`, `b` and `c`)", with the same number of names in both lists."""
        joins = (", ", " and ", " or ", ", and ", ", or ")
        for between in list(self.document.findall(nodes.Text)):
            if between.astext() not in (" (Python ", " (Python: ") or between.parent is None:
                continue
            parent = between.parent
            at = next(i for i, node in enumerate(parent.children) if node is between)
            end = at + 1
            while end + 2 < len(parent) and self.is_name(parent[end]) and parent[end + 1].astext() in joins:
                end += 2
            count = (end - at + 1) // 2
            start = at - 2 * count + 1
            if count < 2 or start < 0 or end + 1 >= len(parent) or not self.is_name(parent[end]):
                continue
            after = parent[end + 1]
            if not isinstance(after, nodes.Text) or not after.astext().startswith(")"):
                continue
            matlab, python = parent[start:at], parent[at + 1 : end + 1]
            if not all(self.is_name(node) for node in matlab[::2]) or any(node.astext() not in joins for node in matlab[1::2]):
                continue
            parent[start : end + 2] = [
                nodes.inline("", "", *matlab, classes=["paired-name", "matlab"]),
                nodes.inline("", " (Python ", classes=["paired-name", "bracket"]),
                nodes.inline("", "", *python, classes=["paired-name", "python"]),
                nodes.inline("", ")", classes=["paired-name", "bracket"]),
                nodes.Text(after.astext()[1:]),
            ]

    def slashes(self):
        for between in list(self.document.findall(nodes.Text)):
            if between.astext() != " / " or between.parent is None:
                continue
            parent = between.parent
            at = next(i for i, node in enumerate(parent.children) if node is between)
            if not 0 < at < len(parent) - 1:
                continue
            matlab, python = parent[at - 1], parent[at + 1]
            if not (self.is_name(matlab) and self.is_name(python) and self.is_pair(matlab.astext(), python.astext())):
                continue
            parent[at - 1 : at + 2] = [
                nodes.inline("", "", matlab, classes=["paired-name", "matlab"]),
                nodes.inline("", " / ", classes=["paired-name", "bracket"]),
                nodes.inline("", "", python, classes=["paired-name", "python"]),
            ]

    @staticmethod
    def notes(parent):
        at = 0
        while at < len(parent):
            start = re.search(r" \((?:(Python)(?:: | ?$)|(MATLAB): )", parent[at]) if isinstance(parent[at], nodes.Text) else None
            if not start:
                at += 1
                continue
            language = (start[1] or start[2]).lower()
            other = NAMES["python" if language == "matlab" else "matlab"]
            text, inside, depth = parent[at].astext(), [], 0
            before, rest, end = text[: start.start()], text[start.start() :], at
            while True:
                closing = None
                for match in re.finditer(r"[()]", rest):
                    depth += 1 if match[0] == "(" else -1
                    if depth == 0:
                        closing = match.end()
                        break
                if closing is not None:
                    inside.append(nodes.Text(rest[:closing]))
                    break
                inside.append(nodes.Text(rest))
                end += 1
                while end < len(parent) and not isinstance(parent[end], nodes.Text):
                    inside.append(parent[end])
                    end += 1
                if end >= len(parent):
                    break
                rest = parent[end].astext()
            if closing is None or other in "".join(node.astext() for node in inside):
                at += 1
                continue
            new = [nodes.Text(before)] if before else []
            new.append(nodes.inline("", "", *inside, classes=["aside-note", language]))
            position = at + len(new)
            if rest[closing:]:
                new.append(nodes.Text(rest[closing:]))
            parent[at : end + 1] = new
            at = position

    def brackets(self):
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
    """The function pairs of the generated page find-a-function.md: {page: {anchor: (page, anchor)}}."""
    partners = {}
    path = Path(app.srcdir) / "find-a-function.md"
    text = path.read_text(encoding="utf-8") if path.is_file() else ""
    link = r"\((api/{}/\w+)\.md#([\w-]+)\)"
    # A row of the pairs starts with the MATLAB function; a row of a former name does not.
    row = r"^\| \[[^\]]*\]" + link.format("matlab") + r" \| \[[^\]]*\]" + link.format("python")
    for page, anchor, other, other_anchor in re.findall(row, text, re.M):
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
