# Figrism

**Config-driven, verifiable and provenance-tracked publication figures — across a paper's lifecycle.**

Figrism (FIGures Reproducible In Scientific Manuscripts) is a layer above matplotlib. Each figure is a
reproducible build product of a *data bundle*, a *commented configuration* and a *renderer*:

- **Every visual value lives in the config** — colours, sizes, thresholds, layout — each with a
  comment giving its role, unit and how to tune it. Researchers change figures without reading code.
- **Figures are drawn at final print size** (1:1 on page presets) and **checked before print**:
  24 pre-print checks find text overlaps, clipping, too-small text, colours that colour-blind
  readers cannot tell apart, Type 3 fonts and low resolution, with an overlay showing where.
- **Every figure records its provenance** — the data files it actually read (with hashes), the
  code and configuration — so `figrism status` tells which figures a data change made stale, and the
  same inputs rebuild to byte-identical files.
- **Numbers, statistics and images stay honest**: legend numbers are filled from the analysis,
  significance marks come with a published test table, and microscope images are adjusted in the
  panel with every adjustment recorded.
- **The paper's storyline is a ledger**: which project is Main Figure N, numbered revision records
  with the evidence behind each change, snapshots and diffs, a compiled compendium PDF.
- **Procedures are commands** (`figrism new project`, `figrism ingest bundle`, `figrism build --preflight`,
  `figrism promote`, `figrism retire`, ...): deterministic, with `--dry-run` and `--json`. AI agents call
  the same commands as MCP tools (`figrism mcp`) — Claude Code, Gemini CLI, opencode, Antigravity,
  Cursor, Codex — and changes need the user's approval of a dry-run diff.

The core is domain-neutral (bars, lines with error bands, scatter, heatmaps, Venn diagrams, image
panels, ...); field-specific readers, bundle contracts and recipes come as plug-in packs. An omics
pack (`figrism_omics`: volcano, MA, GO enrichment, motifs, ...) is included.

*Formerly fig-atlas (up to 0.4.x): [what to change, and when](docs/howto/move_from_fig_atlas.md).*

## Install

Python 3.10+ on Linux, macOS or Windows (CI tests all three, on Python 3.12). There is no PyPI
package yet: install a release from GitHub into the environment you use for your figures. The
commands use `v0.5.0`; the newest is on the [releases page](https://github.com/ibs-CMG-NGS/figrism/releases).

```bash
conda create -n figures python=3.12 && conda activate figures      # or a venv
pip install "git+https://github.com/ibs-CMG-NGS/figrism@v0.5.0"
figrism --version
```

Without Git: `pip install "https://github.com/ibs-CMG-NGS/figrism/archive/refs/tags/v0.5.0.zip"`.
Pin the release in your project repository's `requirements.txt`
(`figrism @ git+https://github.com/ibs-CMG-NGS/figrism@v0.5.0`) so co-authors and reviewers
install the same version. The journal presets use Arial: macOS and Windows have it; on Linux
install it (for example `ttf-mscorefonts-installer`), or preflight reports the substituted font.
Rebuilds are byte-identical on one platform with one set of fonts, not across platforms.

**The full guide** -- venv, optional parts, upgrading, troubleshooting, in English and Korean:
[docs/howto/install.md](docs/howto/install.md), online at
https://ibs-cmg-ngs.github.io/figrism/howto/install/.

**With an AI agent** (Claude Code, Codex, Gemini CLI, ...), install a release the same way: the
agent works in your project repository, where `figrism init` writes the rules it reads (`AGENTS.md`),
and calls the installed `figrism` commands, directly or as MCP tools
([docs/howto/ai_agents.md](docs/howto/ai_agents.md)). A clone of this repository is for changing
Figrism itself.

To change Figrism itself, install a copy of the source *editable*:

```bash
git clone https://github.com/ibs-CMG-NGS/figrism
cd figrism
pip install -r requirements.txt
pip install -e ".[docs,test]"
```

With conda: `conda env create -f environment.yml` creates the environment `figrism` with this
package installed editable; then `conda activate figrism`, from any folder.

## Quick start

Your figures live in a *project repository*, separate from this package:

```bash
figrism init my-figures && cd my-figures
figrism new project first-figure
figrism bundle check /path/to/bundle                       # inputs/data.csv + metadata/metadata.yaml
figrism ingest bundle /path/to/bundle --project first-figure
figrism build first-figure --preflight
```

The figure, its README (panel notes, statistics, data provenance) and the check results appear
under `outputs/first-figure/`. Change any value in `configs/config_first-figure.yaml` and rebuild.

This repository is itself a project repository with two worked examples: the tutorial's example
bundles (`examples/`) and an imaging figure from public microscope images (`pilot-imaging`).

## Documentation

Online: **https://ibs-cmg-ngs.github.io/figrism/** — or locally: `pip install -e .[docs]`, then `mkdocs serve`
and open http://127.0.0.1:8000.

- **Guide for researchers** (`docs/guide/`, English with a Korean version): what the tool does and how a figure flows from data
  to paper, for scientists with no programming background.
- **Tutorials**: [first figure](docs/tutorials/first_figure.md) (run by CI as written),
  [arrange the panels with a layout](docs/tutorials/layouts.md),
  [imaging figure](docs/tutorials/imaging_figure.md).
- **How-to**: [connect AI agents](docs/howto/ai_agents.md), [write a domain pack](docs/howto/new_domain_pack.md).
- **Reference** (generated from the code): [commands](docs/reference/cli.md), [Python functions](docs/reference/api.md),
  [config keys](docs/reference/config.md), [renderer gallery](docs/reference/gallery.md),
  [data bundle contracts](docs/contracts/README.md).
- **Design decisions**: [docs/decisions/](docs/decisions/README.md).
- **Rules for people and AI agents** working in a project repository: [AGENTS.md](AGENTS.md).

## Development

```bash
pip install -e .[docs]
pytest                         # unit, renderer snapshot, tutorial and documentation tests
figrism reference --check && figrism inventory --check && figrism lint --hardcoded --check && figrism claims --check
mkdocs build --strict
```

New renderers start with `figrism new renderer <name>` (a module with its parameter schema, a test and
the package export). Renderers are shapes, not fields: see design decision 0003.

## Licence and citation

Code: MIT, © 2026 ibs-CMG-NGS ([LICENSE](LICENSE)). Please cite as in [CITATION.cff](CITATION.cff).
