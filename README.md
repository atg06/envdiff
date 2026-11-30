# envdiff

Compare .env files and report missing or extra keys.

Zero dependencies, Python 3.9+.

## Install

```
pip install .
```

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
