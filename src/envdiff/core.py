from __future__ import annotations

import re

_INLINE_COMMENT = re.compile(r"(?:^|\s+)#.*$")


def parse_env(text: str) -> dict:
    """Parse KEY=VALUE lines. Ignores comments, blank lines and 'export '."""
    out = {}
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        i += 1
        if not line or line.startswith("#"):
            continue
        if line[:6] == "export" and line[6:7].isspace():
            line = line[6:].lstrip()
        if "=" not in line:
            continue
        key, _, value = line.partition("=")
        value = value.strip()
        q = value[:1]
        if q in ("\"", "'") and q not in value[1:]:
            # Quoted value spanning several lines (e.g. a PEM key): consume up to
            # the closing quote so its lines are not read as keys. If the quote
            # is never closed, keep the old single-line behaviour.
            for j in range(i, len(lines)):
                if q in lines[j]:
                    value = "\n".join([value] + lines[i:j + 1]).strip()
                    i = j + 1
                    break
        if q in ("\"", "'") and q in value[1:]:
            # Quoted: keep what is inside the quotes, drop a trailing comment.
            value = value[1:value.index(q, 1)]
        else:
            # Unquoted: '#' at the start or after whitespace starts a comment,
            # so 'KEY= # todo' is empty, as in python-dotenv and docker compose.
            value = _INLINE_COMMENT.sub("", value)
        out[key.strip()] = value
    return out


def compare(reference: dict, target: dict):
    """Return (missing_in_target, extra_in_target, empty_in_target) as sorted lists."""
    missing = sorted(set(reference) - set(target))
    extra = sorted(set(target) - set(reference))
    empty = sorted(k for k in set(reference) & set(target) if target[k] == "" and reference[k] != "")
    return missing, extra, empty
