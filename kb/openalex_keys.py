"""OpenAlex API keys: read from .secrets/openalex_keys.txt (one per line) and OPENALEX_API_KEY; rotate when a key's daily budget is used up.
Key values are never printed."""
import os
from pathlib import Path

FILE = Path(__file__).resolve().parents[1] / ".secrets" / "openalex_keys.txt"


def load():
    keys = []
    if FILE.exists():
        for line in FILE.read_text(encoding="utf-8-sig").splitlines():
            line = line.strip()
            if line and not line.startswith("#"):
                keys.append(line)
    env = os.environ.get("OPENALEX_API_KEY", "").strip()
    if env:
        keys.append(env)
    return list(dict.fromkeys(keys))


KEYS = load()
_pos = 0


def current():
    return KEYS[_pos] if _pos < len(KEYS) else ""


def rotate():
    """Move to the next key. False when none is left."""
    global _pos
    if _pos + 1 < len(KEYS):
        _pos += 1
        print("OpenAlex key %d of %d exhausted, switching to the next" % (_pos, len(KEYS)), flush=True)
        return True
    return False
