"""Small changes to the page output that custom.css needs. The file is the same in raven-docs and gecko-docs."""

from __future__ import annotations

import html
import re

from docutils import nodes
from pygments.formatters import HtmlFormatter
from sphinx.highlighting import PygmentsBridge


def plain_tab_labels(app, docname, source):
    """Remove the emoji in front of the tab labels MATLAB and Python."""
    source[0] = re.sub(r"(\{tab-item\}) (?:Ⓜ️|🐍) ", r"\1 ", source[0])


def mark_long_names(app, doctree):
    """Give inline code with a word of more than 30 characters the class "long", which allows a break inside the word."""
    for code in doctree.findall(nodes.literal):
        if max(map(len, code.astext().split()), default=0) > 30:
            code["classes"].append("long")


class LineFormatter(HtmlFormatter):
    """Put every line of code in a span, so that custom.css can mark a wrapped line.

    A line with columns belongs to a printed table and gets the class "columns",
    which keeps it on one line. The other lines may break after a comma, a
    bracket or an equals sign. Sphinx has no option for the lines of a block, so
    this overrides a private method of Pygments.
    """

    def _format_lines(self, tokensource):
        for is_code, line in super()._format_lines(tokensource):
            if is_code:
                text = html.unescape(re.sub("<[^>]+>", "", line)).strip()
                columns = " columns" if re.search(r"\S( {2,}|\t)\S", text) else ""
                line = re.sub(r"([,(=])(</span>)", r"\1\2<wbr>", line)
                line = f'<span class="line{columns}">{line}</span>'
            yield is_code, line


def setup(app):
    PygmentsBridge.html_formatter = LineFormatter
    app.connect("source-read", plain_tab_labels)
    app.connect("doctree-read", mark_long_names)
    return {"version": "1", "parallel_read_safe": True, "parallel_write_safe": True}
