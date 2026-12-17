"""The package is called Figrism (docs/decisions/0010). The old name is allowed
where it means the past or keeps it working; anywhere else it is a leftover."""
from __future__ import annotations

import re
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
OLD = re.compile(r"fig[-_ ]?atlas", re.I)
OLD_COMMAND = re.compile(r"`fa(?: [a-z<-][^`]*)?`|^\s*(?:\$ )?fa (?:--)?[a-z]", re.M)
HISTORY = ("CHANGELOG.md", "plans/")
ABOUT_THE_OLD_NAME = (
    "docs/decisions/0010-the-package-is-named-figrism.md", "docs/decisions/0010-the-package-is-named-figrism.ko.md",
    "docs/howto/move_from_fig_atlas.md", "docs/howto/move_from_fig_atlas.ko.md",
    "fig_atlas/__init__.py", "fig_atlas_omics/__init__.py", "figrism/old_names.py",
    "tests/names_0_4_1.txt", "tests/test_old_names.py", "tests/test_package_name.py",
)
# file -> what may be said there (regular expression over the line)
ALLOWED = {
    "README.md": r"^\*Formerly fig-atlas",
    "docs/howto/install.md": r"^Coming from fig-atlas",
    "docs/howto/install.ko.md": r"이름인 fig-atlas를",
    ".gitignore": r"^/fig-atlas",                             # environments kept inside the clone; not the package
    "figrism/matplotlibrc": r"^svg\.hashsalt: fig-atlas",     # changing it changes the ids in every SVG
    "figrism/provenance.py": r'"fig-atlas/provenance(-index)?@|"fig-atlas", "fig-atlas-prev"|\./fig-atlas\)|fig_atlas: in records|"fig_atlas"\)',
    "figrism/tools/compile_storyline_pdf.py": r'"fig-atlas/storyline-revision@',
    "figrism/tools/storyline_snapshot.py": r'"fig-atlas/storyline-revision@',
    "figrism/config.py": r'for pkg in \("figrism", "fig_atlas"\)',
    "figrism/plugins.py": r"written for fig-atlas|fig-atlas itself still installed",
    "figrism/projects.py": r"``\.fig-atlas`` in repositories made before",
    "figrism/renderer_api.py": r"figrism\|fig_atlas",
    "pyproject.toml": r"old import names|^include = ",
    "mkdocs.yml": r"move_from_fig_atlas|Move from fig-atlas",
    "tests/test_provenance.py": r'"fig-atlas/provenance@1"|fig-atlas.*0\.4',
}
LINK = re.compile(r"move_from_fig_atlas(\.ko)?\.md|[Mm]ove from fig-atlas|fig-atlas에서 옮겨 오기")


def _files():
    out = subprocess.run(["git", "ls-files", "--cached", "--others", "--exclude-standard"], cwd=ROOT,
                         capture_output=True, text=True, encoding="utf-8")
    if out.returncode:
        pytest.skip("not a git checkout")
    for name in out.stdout.splitlines():
        if name.startswith(HISTORY) or name in ABOUT_THE_OLD_NAME or not (ROOT / name).is_file():
            continue
        data = (ROOT / name).read_bytes()
        if b"\0" not in data[:8000]:
            yield name, data.decode("utf-8")


def test_the_old_name_is_only_where_it_belongs():
    left = []
    for name, text in _files():
        for i, line in enumerate(text.splitlines(), 1):
            if OLD.search(LINK.sub("", line)) and not (name in ALLOWED and re.search(ALLOWED[name], line)):
                left.append(f"{name}:{i}: {line.strip()[:100]}")
    assert not left, "the old name is left in:\n" + "\n".join(left)


def test_documents_use_the_present_command():
    left = [f"{name}: {m.group(0).strip()}" for name, text in _files() if name.endswith((".md", ".tmpl", ".yml"))
            for m in OLD_COMMAND.finditer(text)]
    assert not left, "`fa` is now `figrism`:\n" + "\n".join(left)


def test_the_package_folder_is_tracked():
    """`.gitignore` names environments after the old name; the new one is the package."""
    res = subprocess.run(["git", "check-ignore", "--no-index", "figrism/cli.py", "fig_atlas/__init__.py"], cwd=ROOT,
                         capture_output=True, text=True)
    assert res.returncode in (1, 128), f"ignored by git: {res.stdout}"


def test_a_build_records_the_package_code():
    """provenance.SKIP_PARTS names folders that hold environments. Were the package's
    own name among them, its renderers would be missing from every record."""
    from figrism.provenance import SKIP_PARTS, TOOLING
    assert "figrism" not in SKIP_PARTS
    assert "figrism/cli.py" in TOOLING and "figrism/renderers/violin.py" not in TOOLING
