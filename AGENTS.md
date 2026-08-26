# Repository guidance

Read the README's **Verification scripts** section before changing Python
analysis code. It documents the current layout, setup, commands, and extension
conventions.

- Treat `scripts/` as a self-contained Python subproject; its package metadata
  and dependencies belong in `scripts/pyproject.toml`. Use its `dev` extra for
  test and formatting tools; do not add a parallel `requirements.txt`.
- Put reusable behavior in `scripts/src/words_of_dishonor/` and keep top-level
  scripts as thin Click command-line entry points.
- Store adjustable game and analysis data in JSON under `scripts/config/`
  instead of hard-coding experimental parameters in scripts.
- Add unit and integration coverage under `scripts/tests/` for Python changes.
- From the repository root, format with `black scripts`, verify with
  `black --check scripts`, and run `pytest scripts/tests` before finishing.
