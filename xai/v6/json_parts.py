"""Deterministic, ordered JSON parts for the static site's large public datasets."""
from collections.abc import Iterator, Mapping
from hashlib import sha256
import json
from pathlib import Path
import re
import stat


MAX_BYTES = 1_500_000
DATASETS = ("loops.json", "candidates.json", "candidate_abstracts_zh.json")
PART = re.compile(r"data/parts/(loops|candidates|candidate_abstracts_zh)-[0-9a-f]{16}\.json")


def _encode(value) -> bytes:
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode("utf-8")


def _objects(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("Duplicate object key in public dataset")
    return result


def _payloads(data) -> Iterator[bytes]:
    if isinstance(data, list):
        left, right = b"[", b"]"
        entries = (_encode(row) for row in data)
    elif isinstance(data, dict):
        left, right = b"{", b"}"
        entries = (_encode(k) + b":" + _encode(v) for k, v in data.items())
    else:
        raise ValueError("Expected a JSON array or object")
    batch = bytearray(left)
    for entry in entries:
        if len(entry) + 2 > MAX_BYTES:
            raise ValueError("One entry exceeds the maximum JSON part size")
        if len(batch) > 1 and len(batch) + len(entry) + 2 > MAX_BYTES:
            yield bytes(batch) + right
            batch = bytearray(left)
        if len(batch) > 1:
            batch.extend(b",")
        batch.extend(entry)
    yield bytes(batch) + right


def part_blobs(name: str, raw: bytes) -> Iterator[tuple[str, bytes]]:
    """Plan all paths and exact bytes from one complete input, without filesystem I/O."""
    if name not in DATASETS:
        raise ValueError(f"Unsupported dataset: {name}")
    if len(raw) <= MAX_BYTES:
        yield "data/" + name, raw
        return
    data = json.loads(raw, object_pairs_hook=_objects)
    for payload in _payloads(data):
        short = sha256(payload).hexdigest()[:16]
        yield f"data/parts/{name[:-5]}-{short}.json", payload


def _check_path(path: Path):
    meta = path.lstat()
    if stat.S_ISLNK(meta.st_mode) or getattr(meta, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
        raise ValueError(f"Link or reparse point: {path}")


def write_parts(data_dir: Path, name: str) -> list[str]:
    """Write only new parts, leaving the original asset and previous builds intact."""
    if name not in DATASETS:
        raise ValueError(f"Unsupported dataset: {name}")
    data_dir = Path(data_dir)
    _check_path(data_dir)
    _check_path(data_dir / name)
    result = []
    for path, payload in part_blobs(name, (data_dir / name).read_bytes()):
        result.append(path)
        if path == "data/" + name:
            continue
        folder = data_dir / "parts"
        folder.mkdir(exist_ok=True)
        _check_path(folder)
        target = folder / Path(path).name
        try:
            with target.open("xb") as fp:
                fp.write(payload)
        except FileExistsError:
            _check_path(target)
            if target.read_bytes() != payload:
                raise ValueError(f"Existing part differs from its expected content: {path}")
    return result


def verify_parts(originals: Mapping[str, bytes], hashes: Mapping[str, str], pages: list[str]) -> None:
    """Validate the entire parts tree and ordered references against the eight-asset build."""
    actual = {path: digest for path, digest in hashes.items() if path.startswith("data/parts/")}
    if not actual and not any("data/parts/" in page for page in pages):
        return  # legacy full-file build
    expected = {}
    for name in DATASETS:
        ordered = []
        for path, payload in part_blobs(name, originals[name]):
            if PART.fullmatch(path):
                ordered.append(path)
                expected[path] = sha256(payload).hexdigest()
        # A single dataset can occur in both the embedded and standalone search.
        referenced = False
        for page in pages:
            refs = [m[0] for m in PART.finditer(page) if m[1] == name[:-5]]
            if refs and (not ordered or refs != ordered * (len(refs) // len(ordered))):
                raise ValueError(f"Missing, stale or out-of-order part references for {name}")
            referenced = referenced or bool(refs)
        if ordered and not referenced:
            raise ValueError(f"No page references the JSON parts for {name}")
    if actual != expected:
        bad = sorted(k for k in set(actual) | set(expected) if actual.get(k) != expected.get(k))
        raise ValueError(f"Missing, altered or unexpected JSON parts: {bad[:5]}")
