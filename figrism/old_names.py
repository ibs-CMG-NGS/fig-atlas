"""The names this package had as fig-atlas (up to 0.4.x), kept working until 1.0
(docs/decisions/0010). Everything old is here, so removing it is one step:

- imports: ``fig_atlas`` and ``fig_atlas_omics`` are stubs that call ``alias``;
  every module under them is the figrism module itself, not a second copy;
- ``current``: an old module path ("fig_atlas.renderers:render_violin" in a
  config, a pack's entry point) as the new one;
- the marker of a project repository, ``.fig-atlas``;
- environment variables ``FA_*``; the marks ``# fa: allow-literal`` and ``fa-allow:``;
- the command ``fa`` and the MCP tool names ``fa_*``;
- constants and functions called otherwise since 0.5: ``ALLOW`` and ``ALLOW_GID`` below, imported by
  the modules that had them, and ``run_fa`` in ``mcp_server``.
"""
from __future__ import annotations

import importlib
import importlib.abc
import importlib.util
import os
import sys
import warnings
from pathlib import Path

PACKAGES = {"fig_atlas": "figrism", "fig_atlas_omics": "figrism_omics"}
DISTRIBUTION = "fig-atlas"
MARKERS = (".figrism", ".fig-atlas")                 # the first is the one `figrism init` writes
ALLOW_LITERAL = ("figrism: allow-literal", "fa: allow-literal")
ALLOW_GIDS = ("figrism-allow:", "fa-allow:")
ALLOW, ALLOW_GID = ALLOW_LITERAL[1], ALLOW_GIDS[1]   # param_tools.ALLOW and preflight.ALLOW_GID of 0.4, as they were
UNTIL = "works until 1.0"


def current(path: str) -> str:
    """A dotted module path, with or without ``:attribute``, under its present name."""
    top, dot, rest = path.partition(".")
    head, colon, attr = top.partition(":")
    return PACKAGES.get(head, head) + colon + attr + dot + rest


def is_marked(folder: Path) -> bool:
    """Whether ``folder`` carries the marker of a project repository."""
    return any((folder / m).is_file() for m in MARKERS)


def env_var(name: str, default: str | None = None) -> str | None:
    """Environment variable ``FIGRISM_<name>``, else ``FA_<name>``."""
    return os.environ.get(f"FIGRISM_{name}", os.environ.get(f"FA_{name}", default))


def allowed_gid(gid: str | None) -> str | None:
    """The <name> of an axes gid ``figrism-allow:<name>``; None for any other gid."""
    return next((gid[len(p):] for p in ALLOW_GIDS if gid and gid.startswith(p)), None)


def tool_name(name: str) -> str:
    """An MCP tool name under its present prefix."""
    return "figrism_" + name[len("fa_"):] if name.startswith("fa_") else name


# ---------------------------------------------------------------- imports --
class _Finder(importlib.abc.MetaPathFinder, importlib.abc.Loader):
    """Resolves ``fig_atlas.<module>`` to the module object of ``figrism.<module>``.

    A second copy of a module would keep its own state: numbers recorded through
    one ``claims`` would be missing from the other."""

    def __init__(self):
        self._specs = {}

    def find_spec(self, fullname, path=None, target=None):
        if fullname.partition(".")[0] not in PACKAGES:
            return None
        real = importlib.util.find_spec(current(fullname))
        if real is None:
            return None
        return importlib.util.spec_from_loader(fullname, self, origin=real.origin,
                                               is_package=real.submodule_search_locations is not None)

    def create_module(self, spec):
        module = importlib.import_module(current(spec.name))
        self._specs[spec.name] = module.__spec__     # the import system is about to replace it
        return module

    def exec_module(self, module):
        for old in [n for n in self._specs if sys.modules.get(current(n)) is module]:
            module.__spec__ = self._specs.pop(old)

    def get_code(self, fullname):                    # python -m fig_atlas.<module>
        new = current(fullname)
        return importlib.util.find_spec(new).loader.get_code(new)


def alias(old: str) -> None:
    """Make the package ``old`` (being imported) its present self, and say so."""
    if not any(isinstance(f, _Finder) for f in sys.meta_path):
        # First: after the ordinary finder, fig_atlas.<module> would load from
        # the figrism folder a second time.
        sys.meta_path.insert(0, _Finder())
    new = PACKAGES[old]
    warnings.warn(f"{old} is now {new}: change the import ({old} {UNTIL})", DeprecationWarning, stacklevel=3)
    sys.modules[old] = importlib.import_module(new)


# ---------------------------------------------------------------- command --
def fa() -> int:
    """The command ``fa``: the same as ``figrism``. The notice goes to stderr, so
    ``--json`` output and the MCP server's stdout stay clean."""
    from .cli import main
    print(f"fa is now `figrism`, with the same commands (`fa` {UNTIL})", file=sys.stderr)
    return main()
