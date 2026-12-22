"""API reference generator.

Runs from ``docs/conf.py`` (Sphinx's ``setup()`` hook), before Sphinx reads
the source tree. It extracts the full help text of every function from the
MATLAB and Python submodules (the collection layer is shared with
``api_index.py``) and writes static pages: no live directive, no package
install, no MATLAB runtime. Names, paths and categories come from
``project.yml``.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import yaml

from function_links import SourceLinks, functions_tables, guide_links  # noqa: E402
from project import COBRAPY_URL, FINDER_PAGE  # noqa: E402

from api_index import (  # noqa: E402
    MATLAB,
    MATLAB_CATEGORIES,
    PROJECT,
    PY_PACKAGE_TITLES,
    PYPKG,
    cell,
    collect_matlab_all,
    is_deprecated_alias,
    is_documented_matlab_object,
    matlab_help_block,
    matlab_summary_and_body,
    module_dotted,
    norm,
    slug,
)

import ast
import re
import textwrap
from collections import Counter


# --------------------------------------------------------------------------- #
# Full-text collection (api_index.py's matlab_summary / py_summary keep only
# the first line; these keep everything).                                    #
# --------------------------------------------------------------------------- #
def matlab_help(path: Path, fname: str) -> tuple[str, str, str]:
    """(signature, summary, rest of the help text) for one MATLAB function."""
    signature, _lines = matlab_help_block(path)
    summary, body = matlab_summary_and_body(path, fname)
    return signature, summary, "\n".join(body)


def py_help(node: ast.AST) -> tuple[str, str]:
    """(summary, rest of the docstring) for one Python function/class node."""
    doc = ast.get_docstring(node) or ""
    lines = doc.strip().splitlines()
    if not lines:
        return "", ""
    summary = ""
    rest_start = 0
    for idx, line in enumerate(lines):
        if line.strip():
            summary = line.strip()
            rest_start = idx + 1
            break
    rest = "\n".join(lines[rest_start:]).strip()
    return summary, rest


def collect_matlab_full() -> dict[str, list[dict]]:
    cats: dict[str, list[dict]] = {}
    for folder, _title in MATLAB_CATEGORIES:
        funcs: dict[str, dict] = {}
        base = MATLAB / folder
        if not base.is_dir():
            continue
        for m in base.rglob("*.m"):
            if m.stem == "Contents" or not is_documented_matlab_object(m):
                continue
            signature, summary, body = matlab_help(m, m.stem)
            funcs.setdefault(
                m.stem,
                {"name": m.stem, "signature": signature, "summary": summary, "body": body, "path": m},
            )
        cats[folder] = [funcs[n] for n in sorted(funcs, key=str.lower)]
    return cats


def collect_python_full() -> list[dict]:
    objects: list[dict] = []
    if not PYPKG.is_dir():
        return objects
    for py in PYPKG.rglob("*.py"):
        try:
            tree = ast.parse(py.read_text(encoding="utf-8"))
        except (SyntaxError, OSError):
            continue
        dotted = module_dotted(py)
        rel = py.relative_to(PYPKG)
        package = rel.parts[0] if len(rel.parts) > 1 else "_toplevel"
        for node in tree.body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                if node.name.startswith("_"):
                    continue
                ident = f"{dotted}.{node.name}" if dotted else node.name
                summary, rest = py_help(node)
                if is_deprecated_alias(summary):
                    continue
                sig = ""
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    sig = f"({ast.unparse(node.args)})" if hasattr(ast, "unparse") else ""
                objects.append(
                    {
                        "name": node.name,
                        "ident": ident,
                        "package": package,
                        "summary": summary,
                        "body": rest,
                        "signature": sig,
                        "kind": "class" if isinstance(node, ast.ClassDef) else "function",
                        "path": py,
                        "line": node.lineno,
                    }
                )
    return objects


# --------------------------------------------------------------------------- #
# Help-text rendering                                                         #
# --------------------------------------------------------------------------- #
# The MATLAB % help blocks and the structured Python docstrings both use
# numpydoc section headers ("Parameters" over a dashed underline), so one
# parser serves both. Parameter sections become definition lists, Examples a
# code block, and anything else passes through as prose. Help text without any
# section header is kept as the author laid it out: in a text block for MATLAB,
# whose help is written for the command window, and as prose for Python.
PARAM_SECTIONS = {
    "Parameters", "Name-Value Arguments", "Other Parameters", "Returns",
    "Yields", "Raises", "Attributes",
}
_SECTION_HEADER = re.compile(r"^([A-Z][A-Za-z -]+)\n(-{3,})$", re.M)
_RST_ROLE = re.compile(r":(?:py:)?(?:func|class|meth|attr|mod|data|obj|exc):`~?([^`]+)`")


# A placeholder such as <id> or <name> in help text reads as an HTML tag and
# vanishes from the page. A URL in angle brackets (it has a colon) is an
# autolink and stays.
_PLACEHOLDER = re.compile(r"(?<!\\)<([A-Za-z_][\w .,-]*)>")
_CODE_SPAN = re.compile(r"(`+)(?:.|\n)*?\1")


def escape_placeholders(text: str) -> str:
    """Escape <name>-like placeholders outside code spans."""
    out, pos = [], 0
    for m in _CODE_SPAN.finditer(text):
        out.append(_PLACEHOLDER.sub(r"\\<\1>", text[pos:m.start()]))
        out.append(m.group(0))
        pos = m.end()
    out.append(_PLACEHOLDER.sub(r"\\<\1>", text[pos:]))
    return "".join(out)


def myst_inline(text: str) -> str:
    """RST roles and double-backtick literals as MyST code spans; placeholders escaped."""
    text = _RST_ROLE.sub(lambda m: f"`{m.group(1)}`", text)
    text = re.sub(r"``([^`]+)``", r"`\1`", text)
    return escape_placeholders(text)


def split_sections(doc: str) -> list[tuple[str | None, str]]:
    parts: list[tuple[str | None, str]] = []
    pos, title = 0, None
    for m in _SECTION_HEADER.finditer(doc):
        if len(m.group(2)) < len(m.group(1).strip()) - 1:
            continue  # a dashed line too short to underline this title
        parts.append((title, doc[pos:m.start()]))
        title, pos = m.group(1).strip(), m.end()
    parts.append((title, doc[pos:]))
    return parts


def param_entries(body: str) -> list[tuple[str, str, str]]:
    entries: list[list] = []
    for line in body.strip("\n").splitlines():
        if line and not line[0].isspace():
            name, _, typ = line.partition(" : ")
            entries.append([name.strip(), typ.strip(), []])
        elif entries:
            entries[-1][2].append(line)
    return [(n, t, textwrap.dedent("\n".join(d)).strip()) for n, t, d in entries]


# A list of names after "See also:" on one line, as in help text without section headers.
_SEE_ALSO_LINE = re.compile(r"^[ \t]*See also:[ \t]*([A-Za-z_][\w.]*(?:,[ \t]*[A-Za-z_][\w.]*)*)\.?[ \t]*(?:\n|\Z)", re.M | re.I)


def render_see_also(body: str, link) -> list[str]:
    """The names of a "See also" section as links; ``link(name)`` is the markdown link of a function, or None.

    An entry is a list of names, with or without " : description" and further
    indented lines. A name that the reference does not document stays without a link.
    """
    entries: list[list[str]] = []
    for line in body.strip("\n").splitlines():
        if line.strip() and (not line[0].isspace() or not entries):
            names, _, text = line.partition(" : ")
            entries.append([names, text.strip()])
        elif entries:
            entries[-1][1] = f"{entries[-1][1]} {line.strip()}".strip()
    rows = []
    for names, text in entries:
        found = [n.strip().strip("`.").rsplit(".", 1)[-1] for n in _RST_ROLE.sub(r"\1", names).split(",") if n.strip()]
        linked = ", ".join(link(n) or f"`{n}`" for n in found)
        rows.append(f"{linked}: {myst_inline(text)}" if text else linked)
    if any(text for _names, text in entries):
        return [*(f"- {row}" for row in rows), ""]
    return [", ".join(rows), ""]


def render_help(doc: str, lang: str, link=lambda name: None) -> list[str]:
    """Markdown lines for a help text's body (everything after the summary)."""
    doc = textwrap.dedent(doc).strip("\n")
    named = ", ".join(m.group(1) for m in _SEE_ALSO_LINE.finditer(doc))
    if named:
        rest = render_help(_SEE_ALSO_LINE.sub("", doc), lang, link)
        return [*rest, ":::{rubric} See also", ":::", "", *render_see_also(named, link)]
    if not doc.strip():
        return []
    sections = split_sections(doc)
    if all(title is None for title, _ in sections):
        if lang == "matlab":
            return ["```text", doc, "```", ""]
        return [myst_inline(doc), ""]
    out: list[str] = []
    for title, body in sections:
        body = textwrap.dedent(body).strip("\n")
        if title is None:
            if body.strip():
                out += [myst_inline(body), ""]
            continue
        out += [f":::{{rubric}} {title}", ":::", ""]
        if title in PARAM_SECTIONS:
            for name, typ, desc in param_entries(body):
                term = f"`{name}`" + (f" : *{escape_placeholders(typ)}*" if typ else "")
                lines = myst_inline(desc).splitlines() or [""]
                out += [term, f": {lines[0]}"] + [f"  {line}" if line else "" for line in lines[1:]] + [""]
        elif title == "Examples":
            fence = "pycon" if ">>>" in body else lang
            out += [f"```{fence}", body, "```", ""]
        elif title.lower() == "see also":
            out += render_see_also(body, link)
        else:
            out += [myst_inline(body), ""]
    return out


