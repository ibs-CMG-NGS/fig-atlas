"""What was promised of the names from before 0.5 (docs/decisions/0010): a project
repository made with fig-atlas builds with figrism unchanged, until 1.0. This
file goes away together with figrism/old_names.py."""
from __future__ import annotations

import importlib
import json
import os
import shutil
import subprocess
import sys
import warnings
from importlib.metadata import EntryPoint
from pathlib import Path

import pytest

from figrism import bundle_figure, old_names, plugins, renderer_api
from figrism.cli import main
from figrism.config import repo_root
from figrism.mcp_server import SPECS, call_tool
from figrism.projects import find_root
from figrism.repo_commands import plan_init

ROOT = Path(__file__).resolve().parents[1]
ENV = {k: v for k, v in os.environ.items() if not k.startswith(("FA_", "FIGRISM_"))} | {"PYTHONPATH": str(ROOT)}


def run(*argv, cwd=ROOT, **env):
    return subprocess.run([sys.executable, *argv], cwd=cwd, env=ENV | env, capture_output=True, text=True,
                          encoding="utf-8")


# ---------------------------------------------------------------- imports --
def test_an_old_module_is_the_new_module():
    """In a fresh process, in the order a script of 0.4 imports things."""
    res = run("-W", "ignore", "-c", """
import sys
import fig_atlas
from fig_atlas import claims, stats
from fig_atlas.renderers import render_line_band
from fig_atlas.renderers.panels import place_panel_tags
import fig_atlas.layouts
from fig_atlas_omics.renderers.volcano import render_volcano
import figrism, figrism_omics
assert fig_atlas is figrism
assert claims is sys.modules["figrism.claims"]
assert figrism.claims.__spec__.name == "figrism.claims"
from fig_atlas.old_names import current
twice = [m for m in sys.modules if m.partition(".")[0] in ("fig_atlas", "fig_atlas_omics")
         and sys.modules[m] is not sys.modules[current(m)]]
assert not twice, twice
files = [m.__file__ for n, m in list(sys.modules.items())
         if n.partition(".")[0] in ("figrism", "figrism_omics") and getattr(m, "__file__", None)]
print(len(set(files)), len({id(m) for n, m in sys.modules.items()
      if n.partition(".")[0] in ("figrism", "figrism_omics") and getattr(m, "__file__", None)}))
""")
    assert res.returncode == 0, res.stderr
    files, modules = res.stdout.split()
    assert files == modules, "a source file was loaded as more than one module"


def test_an_old_import_says_what_to_write():
    res = run("-c", "import fig_atlas")
    assert res.returncode == 0 and "fig_atlas is now figrism" in res.stderr
    assert '<string>:1: DeprecationWarning' in res.stderr, "the warning points at the line to change"


def test_a_module_that_never_existed_is_reported_by_the_name_asked_for():
    res = run("-W", "ignore", "-c", "import fig_atlas.nothing")
    assert "No module named 'fig_atlas.nothing'" in res.stderr


def test_python_m_old_package_and_module():
    assert run("-m", "fig_atlas", "--version").stdout.startswith("figrism ")
    assert "usage" in run("-m", "fig_atlas.provenance").stderr


@pytest.mark.parametrize("old, new", [
    ("fig_atlas.renderers:render_violin", "figrism.renderers:render_violin"),
    ("fig_atlas_omics.contracts:INGEST", "figrism_omics.contracts:INGEST"),
    ("fig_atlas:render", "figrism:render"),
    ("fig_atlas_ephys.renderers", "fig_atlas_ephys.renderers"),     # somebody else's pack
    ("renderers", "renderers"),
])
def test_current_name(old, new):
    assert old_names.current(old) == new


@pytest.mark.filterwarnings("ignore::DeprecationWarning")
def test_an_old_renderer_in_a_config_draws():
    from figrism.renderers import render_line_band
    assert bundle_figure.resolve("fig_atlas.renderers:render_line_band") is render_line_band


def test_the_renderer_contract_covers_old_imports():
    text = "from fig_atlas.schema import Param\nfrom fig_atlas.renderers._basic import finish\n"
    assert renderer_api.outside(text) == ["figrism.renderers._basic.finish"]


