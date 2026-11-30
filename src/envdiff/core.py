from __future__ import annotations


def parse_env(text: str) -> dict:
    """Parse KEY=VALUE lines. Ignores comments, blank lines and 'export '."""
    out = {}
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("export "):
            line = line[7:].lstrip()
        if "=" not in line:
            continue
        key, _, value = line.partition("=")
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        out[key.strip()] = value
    return out


def compare(reference: dict, target: dict):
    """Return (missing_in_target, extra_in_target, empty_in_target) as sorted lists."""
    missing = sorted(set(reference) - set(target))
    extra = sorted(set(target) - set(reference))
    empty = sorted(k for k in set(reference) & set(target) if target[k] == "" and reference[k] != "")
    return missing, extra, empty
