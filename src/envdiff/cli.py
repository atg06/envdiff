import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import compare, parse_env


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="envdiff", description="Compare a reference .env (e.g. .env.example) with a real one. Values are never printed.")
    p.add_argument("reference")
    p.add_argument("target")
    p.add_argument("--json", action="store_true", help="print the result as JSON (key names only)")
    p.add_argument("--version", action="version", version=f"envdiff {__version__}")
    args = p.parse_args(argv)
    try:
        # utf-8-sig strips a leading BOM so it does not end up in the first key.
        # Undecodable bytes (e.g. a Latin-1 value) are replaced instead of
        # crashing; values are never printed, only compared for emptiness.
        ref = parse_env(Path(args.reference).read_text(encoding="utf-8-sig", errors="replace"))
        tgt = parse_env(Path(args.target).read_text(encoding="utf-8-sig", errors="replace"))
    except OSError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    missing, extra, empty = compare(ref, tgt)
    if args.json:
        print(json.dumps({"missing": missing, "empty": empty, "extra": extra}, indent=2))
        return 1 if missing else 0
    for k in missing:
        print(f"MISSING  {k}")
    for k in empty:
        print(f"EMPTY    {k}")
    for k in extra:
        print(f"EXTRA    {k}")
    if not (missing or extra or empty):
        print("OK: files match")
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