@pytest.mark.filterwarnings("ignore::DeprecationWarning")
def test_every_public_name_of_0_4_1_is_still_there():
    """0.5.0 went out without preflight.ALLOW_GID, and a figure script that used it stopped."""
    gone, modules = [], 0
    for line in (ROOT / "tests" / "names_0_4_1.txt").read_text(encoding="utf-8").splitlines():
        if line.startswith("#"):
            continue
        module, names = line.split(":")
        here = importlib.import_module(old_names.current(module))
        gone += [f"{module}.{n}" for n in names.split() if not hasattr(here, n)]
        modules += 1
    assert modules > 100
    assert not gone, f"public in 0.4.1 and gone: {gone}"


def test_a_mark_written_with_the_old_constant_is_understood():
    from figrism import param_tools, preflight
    assert old_names.allowed_gid(preflight.ALLOW_GID + "demo") == "demo"
    assert param_tools.ALLOW in old_names.ALLOW_LITERAL


def test_a_registry_table_written_by_0_4_is_found():
    """0.5.0 and 0.5.1 looked for the marker with the new command's name only: `storyline check` called
    the table out of date, and `storyline registry` put a second pair of markers around it."""
    from figrism.tools.storyline import REG_END, REG_START, _replace_registry
    old = REG_START.replace("figrism storyline", "fa storyline")
    assert old != REG_START
    table, head, tail = ["| Manuscript Figure |", "| a |"], ["# Plan", ""], ["", "> a revision"]
    text = "\n".join([*head, old, *table, REG_END, *tail])
    assert _replace_registry(text, table) == text
    assert _replace_registry(text, [*table, "| b |"]) == text.replace("| a |", "| a |\n| b |")
    doubled = "\n".join([*head, old, REG_START, *table, REG_END, REG_END, *tail])
    assert _replace_registry(doubled, table) == text.replace(old, REG_START)


# ------------------------------------------------------------------ plugins --
def _declare(monkeypatch, *eps):
    """Entry points as (distribution, group, value)."""
    class Dist:
        def __init__(self, name):
            self.name = name

    class Declared:
        def __init__(self, dist, group, value):
            ep = EntryPoint("omics" if "omics" in value else "ephys", value, group)
            self.name, self.value, self.group, self.dist = ep.name, ep.value, group, Dist(dist)

    made = [Declared(*e) for e in eps]
    monkeypatch.setattr("importlib.metadata.entry_points", lambda group: [e for e in made if e.group == group])


def test_a_pack_declared_under_the_old_group_is_found(monkeypatch):
    _declare(monkeypatch, ("figrism", "figrism.contracts", "figrism_omics.contracts:CONTRACTS"),
             ("ephys-pack", "fig_atlas.contracts", "ephys.contracts:CONTRACTS"))
    assert [p.value for p in plugins.entry_points("contracts")] == ["ephys.contracts:CONTRACTS",
                                                                    "figrism_omics.contracts:CONTRACTS"]


def test_fig_atlas_still_installed_does_not_add_its_omics_pack(monkeypatch):
    _declare(monkeypatch, ("figrism", "figrism.renderers", "figrism_omics.renderers"),
             ("fig-atlas", "fig_atlas.renderers", "fig_atlas_omics.renderers"))
    assert [(p.value, p.dist) for p in plugins.entry_points("renderers")] == [("figrism_omics.renderers", "figrism")]


# ------------------------------------------------------- repository, marks --
def _old_repository(tmp_path) -> Path:
    plan_init(tmp_path).apply()
    (tmp_path / ".figrism").rename(tmp_path / ".fig-atlas")
    return tmp_path


def test_the_old_marker_marks_a_repository(tmp_path, monkeypatch):
    repo = _old_repository(tmp_path)
    script = repo / "analysis" / "lab" / "x_analysis.py"
    script.parent.mkdir(parents=True)
    script.touch()
    (repo / "renderers").mkdir()
    (repo / "renderers" / "__init__.py").touch()
    monkeypatch.setattr(sys, "path", list(sys.path))
    assert find_root(script.parent) == repo == repo_root(script) == plugins.project_root(script.parent)


