"""The build, check and storyline tools behind `figrism` (formerly scripts/*.py).

They run inside a *project repository* -- the folder holding configs/,
analysis/, figure_specs/ (and raw_data/, outputs/) -- which is not where the
package is installed. ``project_root()`` finds it: ``$FIGRISM_ROOT`` if set, else
the nearest folder at or above the working directory that holds a project
(``figrism.projects.find_root``), else the working directory.

Run one directly with ``python -m figrism.tools.<name>``; `figrism` does this.
"""
from __future__ import annotations

from pathlib import Path

from ..old_names import env_var


def project_root() -> Path:
    named = env_var("ROOT")
    if named:
        return Path(named).resolve()
    from ..projects import ProjectError, find_root
    try:
        return find_root()
    except ProjectError:
        return Path.cwd().resolve()
