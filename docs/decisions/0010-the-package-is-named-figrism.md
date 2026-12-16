# 0010. The package is named Figrism

- Status: accepted
- Date: 2026-12-17

## Context

Until 0.4.x the package was called fig-atlas. An atlas is a collection to look things up in, and most
repositories with a similar name are just that: galleries of figures to browse. This package makes
figures, checks them and records how they were made, and its name said nothing about that.

A name is cheapest to change before others depend on it. There was no PyPI package and no DOI yet,
but project repositories already imported `fig_atlas`, ran `fa` and carried the `.fig-atlas` marker.
Their figures had to keep building, unchanged.

## Decision

1. **The name is Figrism**, "FIG-rizm": FIGures Reproducible In Scientific Manuscripts. In prose it is
   written Figrism; the distribution, the import name, the repository and the command are `figrism`,
   and the omics pack is `figrism_omics`.
2. **The first release under the new name is 0.5.0.** Releases up to 0.4.x keep the old name.
3. **The command is `figrism`**, the one name the documentation uses. `fa` abbreviated the old name.
4. **The old names keep working until 1.0**: the command `fa`, imports from `fig_atlas` and
   `fig_atlas_omics`, their entry-point groups, the `.fig-atlas` marker, the MCP tool names `fa_*`,
   the `FA_*` environment variables and the marks `# fa: allow-literal` and `fa-allow:`. The command
   and the imports say what to use instead. An old module name gives the very same module object as the new one.
5. **Identifiers inside files do not change**: the record formats `fig-atlas/provenance@1`,
   `fig-atlas/provenance-index@1` and `fig-atlas/storyline-revision@2`, and the salt of SVG ids. They
   name a format, and changing them would make old records unreadable and every SVG different.
6. **History keeps the name it had**: past changelog sections, plans and tags.

## Consequences

- A project repository made with fig-atlas needs no edit to build its figures with 0.5.
  [Move from fig-atlas](../howto/move_from_fig_atlas.md) lists what is worth changing, and when.
- Code that compares a module's name as text (`name.startswith("fig_atlas")`) is not helped by the
  old names and must be edited; nothing can warn about it.
- Both distributions hold a `fig_atlas` folder and a `fa` command, so the old one is uninstalled
  first, or a new environment is made.
- `tests/test_old_names.py` holds the old names to what is promised here, and
  `tests/test_package_name.py` fails when the old name appears anywhere else.
