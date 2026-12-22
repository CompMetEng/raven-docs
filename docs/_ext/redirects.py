"""Keep the address of a page that was merged into another page.

conf.py maps the name of the former page to the name of the page that has its
content now, for example::

    redirects = {"guide/cobrapy": "guide/executed-examples#cobrapy"}

The build writes a small HTML file at the former address. It opens the new page
and keeps a link for a browser that does not follow the redirect.
"""

from __future__ import annotations

import os
from html import escape
from pathlib import Path

from sphinx.errors import ExtensionError

PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Page moved</title>
<meta name="robots" content="noindex">
<link rel="canonical" href="{url}">
<meta http-equiv="refresh" content="0; url={url}">
</head>
<body><p>This page is now at <a href="{url}">{name}</a>.</p></body>
</html>
"""


def write_redirects(app, exception):
    """Write one file per entry of ``redirects`` after an HTML build."""
    if exception or app.builder.format != "html":
        return
    for old, target in app.config.redirects.items():
        name, _, anchor = target.partition("#")
        if name not in app.env.found_docs:
            raise ExtensionError(f"redirects: the page {name!r} of {old!r} does not exist")
        if old in app.env.found_docs:
            raise ExtensionError(f"redirects: {old!r} is a page of the site")
        file = Path(app.outdir) / f"{old}.html"
        url = os.path.relpath(Path(app.outdir) / f"{name}.html", file.parent).replace(os.sep, "/")
        if anchor:
            url += f"#{anchor}"
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(PAGE.format(url=escape(url), name=escape(name)), encoding="utf-8")


def setup(app):
    app.add_config_value("redirects", {}, "html", dict)
    app.connect("build-finished", write_redirects)
    return {"version": "1", "parallel_read_safe": True, "parallel_write_safe": True}
