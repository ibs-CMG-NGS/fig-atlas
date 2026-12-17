"""The README and the install guide name one release, the package's own: at 0.4.0
the README still told people to install v0.3.1 while the guide said v0.4.0."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGES = ["README.md", "docs/howto/install.md", "docs/howto/install.ko.md"]
TAG = re.compile(r"figrism(?:==|@v)(\d+\.\d+\.\d+)")        # a PyPI version or a GitHub tag
SHOWN = re.compile(r"`figrism (\d+\.\d+\.\d+) \(")


def test_readme_and_install_guide_name_the_package_release():
    pyproject = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    version = re.search(r'^version\s*=\s*"([^"]+)"', pyproject, re.M).group(1)
    found = {}
    for page in PAGES:
        text = (ROOT / page).read_text(encoding="utf-8")
        named = TAG.findall(text) + SHOWN.findall(text)
        assert TAG.search(text), f"{page} names no release (or this test no longer recognises it)"
        for v in named:
            found.setdefault(v, set()).add(page)
    assert any(SHOWN.search((ROOT / page).read_text(encoding="utf-8")) for page in PAGES), "no example of --version"
    if re.fullmatch(r"\d+\.\d+\.\d+", version):          # a release; a development version may lag
        assert set(found) == {version}, f"pyproject says {version}; pages name {found}"
    else:
        assert len(found) == 1, f"pages name more than one release: {found}"
