"""Run one Codex intake from the host. No timer, schedule, or background worker."""
import argparse
import hashlib
import json
import os
import re
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from contextlib import contextmanager

ROOT = Path(__file__).resolve().parents[1]
GUIDE = ROOT / "handoff/lab06/CODEX_WEEKLY.md"
HOST = ROOT / "handoff/fulltext_cache"
MARKER = "XAI2_CODEX_INTAKE"
PROMPT = """你是本次 XAI2 每週更新的 Codex 執行者。請在目前的主機工作區直接完成一次更新。
先讀 AGENTS.md、.agents/skills/xai-intake/SKILL.md、handoff/lab06/CODEX_WEEKLY.md 及最新交接。
依授權自行裁定每週疑義並留下證據。查游標、既有批次和發布回執後接續，避免重複。
不再啟動 weekly_codex.py 或其他代理，不更改排程。不得繞過權限或驗證。
未通過 QA 不發布。依流程回報檢索、本次變更、裁定、QA、發布回執及後續同步。
以繁體中文簡要回報，不含任何憑證、私人資訊或內部原文。最後一行單獨寫
XAI2_WEEKLY_DONE（所有必要步驟完成，含查證無新資料的情形）或 XAI2_WEEKLY_INCOMPLETE。
"""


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
    help_result = check("exec", "--help")
    if version.returncode or help_result.returncode or not all(
        flag in help_result.stdout for flag in (b"--no-subagents", b"--skip-git-repo-check",
                                               b"--output-last-message", b"--cd")):
        raise RuntimeError("Codex CLI 缺少本次需要的功能。")
    if check("login", "status").returncode:
        raise RuntimeError("Codex 尚未登入，請由擁有者完成登入。")
    print(json.dumps(dict(preflight="ok", cli=version.stdout.decode().strip(),
                          host=ROOT.name, login=True), ensure_ascii=False), flush=True)
    return exe


@contextmanager
def single_run():
    key = hashlib.sha256(os.path.normcase(str(ROOT)).encode()).hexdigest()[:24]
    # OS locks release on process exit, even after interruption.
    path = Path(tempfile.gettempdir()) / ("xai-weekly-" + key + ".lock")
    with path.open("a+b") as handle:
        if not handle.tell():
            handle.write(b"1")
            handle.flush()
        handle.seek(0)
        try:
            if os.name == "nt":
                import msvcrt
                msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as exc:
            raise RuntimeError("無法取得本週更新鎖。請先確認已有執行中的工作。") from exc
        yield


def execute(exe):
    if os.environ.get(MARKER) or os.environ.get("CODEX_THREAD_ID"):
        raise RuntimeError("Codex 對話應直接依交接執行，不再啟動另一個執行者。")
    with single_run(), tempfile.TemporaryDirectory(prefix="xai-weekly-report-") as tmp:
        report = Path(tmp) / "result.txt"
        args = [str(exe), "exec", "--cd", str(ROOT), "--skip-git-repo-check",
                "--no-subagents", "--output-last-message", str(report), "-"]
        proc = subprocess.run(args, cwd=ROOT, input=PROMPT.encode("utf-8"),
                              env={**os.environ, MARKER: "1", "PYTHONUTF8": "1"},
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if not report.is_file():
            raise RuntimeError(f"Codex 沒有回傳結果，退出碼 {proc.returncode}。檢查本機執行紀錄後再接續。")
        result = report.read_text(encoding="utf-8-sig").strip()
        print(result, flush=True)
        if proc.returncode or not result or result.splitlines()[-1].strip() != "XAI2_WEEKLY_DONE":
            raise RuntimeError("本次未確認完成。請從最後一筆批次、交接與發布回執接續。")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("check", "run"))
    args = parser.parse_args()
    exe = check_host()
    if args.action == "run":
        execute(exe)
    print(json.dumps(check_release(), ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except (RuntimeError, OSError, subprocess.SubprocessError) as exc:
        print(f"XAI2_WEEKLY_INCOMPLETE {exc}", file=sys.stderr)
        sys.exit(1)
