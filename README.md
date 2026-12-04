# envdiff

Compare .env files and report missing or extra keys.

Zero dependencies, Python 3.9+.

## Install

```sh
pip install git+https://github.com/atg06/envdiff
```

Or from a clone: `git clone https://github.com/atg06/envdiff && cd envdiff && pip install .`

> **Install only from this GitHub repository.** We have no PyPI account, so `envdiff` is not on PyPI. A package with the same name there is not ours; do not use `pip install envdiff`.

## Usage

```
envdiff .env.example .env
```

Prints `MISSING`, `EMPTY` and `EXTRA` keys. Values are never printed. Exit code 1 if keys are missing, 2 on file errors.

## Development

```
python -m unittest discover -s tests
```

Pull requests are welcome.

## License

MIT