# --------------------------------------------------------------------------- #
# Page rendering                                                              #
# --------------------------------------------------------------------------- #
def render_links(links: list[tuple[str, str]]) -> list[str]:
    """The definition list below the summary of an entry: (term, markdown text) pairs."""
    out = [":::{container} entry-links", ""]
    for term, text in links:
        out += [term, f": {text}", ""]
    return out + [":::", ""]


def render_matlab_page(title: str, folder: str, funcs: list[dict], link=lambda name: None) -> str:
    out = [f"# {title}", "", f"MATLAB functions in `{PROJECT.matlab_rel}/{folder}` of the {PROJECT.matlab_name} toolbox.", "",
           "## Functions", "", "| Function | Summary |", "|---|---|"]
    for f in funcs:
        out.append(f"| [`{f['name']}`](#{slug(f['name'])}) | {cell(myst_inline(f['summary']))} |")
    out += ["", "## Reference", ""]
    for f in funcs:
        # A cross-document markdown link with a #fragment resolves against
        # the target page's auto-generated heading anchor, so this heading
        # must auto-slug to exactly `slug(name)` -- true here since it is a
        # bare MATLAB identifier, nothing an explicit target would improve.
        out += [f"### {f['name']}", ""]
        if f["signature"]:
            out += ["```matlab", f["signature"], "```", ""]
        if f["summary"]:
            out += [myst_inline(f["summary"]), ""]
        out += render_links(f["links"])
        out += render_help(f["body"], "matlab", link)
    return "\n".join(out) + "\n"


