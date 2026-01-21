# AGENTS.md

Guidance for AI coding agents working in this repository.

## Project Overview

A [Copier](https://copier.readthedocs.io/) **fragment template** that renders
common boilerplate files (license, README, `.editorconfig`, `.gitattributes`)
into other projects. The tooling in this repo (uv, just, pytest) exists to lint
and test the template; rendered output belongs to the consuming project.

## Repository Layout

- `copier.yml` — entry point; assembles the template from the files below via `!include`.
- `copier/settings.yml` — Copier metadata: minimum Copier version, `template/`
  subdirectory, answers file path (`.copier/answers_common.yml`), and
  post-generation tasks (`git init`, remote setup).
- `copier/questions/` — question sets split by concern:
  - `project.yml` — `project_name`, `project_description`.
  - `license.yml` — `license_type`, `license_holder`, `license_email`, `license_year`.
  - `vcs.yml` — `vcs_git_init`, `vcs_github_path`.
- `template/` — the template payload:
  - License files use **filename-level Jinja conditionals**, e.g.
    `{% if license_type == 'MIT' %}LICENSE{% endif %}.jinja`, so only the
    selected license is rendered. Apache/GPL/LGPL/MPL/Unlicense are verbatim
    copies (no `.jinja`); MIT/BSD/Proprietary are Jinja templates with
    copyright headers.
  - `README.md.jinja` — generated README with badge and license section.
  - `.editorconfig`, `.gitattributes` — static files copied as-is.
- `tests/` — integration tests built on `pytest-copie`.
- `justfile` — entry point for all development commands.

## Commands

uv manages dependencies (Python >= 3.12). All work goes through `just`:

- `just install` — sync dev dependencies and install pre-commit hooks.
- `just check` — ruff lint + format check, pyrefly, pyproject-fmt, rumdl (no mutation).
- `just format` — apply formatters (ruff format, pyproject-fmt, rumdl --fix).
- `just test` — `uv run pytest --template .` (renders the template from this repo).
- `just ci` — check + test; run before considering work done.

## Testing Model

- `tests/conftest.py` defines **session-scoped** fixtures: `copie_answers`
  generates random answers (via `chance`) covering every question and picks a
  random license type; `copie_result` renders the template once per session.
- Adding a question or license choice requires updating `copie_answers` in
  `conftest.py`, otherwise tests silently run with incomplete answers.
- `--ignore=template` in the pytest config keeps Copier's Jinja syntax out of
  test collection.

## Cross-Cutting Changes

Adding a new license choice touches all of:

1. `copier/questions/license.yml` — the `choices` list.
2. `template/` — a conditionally-named `LICENSE` file (verbatim license text;
   `.jinja` only if it interpolates answers).
3. `tests/test_licenses_and_readme.py` — `LICENSE_TYPES` and
   `LICENSE_SIGNATURES`; add to `STATIC_LICENSES` if the license text has no
   copyright line.
4. `tests/conftest.py` — the fallback license list in `copie_answers`.

Adding a new static file should also update `tests/test_static.py`.

## Style and Conventions

- Ruff governs Python: line length 120, single quotes, LF endings, Google
  docstrings, enforced import sorting. Prefer `just format` over hand-fixing.
- pyrefly runs in strict mode over `tests/`; keep full type annotations and
  import pytest-copie types under `TYPE_CHECKING`.
- rumdl governs Markdown with an 88-column limit (`MD013`), excluding code
  blocks and tables.
- `pyproject.toml` is formatted by pyproject-fmt; do not hand-reformat it.
- Commit messages follow Conventional Commits (`feat:`, `fix:`, `ci:`,
  `chore:`, ...).
- CI runs `just ci` via GitHub Actions on Python 3.12–3.15.

## Gotchas

- Files under `template/` are Copier/Jinja payload, not live config — edits
  affect generated projects, never this repo's own tooling.
- The `check-yaml` pre-commit hook excludes `copier.yml` because its
  multi-document `!include` syntax is not plain YAML.
- Jinja expressions in question defaults, `help`, and `validator` strings are
  evaluated by Copier; keep them compatible with Copier 9+.
