"""Package a checked v6 build for Cloudflare Pages Direct Upload."""

import argparse
import base64
import hashlib
import re
from pathlib import Path

from check_build_v6 import main as check_build


ASSETS = (
    "index.html",
    "data/loops.json",
    "data/excluded.json",
    "data/excluded_loops.json",
    "data/prelim.json",
)
PRIVATE_TEXT = re.compile(
    r"[\w.+%-]+@[\w.-]+\.[a-z]{2,}|[a-z]:[/\\]+users[/\\]+|"
    r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
    re.I,
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    if not check_build(args.source):
        parser.exit(1, "Build validation failed.\n")

    assets = {name: (args.source / name).read_bytes() for name in ASSETS}
    for name, data in assets.items():
        if PRIVATE_TEXT.search(data.decode("utf-8")):
            parser.exit(1, f"Review possible private content in {name}.\n")

    page = assets["index.html"].decode("utf-8").replace("\r\n", "\n").replace("\r", "\n")
    scripts = re.findall(r"<script>(.*?)</script>", page, re.S)
    if not scripts or len(scripts) != len(re.findall(r"<script\b", page, re.I)):
        parser.exit(1, "Review script elements before generating the CSP.\n")
    hashes = [
        "'sha256-" + base64.b64encode(hashlib.sha256(script.encode("utf-8")).digest()).decode("ascii") + "'"
        for script in scripts
    ]
    policy = "; ".join((
        "default-src 'none'",
        "script-src " + " ".join(hashes),
        "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com",
        "font-src https://fonts.gstatic.com",
        "img-src 'self' data:",
        "connect-src 'self'",
        "base-uri 'none'",
        "form-action 'none'",
        "frame-ancestors 'none'",
    ))
    headers = (
        "/*\n"
        f"  Content-Security-Policy: {policy}\n"
        "  X-Content-Type-Options: nosniff\n"
        "  X-Frame-Options: DENY\n"
        "  Referrer-Policy: no-referrer\n"
        "  Permissions-Policy: camera=(), microphone=(), geolocation=()\n"
        "  Strict-Transport-Security: max-age=31536000\n"
        "  Cache-Control: no-cache\n"
    )
    args.destination.mkdir()
    (args.destination / "data").mkdir()
    for name, data in assets.items():
        (args.destination / name).write_bytes(data)
    (args.destination / "_headers").write_text(headers, encoding="utf-8", newline="\n")
    (args.destination / "404.html").write_text(
        '<!doctype html><html lang="zh-Hant"><meta charset="utf-8">'
        '<title>找不到頁面</title><h1>找不到頁面</h1><a href="/">回到首頁</a></html>\n',
        encoding="utf-8",
    )
    print(args.destination.resolve())


if __name__ == "__main__":
    main()