def render_python_page(title: str, dotted: str, objs: list[dict], link=lambda name: None) -> str:
    out = [f"# {title} (Python)", "", f"`{PROJECT.python_name}` objects in `{dotted}`.", "",
           "## Functions", "", "| Function | Summary |", "|---|---|"]
    for o in objs:
        out.append(f"| [`{o['name']}`](#{slug(o['name'])}) | {cell(myst_inline(o['summary']))} |")
    out += ["", "## Reference", ""]
    for o in objs:
        # The heading is the bare name, not name+signature: a cross-document
        # markdown link with a #fragment resolves against the target page's
        # auto-generated heading anchor, not an explicit MyST target, so a
        # heading has to auto-slug to exactly `slug(name)` to be linkable at
        # all. The signature goes on its own line underneath instead.
        out += [f"### {o['name']}", ""]
        if o["signature"]:
            out += [f"`{o['name']}{o['signature']}`", ""]
        if o["summary"]:
            out += [myst_inline(o["summary"]), ""]
        out += render_links(o["links"])
        out += render_help(o["body"], "python", link)
    return "\n".join(out) + "\n"


def render_group_index(title: str, intro: str, links: list[tuple[str, str]]) -> str:
    stems = [href.rsplit(".", 1)[0] for _title, href in links]
    out = [f"# {title}", "", intro, "",
           "```{toctree}", ":hidden:"]
    out += stems
    out += ["```", ""]
    for link_title, href in links:
        out.append(f"- [{link_title}]({href})")
    return "\n".join(out) + "\n"