def test_a_clone_called_figrism_does_not_mark_the_folder_around_it(tmp_path):
    """The repository is called what the package is; only the package counts."""
    (tmp_path / "figrism" / "figrism").mkdir(parents=True)
    (tmp_path / "study" / "analysis").mkdir(parents=True)
    with pytest.raises(RuntimeError, match="project repository"):
        repo_root(tmp_path / "study" / "analysis" / "x.py")


def test_old_environment_variables(monkeypatch):
    monkeypatch.delenv("FIGRISM_ROOT", raising=False)
    monkeypatch.setenv("FA_ROOT", "old")
    assert old_names.env_var("ROOT") == "old"
    monkeypatch.setenv("FIGRISM_ROOT", "new")
    assert old_names.env_var("ROOT") == "new"


def test_old_marks(tmp_path):
    from figrism.param_tools import hardcoded
    f = tmp_path / "a.py"
    f.write_text("ax.plot(x, lw=2)  # fa: allow-literal old\nax.plot(x, lw=2)  # figrism: allow-literal new\n"
                 "ax.plot(x, lw=2)\n", encoding="utf-8")
    assert [h["line"] for h in hardcoded([f])] == [3]
    assert old_names.allowed_gid("fa-allow:demo") == old_names.allowed_gid("figrism-allow:demo") == "demo"
    assert old_names.allowed_gid("panel-tag") is None and old_names.allowed_gid(None) is None


# ---------------------------------------------------------- command, tools --
def test_the_old_command_is_the_new_one(monkeypatch, capsys):
    monkeypatch.chdir(ROOT)
    assert main(["list", "--json"]) == 0
    new = capsys.readouterr()
    monkeypatch.setattr(sys, "argv", ["fa", "list", "--json"])
    assert old_names.fa() == 0
    old = capsys.readouterr()
    assert json.loads(old.out) == json.loads(new.out), "the notice must stay out of stdout"
    assert "figrism" in old.err and not new.err
    monkeypatch.setattr(sys, "argv", ["fa", "verify", "no-such-project"])
    assert old_names.fa() == main(["verify", "no-such-project"]) != 0


def test_old_tool_names_are_answered_but_not_offered():
    assert all(s.name.startswith("figrism_") for s in SPECS)
    old = call_tool(ROOT, "fa_list", {})
    assert old == call_tool(ROOT, "figrism_list", {}) and not old.get("isError")
    with pytest.raises(KeyError):
        call_tool(ROOT, "fa_no_such_tool", {})


# ------------------------------------------------------------- whole build --
def test_a_repository_written_for_fig_atlas_builds_unchanged(tmp_path):
    """Config, script and spec as 0.4 wrote them: old imports, old renderer path,
    old marker, the old package behind ``-m``. Its figure equals the new one's."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        new, old = tmp_path / "new", tmp_path / "old"
        plan_init(new).apply()
        bundle = new / "raw_data" / "first-figure" / "dose_response"
        shutil.copytree(ROOT / "examples" / "dose_response", bundle)
    for argv in (("new", "project", "first-figure"),
                 ("ingest", "bundle", bundle.relative_to(new).as_posix(), "--project", "first-figure")):
        res = run("-m", "figrism", *argv, cwd=new)
        assert res.returncode == 0, res.stdout + res.stderr
    shutil.copytree(new, old, ignore=shutil.ignore_patterns("outputs", "__pycache__"))
    (old / ".figrism").rename(old / ".fig-atlas")
    edited = 0
    for f in [p for d in ("configs", "analysis", "figure_specs") for p in (old / d).rglob("*.*")]:
        if f.suffix in (".py", ".yaml"):
            text = f.read_bytes().decode("utf-8")
            back = text.replace("figrism_omics", "fig_atlas_omics").replace("figrism", "fig_atlas")
            edited += back != text
            f.write_bytes(back.encode("utf-8"))
    assert edited >= 3
    figures = []
    for repo, package in ((new, "figrism"), (old, "fig_atlas")):
        res = run("-m", package, "build", "first-figure", "--preflight", cwd=repo, SOURCE_DATE_EPOCH="0")
        assert res.returncode == 0, res.stdout[-3000:] + res.stderr[-3000:]
        figures.append({p.name: p.read_bytes() for p in (repo / "outputs").rglob("figure*")
                        if p.suffix in (".png", ".pdf", ".svg")})
    assert figures[0] and figures[0] == figures[1]
