"""Plugin points for domain packs (roadmap Phase 6a, step 6a.2).

A domain pack (e.g. the omics pack, ``figrism_omics``) extends the core
through Python entry points; the core never imports a pack by name. Groups:

    figrism.renderers   a renderer package (module path), e.g. "figrism_omics.renderers"
    figrism.contracts   a list of bundle contracts (figrism.contracts.Contract)
    figrism.ingest      a dict {plot_type: "package.module:render_function"}
    figrism.recipes     a list of recipes (a generic renderer + column roles + defaults)
    figrism.commands    a function register(subparsers) -> {command name: handler(args, root)}

Declared in the pack's pyproject.toml, e.g.::

    [project.entry-points."figrism.contracts"]
    omics = "figrism_omics.contracts:CONTRACTS"

Entry points are read from the installed package metadata: after adding or
changing one, re-run ``pip install -e .``.

A project repository can hold renderers of its own, without a package to
install: a ``renderers/`` folder at its root (a Python package; ``figrism new
renderer`` run in the repository creates it). It counts as one more plugin,
named "project", in the renderers group, and its ``INGEST`` table
({plot_type: "renderers.module:render_function"}) in the ingest group.
"""
from __future__ import annotations

import importlib
import sys
import warnings
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .old_names import DISTRIBUTION, PACKAGES, current, is_marked

GROUPS = {
    "renderers": "figrism.renderers",
    "contracts": "figrism.contracts",
    "ingest": "figrism.ingest",
    "recipes": "figrism.recipes",
    "commands": "figrism.commands",
}


PROJECT_PACKAGE = "renderers"   # a project repository's own renderer folder


def project_root(start: Path | None = None) -> Path | None:
    """The project repository around ``start`` (default: the working folder)
    when it holds a ``renderers/`` package; its root is put on sys.path so the
    package imports. None outside such a repository."""
    here = (start or Path.cwd()).resolve()
    for p in [here, *here.parents]:
        if is_marked(p):
            if (p / PROJECT_PACKAGE / "__init__.py").is_file():
                if str(p) not in sys.path:
                    sys.path.insert(0, str(p))
                return p
            return None
    return None


@dataclass(frozen=True)
class Plugin:
    group: str      # short group name ("contracts", ...)
    name: str       # entry-point name ("omics")
    value: str      # "module" or "module:attribute"
    dist: str       # distribution that declares it


def entry_points(group: str) -> list[Plugin]:
    """Declared plugins of a group (short name or full entry-point group), sorted by name.
    A pack written for fig-atlas declares its group under the old name; it counts too."""
    from importlib.metadata import entry_points as _eps
    full = GROUPS.get(group, group)
    short = next((k for k, v in GROUPS.items() if v == full), group)
    out = []
    for declared in (full, *(old + full.removeprefix(new) for old, new in PACKAGES.items()
                             if full.startswith(f"{new}."))):
        for ep in _eps(group=declared):
            dist = getattr(getattr(ep, "dist", None), "name", "") or ""
            plugin = Plugin(short, ep.name, current(ep.value), dist)
            # fig-atlas itself still installed beside figrism: its omics pack is ours.
            if dist != DISTRIBUTION and plugin not in out:
                out.append(plugin)
    if short in ("renderers", "ingest") and project_root() is not None:
        value = PROJECT_PACKAGE if short == "renderers" else f"{PROJECT_PACKAGE}:INGEST"
        out.append(Plugin(short, "project", value, "project"))
    return sorted(out, key=lambda p: (p.name, p.value))


def load(plugin: Plugin) -> Any:
    """Import a plugin's object: a module, or ``module:attribute``."""
    module, _, attr = plugin.value.partition(":")
    obj = importlib.import_module(module.strip())
    for part in filter(None, attr.strip().split(".")):
        obj = getattr(obj, part)
    return obj


def load_all(group: str) -> list[tuple[Plugin, Any]]:
    """Every plugin of a group, loaded; one that fails to import is skipped
    with a warning naming it, so a broken pack cannot stop the core."""
    out = []
    for p in entry_points(group):
        try:
            out.append((p, load(p)))
        except Exception as exc:                       # noqa: BLE001 -- report and keep going
            warnings.warn(f"Figrism plugin {p.group}:{p.name} ({p.value}) failed to load: {exc}",
                          RuntimeWarning, stacklevel=2)
    return out