# --------------------------------------------------------------------------- #
# Pairs of functions, and the names of an earlier version                     #
# --------------------------------------------------------------------------- #
SCRIPTS = Path(__file__).resolve().parent
COBRAPY_BADGE = f"{{bdg-link-secondary}}`cobrapy <{COBRAPY_URL}>`"
CHANGES = {
    "removed": "Removed",
    "renamed": "Renamed",
    "merged": "Merged",
    "wrapper": "Renamed, and the former name still works",
}


def stop(file: str, problems: list[str]) -> None:
    if problems:
        listed = "\n  - ".join(problems)
        raise SystemExit(f"gen_api_pages: scripts/{file} is out of date:\n  - {listed}")


_CALLED_THROUGH = re.compile(r"(\w+)(?: \((.+)\))?")


def read_pairs(matlab_all: dict[str, str], python_objs: list[dict]) -> dict:
    """The curated pairs, with ``pairs``: {MATLAB name: Python object}, checked against the sources."""
    curated = yaml.safe_load((SCRIPTS / "curated_pairs.yml").read_text(encoding="utf-8"))
    by_name = {obj["name"]: obj for obj in python_objs}
    by_norm: dict[str, dict] = {}
    for obj in python_objs:
        by_norm.setdefault(norm(obj["name"]), obj)

    M, P = PROJECT.matlab_name, PROJECT.python_name
    problems: list[str] = []
    for m_name, p_name in curated["aliases"].items():
        if m_name not in matlab_all:
            problems.append(f"aliases: {M} function '{m_name}' is not on the tracked branch")
        if p_name not in by_name:
            problems.append(f"aliases: {P} function '{p_name}' (for {m_name}) does not exist")
    for section in ("cobrapy", "not_ported"):
        for m_name in curated[section]:
            if m_name not in matlab_all:
                problems.append(f"{section}: {M} function '{m_name}' is not on the tracked branch")
    # A note states how the result of a paired function differs from its counterpart.
    curated["notes"] = curated.get("notes") or {}
    paired = {n for n in matlab_all if norm(n) in by_norm} | set(curated["aliases"]) | set(curated["cobrapy"])
    problems += [f"notes: '{n}' has no row in the table of paired functions" for n in curated["notes"] if n not in paired]
    # A function that another one runs, as a method or as a step: {name: (function to call, its option)}.
    curated["called_through"], given = {}, curated.get("called_through") or {}
    for name, text in given.items():
        form = _CALLED_THROUGH.fullmatch(text.strip())
        caller, option = form.groups() if form else (text, None)
        known = matlab_all if name in matlab_all else by_name
        problems += [f"called_through: function '{n}' does not exist" for n in (name, caller) if n not in known]
        curated["called_through"][name] = (caller, option)
    stop("curated_pairs.yml", problems)

    curated["pairs"] = {n: by_norm[norm(n)] for n in matlab_all if norm(n) in by_norm}
    for m_name, p_name in curated["aliases"].items():
        curated["pairs"].setdefault(m_name, by_name[p_name])
    return curated


