# envdiff

Compare .env files and report missing or extra keys.

Zero dependencies, Python 3.10+.

## Install

```sh
pip install git+https://github.com/atg06/envdiff
```

Or from a clone: `git clone https://github.com/atg06/envdiff && cd envdiff && pip install .`

> **Install only from this GitHub repository.** We have no PyPI account, so `envdiff` is not on PyPI. A package with the same name there is not ours; do not use `pip install envdiff`.

## Usage

```
envdiff .env.example .env
envdiff --json .env.example .env   # {"missing": [...], "empty": [...], "extra": [...]}
```

Example output:

```
MISSING  DATABASE_URL
EMPTY    API_KEY
EXTRA    DEBUG
```

Prints `MISSING`, `EMPTY` and `EXTRA` keys. Values are never printed. A value that is only a comment (`API_KEY= # todo`) counts as empty. Exit code 1 if keys are missing, 2 on file errors.

## Development

```
python -m unittest discover -s tests
```

Pull requests are welcome.

## License

Apache-2.0

Previously released under MIT; since 2026-12-17 licensed under Apache-2.0.
