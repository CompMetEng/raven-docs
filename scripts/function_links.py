"""The places that belong to a function: the guide pages that use it and its source file.

``gen_api_pages.py`` writes both on the entry of the function in the API reference.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from api_index import PROJECT  # noqa: E402
from project import ROOT  # noqa: E402

# Pages that list the other pages or describe the site.
SKIPPED_PAGES = {"index", "executed-examples"}
# A function that no page describes in its table of functions gets at most this number of links.
MAX_EXAMPLES = 4

_FUNCTIONS_SECTION = re.compile(r"^## [^\n]*[Ff]unctions[^\n]*\n(.*?)(?=^## |\Z)", re.M | re.S)
_SPAN = re.compile(r"`([^`\n]+)`")
_BLOCK = re.compile(r"^[ \t]*```(matlab|python)[^\n]*\n(.*?)^[ \t]*```", re.M | re.S)
_IMPORT = re.compile(r"from\s+([\w.]+)\s+import\s+(\([^)]*\)|[^\n]*)")


def spans(text: str) -> set[str]:
    """The names that stand alone in inline code, without a closing ()."""
    return {span.strip().removesuffix("()") for span in _SPAN.findall(text)}


def matlab_calls(code: str) -> set[str]:
    """The words of MATLAB code outside its comments."""
    lines = [line.split("%")[0] for line in code.splitlines()]
    return set(re.findall(r"(?<![.\w])[A-Za-z]\w*", "\n".join(lines)))


def python_imports(code: str, package: str) -> set[str]:
    """The names that Python code imports from the package."""
    names: set[str] = set()
    for module, imported in _IMPORT.findall(code):
        if module == package or module.startswith(package + "."):
            names |= {part.split(" as ")[0].strip() for part in imported.split("#")[0].strip("()").split(",")}
    return names


def functions_tables(docs_root: Path) -> dict[str, set[str]]:
    """{page: the names in its table of functions} for the guide pages."""
    return {
        path.relative_to(docs_root).as_posix(): spans("\n".join(_FUNCTIONS_SECTION.findall(path.read_text(encoding="utf-8"))))
        for folder in PROJECT.guide_folders
        for path in sorted((docs_root / folder).rglob("*.md"))
    }


def guide_links(docs_root: Path, matlab: set[str], python: set[str]) -> dict[str, dict[str, list[tuple[str, str]]]]:
    """{"matlab" or "python": {function: [(page title, page)]}} for the guide pages.

    A page whose table of functions names the function comes first and is
    sufficient. A function that no such table names gets the pages that use it.
    """
    known = {"matlab": matlab, "python": python - PROJECT.unlinked_names}
    described: dict[str, dict[str, list]] = {"matlab": {}, "python": {}}
    used: dict[str, dict[str, list]] = {"matlab": {}, "python": {}}
    for folder in PROJECT.guide_folders:
        for path in sorted((docs_root / folder).rglob("*.md")):
            if path.stem in SKIPPED_PAGES:
                continue
            text = path.read_text(encoding="utf-8")
            heading = re.search(r"^# (.+)$", text, re.M)
            page = (heading[1].strip() if heading else path.stem, path.relative_to(docs_root).as_posix())
            table = spans("\n".join(_FUNCTIONS_SECTION.findall(text)))
            code: dict[str, set[str]] = {"matlab": set(), "python": set()}
            for language, block in _BLOCK.findall(text):
                code[language] |= matlab_calls(block) if language == "matlab" else python_imports(block, PROJECT.python_package)
            named = spans(_BLOCK.sub("", text))
            for language, names in known.items():
                for name in names & table:
                    described[language].setdefault(name, []).append(page)
                for name in names & (code[language] | named):
                    used[language].setdefault(name, []).append(page)
    return {
        language: {
            name: described[language].get(name) or pages[:MAX_EXAMPLES]
            for name, pages in ({**used[language], **described[language]}).items()
        }
        for language in known
    }


def git(folder: Path, *arguments: str) -> str:
    try:
        done = subprocess.run(["git", "-C", str(folder), *arguments], capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.SubprocessError):
        return ""
    return done.stdout.strip() if done.returncode == 0 else ""


class SourceLinks:
    """Links to the files of one repository, at the commit from which the pages are generated."""

    def __init__(self, folder: Path) -> None:
        relative = folder.relative_to(ROOT).as_posix() if folder.is_relative_to(ROOT) else ""
        settings = {}
        for line in git(ROOT, "config", "--file", ".gitmodules", "--list").splitlines():
            key, _, value = line.partition("=")
            settings[key] = value
        self.folder = folder
        self.url = settings.get(f"submodule.{relative}.url", "").removesuffix(".git")
        # Without a repository of its own, git reports the commit of the site.
        own = git(folder, "rev-parse", "--show-toplevel")
        exact = bool(own) and Path(own).resolve() == folder.resolve()
        self.revision = git(folder, "rev-parse", "HEAD") if exact else settings.get(f"submodule.{relative}.branch", "")
        self.exact = exact

    def link(self, path: Path, line: int = 0) -> str:
        """A markdown link to the file, or its name when the repository is unknown."""
        name = path.relative_to(self.folder).as_posix()
        if not (self.url.startswith("https://") and self.revision):
            return f"`{name}`"
        anchor = f"#L{line}" if line and self.exact else ""
        return f"[`{name}`]({self.url}/blob/{self.revision}/{name}{anchor})"