def read_former_names(documented: dict[str, str]) -> dict | None:
    """The names of an earlier version of the MATLAB toolbox from ``former_names.yml``, a file that a site can leave out."""
    path = SCRIPTS / "former_names.yml"
    if not path.is_file():
        return None
    former = yaml.safe_load(path.read_text(encoding="utf-8"))
    present = set(collect_matlab_all()) | {m.stem for m in PROJECT.matlab_root.glob("*.m")}
    problems, seen = [], set()
    for entry in former["names"]:
        for name in entry["former"]:
            if name in seen:
                problems.append(f"'{name}' is listed twice")
            seen.add(name)
            if name in documented:
                problems.append(f"'{name}' is a function of the tracked branch")
            if (name in present) != (entry["change"] == "wrapper"):
                state = "exists" if name in present else "does not exist"
                problems.append(f"'{name}' has the change '{entry['change']}' and {state} on the tracked branch")
        problems += [f"'{name}' (now of {entry['former'][0]}) does not exist" for name in entry.get("now", []) if name not in present]
        if entry["change"] not in CHANGES:
            problems.append(f"'{entry['change']}' is not one of {', '.join(CHANGES)}")
    stop("former_names.yml", problems)
    return former


def matlab_link(name: str, folder: str, up: str = "") -> str:
    return f"[`{name}`]({up}api/matlab/{folder}.md#{slug(name)})"


def python_link(obj: dict, up: str = "") -> str:
    return f"[`{obj['name']}`]({up}api/python/{obj['package']}.md#{slug(obj['name'])})"


def counterpart(name: str, curated: dict, up: str = "") -> str:
    """The Python counterparts of a MATLAB function as markdown, or an empty text."""
    found = [python_link(curated["pairs"][name], up)] if name in curated["pairs"] else []
    if name in curated["cobrapy"]:
        found.append(f"`{curated['cobrapy'][name]}` {COBRAPY_BADGE}")
    return ", ".join(found)


def called_through(name: str, curated: dict, link) -> str:
    """The function that runs ``name``, with its option, as markdown, or an empty text."""
    if name not in curated["called_through"]:
        return ""
    caller, option = curated["called_through"][name]
    return link(caller) + (f" (`{option}`)" if option else "")


def add_entry_links(docs_root: Path, matlab: dict[str, list[dict]], python_objs: list[dict], curated: dict) -> None:
    """Set ``links`` of every function: its counterpart, the guide pages that use it and its source file."""
    up = "../../"
    folders = {f["name"]: folder for folder, funcs in matlab.items() for f in funcs}
    guides = guide_links(docs_root, set(folders), {obj["name"] for obj in python_objs})
    notes = curated["notes"]
    matlab_source, python_source = SourceLinks(PROJECT.matlab_root), SourceLinks(PROJECT.python_root)

    def guide(language: str, name: str) -> list[tuple[str, str]]:
        pages = guides[language].get(name)
        return [("Guide", ", ".join(f"[{title}]({up}{page})" for title, page in pages))] if pages else []

    stop("curated_pairs.yml", [
        f"called_through: '{name}' is in the table of functions of {page}, which lists the functions that a reader calls"
        for page, names in functions_tables(docs_root).items() for name in sorted(names & set(curated["called_through"]))
    ])
    defined = Counter(obj["name"] for obj in python_objs)
    first = {obj["name"]: obj for obj in reversed(python_objs)}
    partners: dict[int, list[str]] = {}
    for m_name, obj in curated["pairs"].items():
        partners.setdefault(id(obj), []).append(m_name)

    for folder, funcs in matlab.items():
        for f in funcs:
            name = f["name"]
            other = counterpart(name, curated, up)
            if other and name in notes:
                other += f". **Difference:** {cell(notes[name])}"
            elif name in curated["not_ported"]:
                other = f"None. {cell(curated['not_ported'][name])}"
            through = called_through(name, curated, lambda n: matlab_link(n, folders[n], up))
            f["links"] = [("Use", through)] if through else []
            f["links"] += [("Python", other)] if other else []
            f["links"] += [*guide("matlab", name), ("Source", matlab_source.link(f["path"]))]
    for obj in python_objs:
        names = sorted(partners.get(id(obj), []), key=str.lower)
        text = ", ".join(matlab_link(n, folders[n], up) for n in names)
        for n in names:
            if n in notes:
                text += f". **Difference:** {cell(notes[n])}"
        # A name that two modules define cannot be told apart on the guide pages.
        through = called_through(obj["name"], curated, lambda n: python_link(first[n], up)) if obj["name"] not in folders else ""
        obj["links"] = [("Use", through)] if through else []
        obj["links"] += [("MATLAB", text)] if text else []
        if defined[obj["name"]] == 1:
            obj["links"] += guide("python", obj["name"])
        obj["links"].append(("Source", python_source.link(obj["path"], obj["line"])))


