"""Check the LAB06 weekly intake. The Codex app starts the actual work."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tomllib

ROOT = Path(__file__).resolve().parents[1]
GUIDE = ROOT / "handoff/lab06/CODEX_WEEKLY.md"
HOST = ROOT / "handoff/fulltext_cache"
JOB = "XAI2 每週論文更新與裁定"


def check_schedule(folder=None, root=ROOT):
    """Read the registered local job. This never creates or triggers an automation."""
    if folder is None:
        folder = Path(os.environ.get("CODEX_HOME", Path.home() / ".codex")) / "automations"
    matches = []
    for file in folder.glob("*/automation.toml"):
        with file.open("rb") as stream:
            entry = tomllib.load(stream)
        if entry.get("name") == JOB and entry.get("status") == "ACTIVE":
            matches.append(entry)
    if len(matches) != 1:
        raise RuntimeError(f"預期啟用一個 XAI2 每週排程，實際 {len(matches)} 個。")
    job = matches[0]
    cwds = job.get("cwds", [])
    if (job.get("kind") != "cron" or job.get("execution_environment") != "local" or
            not cwds or Path(cwds[0]).resolve() != root.resolve()):
        raise RuntimeError("每週任務的主機或工作區不符。")
    rule = dict(part.split("=", 1) for part in job.get("rrule", "").removeprefix("RRULE:").split(";") if "=" in part)
    if (rule.get("FREQ") != "WEEKLY" or rule.get("BYDAY") != "MO" or
            rule.get("BYHOUR", "").lstrip("0") != "9" or rule.get("BYMINUTE") not in {"0", "00"} or
            rule.get("INTERVAL", "1") != "1" or rule.get("BYSECOND", "0") not in {"0", "00"}):
        raise RuntimeError("每週任務時間與週一 09:00 不符。")
    return dict(name=JOB, status="ACTIVE", local_time="Monday 09:00", host=root.name)


def cli():
    path = shutil.which("codex.exe" if os.name == "nt" else "codex")
    if path:
        return Path(path)
    # A packaged Windows app is not always on the PATH of another desktop app.
    if os.name == "nt":
        ps = Path(os.environ["SystemRoot"]) / "System32/WindowsPowerShell/v1.0/powershell.exe"
        result = subprocess.run([str(ps), "-NoProfile", "-NonInteractive", "-Command",
            "(Get-AppxPackage -Name OpenAI.Codex | Select-Object -First 1).InstallLocation"],
            capture_output=True, timeout=30, check=True)
        folder = result.stdout.decode("utf-8", "replace").strip()
        if folder and Path(folder).is_absolute():
            path = Path(folder) / "app/resources/codex.exe"
            if path.is_file():
                return path
    raise RuntimeError("找不到 Codex CLI，未開始本次更新。")


def check_release(root=ROOT):
    """Check the locally published snapshot against the Pages receipt, without a network request."""
    text = (root / "ai_search/search.py").read_text(encoding="utf-8-sig")
    ref = re.search(r'^PUBLISHED\s*=\s*"((?:kb/results/)[A-Za-z0-9_]+/production/)"', text, re.M)
    if not ref:
        raise RuntimeError("找不到 PUBLISHED 正式建置。")
    site = root / ref.group(1)
    try:
        receipt = json.loads((site.parent / "pages_receipt.json").read_bytes())
    except (OSError, ValueError) as exc:
        raise RuntimeError("正式建置缺少可讀的 Pages 回執。") from exc
    if not isinstance(receipt, dict) or not re.fullmatch("[a-f0-9]{40}", str(receipt.get("commit", ""))):
        raise RuntimeError("發布回執的 commit 格式不符。")
    hashes = receipt.get("verified_assets")
    files = ["index.html", "candidates.html", "kb/manifest.json", "data/loops.json",
             "data/candidates.json", "data/candidate_abstracts_zh.json", "data/citations.json",
             "data/excluded.json", "data/excluded_loops.json", "data/prelim.json", "data/venue_rank.json"]
    for name in files:
        path = site / name
        if not path.is_file() or not isinstance(hashes, dict):
            raise RuntimeError(f"缺少已驗證的發布檔案 {name}")
        with path.open("rb") as stream:
            sha = hashlib.file_digest(stream, "sha256").hexdigest()
        if hashes.get(name) != sha:
            raise RuntimeError(f"本機發布檔案與回執不符 {name}")
    return dict(build=site.parent.name, commit=receipt["commit"], verified_assets=len(files))


def check_host():
    if not GUIDE.is_file() or not HOST.is_dir() or not (ROOT / "kb/results/discovery.sqlite3").is_file():
        raise RuntimeError("找不到主機交接、原文快取或檢索庫，請勿在 workspace 複本執行。")
    exe = cli()
    def check(*args):
        return subprocess.run([str(exe), *args], cwd=ROOT, stdin=subprocess.DEVNULL,
                              capture_output=True, timeout=40)
    version = check("--version")
    if version.returncode:
        raise RuntimeError("無法確認 Codex CLI 版本。")
    if check("login", "status").returncode:
        raise RuntimeError("Codex 尚未登入，請由擁有者完成登入。")
    print(json.dumps(dict(preflight="ok", cli=version.stdout.decode().strip(),
                          host=ROOT.name, login=True), ensure_ascii=False), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("check", "run"))
    args = parser.parse_args()
    if args.action == "run":
        # A stale launcher must never start a second review alongside the local task.
        print("XAI2 每週更新已由 Codex 原生排程接手。舊入口已停用，未啟動工作。")
        return
    check_host()
    print(json.dumps(check_schedule(), ensure_ascii=False))
    print(json.dumps(check_release(), ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except (RuntimeError, OSError, ValueError, subprocess.SubprocessError) as exc:
        print(f"XAI2_WEEKLY_INCOMPLETE {exc}", file=sys.stderr)
        sys.exit(1)
