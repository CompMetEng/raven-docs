"""List the pages of a section by group, on a page outside that section.

The home page has a link to every page of the guide::

    ```{task-list} guide/index
    ```

The groups are the captions of the toctrees on the named page, so the list and
the sidebar have the same groups, in the same order.
"""

from __future__ import annotations

from docutils import nodes
from sphinx import addnodes
from sphinx.util import logging
from sphinx.util.docutils import SphinxDirective
from sphinx.util.nodes import make_refnode

logger = logging.getLogger(__name__)


class task_list(nodes.General, nodes.Element):
    """The place of the list until the titles of all pages are known."""


class TaskList(SphinxDirective):
    required_arguments = 1

    def run(self):
        node = task_list(source_page=self.arguments[0])
        self.set_source_info(node)
        return [node]


def fill(app, doctree, docname):
    """Replace every ``task_list`` by one list per toctree of its page."""
    env = app.env
    for node in list(doctree.findall(task_list)):
        page = node["source_page"]
        box = nodes.container(classes=["task-list"])
        trees = env.get_doctree(page).findall(addnodes.toctree) if page in env.found_docs else ()
        for tree in trees:
            items = nodes.bullet_list()
            for title, ref in tree["entries"]:
                if ref not in env.titles:
                    continue
                label = [nodes.Text(title)] if title else [c.deepcopy() for c in env.titles[ref].children]
                link = make_refnode(app.builder, docname, ref, None, label)
                items += nodes.list_item("", nodes.paragraph("", "", link))
            heading = nodes.paragraph("", tree.get("caption") or "", classes=["task-group"])
            box += nodes.container("", heading, items)
        if not box.children:
            logger.warning("task-list: %r is not a page with a toctree", page, location=node)
        node.replace_self(box)


def setup(app):
    app.add_node(task_list)
    app.add_directive("task-list", TaskList)
    app.connect("doctree-resolved", fill)
    return {"version": "1", "parallel_read_safe": True, "parallel_write_safe": True}