def render_finder(matlab: dict[str, list[dict]], python_objs: list[dict], curated: dict) -> str:
    """The page with every function name of both toolboxes, of cobrapy where it covers a function, and of an earlier version."""
    M, P = PROJECT.matlab_name, PROJECT.python_name
    folders = {f["name"]: folder for folder, funcs in matlab.items() for f in funcs}
    summaries = {f["name"]: f["summary"] for funcs in matlab.values() for f in funcs}
    names = sorted(folders, key=str.lower)
    former = read_former_names(folders)

    paired = [n for n in names if counterpart(n, curated)]
    alone = [n for n in names if n not in paired]
    n_cobrapy = sum(n not in curated["pairs"] for n in paired)
    counterparts = {id(obj) for obj in curated["pairs"].values()}
    python_alone = sorted((o for o in python_objs if id(o) not in counterparts), key=lambda o: (o["name"].lower(), o["package"]))

    covered = f" or in cobrapy, marked {COBRAPY_BADGE}" if PROJECT.cobrapy else ""
    counted = f" The counterpart of {n_cobrapy} of them is a function or class of cobrapy." if PROJECT.cobrapy else ""
    earlier = f", and the names of {former['version']} that changed" if former else ""
    lines = [
        "# Find a function", "",
        f"The functions of {M} (MATLAB) and {P} (Python), with the counterpart in the other language{covered}{earlier}. "
        "The tables are generated from the source of both toolboxes.",
        "", "## In MATLAB and Python", "",
        f"{len(paired)} functions of {M} have a counterpart in Python.{counted}",
        "", "| MATLAB | Python | Summary |", "|---|---|---|",
    ]

    def through(name: str, link) -> str:
        text = called_through(name, curated, link)
        return f" **Use** {cell(text)}." if text else ""

    first = {obj["name"]: obj for obj in reversed(python_objs)}
    for name in paired:
        text = summaries[name] or (curated["pairs"][name]["summary"] if name in curated["pairs"] else "")
        note = f" **Difference:** {cell(curated['notes'][name])}" if name in curated["notes"] else ""
        note = through(name, lambda n: matlab_link(n, folders[n])) + note
        lines.append(f"| {matlab_link(name, folders[name])} | {counterpart(name, curated)} | {cell(myst_inline(text))}{note} |")

    if alone:
        lines += ["", "## In MATLAB only", "", "| MATLAB | Summary | In Python |", "|---|---|---|"]
        for name in alone:
            reason = curated["not_ported"].get(name, "No counterpart is recorded.")
            lines.append(f"| {matlab_link(name, folders[name])} | {cell(myst_inline(summaries[name]))}{through(name, lambda n: matlab_link(n, folders[n]))} | {cell(reason)} |")

    if python_alone:
        lines += ["", "## In Python only", "", f"No counterpart in MATLAB is recorded for these functions and classes of {P}.",
                  "", "| Python | Summary |", "|---|---|"]
        for obj in python_alone:
            note = through(obj["name"], lambda n: python_link(first[n])) if obj["name"] not in folders else ""
            lines.append(f"| {python_link(obj)} | {cell(myst_inline(obj['summary']))}{note} |")

    if former:
        lines += ["", f"## Names of {former['version']}", "", cell(former["text"]), "",
                  f"| {former['version']} | {former['current']} | Python | Change |", "|---|---|---|---|"]
        rows = [(name, entry) for entry in former["names"] for name in entry["former"]]
        for name, entry in sorted(rows, key=lambda row: row[0].lower()):
            now = entry.get("now", [])
            here = ", ".join(matlab_link(n, folders[n]) if n in folders else f"`{n}`" for n in now)
            there = [counterpart(n, curated) for n in now]
            if entry.get("cobrapy"):
                there.append(f"`{entry['cobrapy']}` {COBRAPY_BADGE}")
            note = f" {cell(entry['note'])}" if entry.get("note") else ""
            change = CHANGES[entry["change"]]
            lines.append(f"| `{name}` | {here} | {', '.join(dict.fromkeys(t for t in there if t))} | {change}.{note} |")
    return "\n".join(lines) + "\n"


