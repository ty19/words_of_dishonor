# Words of Dishonor

This repository contains the game project and supporting verification scripts.

## Python development environment

Install Python with `pacman` if it is not already available:

```bash
sudo pacman -S python
```

This project uses `pip` with the package metadata in `scripts/pyproject.toml`.
It does not use a `requirements.txt` file. Runtime dependencies such as Click
are declared in `[project.dependencies]`; development tools such as pytest and
Black are declared in the `dev` optional-dependency group.

Python includes the `venv` module for creating an isolated development
environment. From the repository root, create and activate a project-local
environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

When the environment is active, `python` and `pip` use the isolated copies in
`.venv`. Upgrade `pip`, then install the analysis tools and their development
dependencies:

```bash
python -m pip install --upgrade pip
python -m pip install -e './scripts[dev]'
```

In a new shell, reactivate the existing environment before working with the
scripts:

```bash
source .venv/bin/activate
```

Re-run the editable-install command after changing dependencies in
`scripts/pyproject.toml`.

To leave the environment, run:

```bash
deactivate
```

## Verification scripts

The `scripts/` directory contains small, focused scripts used to verify
specific aspects of the game. It is a self-contained Python subproject because
this repository may also contain non-Python projects in the future.

Its directory structure is:

```text
scripts/
├── pyproject.toml                 # Python package and development tools
├── bonus_points.py                # Thin Click command-line entry point
├── config/                        # Editable game and analysis settings
├── src/words_of_dishonor/         # Reusable dictionary/scoring logic
└── tests/                         # Pytest unit and integration tests
```

Put reusable behavior in `scripts/src/words_of_dishonor/`, not directly in a
command-line script. Scripts such as `bonus_points.py` should only parse input,
compose library operations, and present results. Keep experimental game data in
JSON under `scripts/config/`, and add corresponding tests under `scripts/tests/`.

### Bonus-point analysis

The bonus-point script calculates the average pre-bonus score of constructible
words of the configured length and recommends a whole-number bonus:

```bash
python scripts/bonus_points.py
```

The default settings—including the dictionary, word length, hand size, letter
counts, and letter values—are in `scripts/config/game.json`. Use another config
without changing the default:

```bash
python scripts/bonus_points.py --config path/to/game.json
```

Frequently changed settings can also be overridden on the command line:

```bash
python scripts/bonus_points.py \
  --word-length 8 \
  --dealt-cards 7 \
  --default-wilds 1 \
  --deck-wilds 2 \
  --letter-count E=7 \
  --letter-value Q=4
```

Run `python scripts/bonus_points.py --help` for every available override.
The command-line interface is implemented with Click.

### Tests and formatting

Run the test suite from the repository root:

```bash
pytest scripts/tests
```

Format the Python project with Black and verify that no formatting changes are
needed:

```bash
black scripts
black --check scripts
```