def generate(docs_root: Path) -> None:
    api_dir = docs_root / "api"
    (api_dir / "matlab").mkdir(parents=True, exist_ok=True)
    (api_dir / "python").mkdir(parents=True, exist_ok=True)

    matlab = collect_matlab_full()
    python_objs = collect_python_full()
    curated = read_pairs({f["name"]: folder for folder, funcs in matlab.items() for f in funcs}, python_objs)
    add_entry_links(docs_root, matlab, python_objs, curated)

    up = "../../"
    folders = {f["name"]: folder for folder, funcs in matlab.items() for f in funcs}
    defined = Counter(obj["name"] for obj in python_objs)
    python_by_name = {obj["name"]: obj for obj in python_objs if defined[obj["name"]] == 1}

    def in_matlab(name: str) -> str | None:
        return matlab_link(name, folders[name], up) if name in folders else None

    def in_python(name: str) -> str | None:
        return python_link(python_by_name[name], up) if name in python_by_name else None

    matlab_links: list[tuple[str, str]] = []
    for folder, title in MATLAB_CATEGORIES:
        funcs = matlab.get(folder, [])
        if not funcs:
            continue
        (api_dir / "matlab" / f"{folder}.md").write_text(
            render_matlab_page(title, folder, funcs, in_matlab), encoding="utf-8"
        )
        matlab_links.append((title, f"{folder}.md"))
    (api_dir / "matlab" / "index.md").write_text(
        render_group_index(
            f"MATLAB API ({PROJECT.matlab_name})", f"{PROJECT.matlab_name}'s MATLAB functions, by category.", matlab_links
        ),
        encoding="utf-8",
    )

    by_package: dict[str, list[dict]] = {}
    for obj in python_objs:
        by_package.setdefault(obj["package"], []).append(obj)
    python_links: list[tuple[str, str]] = []
    for package in sorted(by_package, key=lambda p: (p == "_toplevel", PY_PACKAGE_TITLES.get(p, p).lower())):
        objs = sorted(by_package[package], key=lambda o: o["name"].lower())
        title = PY_PACKAGE_TITLES.get(package, package)
        dotted = PROJECT.python_package if package == "_toplevel" else f"{PROJECT.python_package}.{package}"
        (api_dir / "python" / f"{package}.md").write_text(
            render_python_page(title, dotted, objs, in_python), encoding="utf-8"
        )
        python_links.append((title, f"{package}.md"))
    (api_dir / "python" / "index.md").write_text(
        render_group_index(
            f"Python API ({PROJECT.python_name})", f"{PROJECT.python_name}'s packages, by category.", python_links
        ),
        encoding="utf-8",
    )

    (docs_root / f"{FINDER_PAGE}.md").write_text(render_finder(matlab, python_objs, curated), encoding="utf-8")


if __name__ == "__main__":
    generate(Path(__file__).resolve().parent.parent / "docs")
