"""Resume remaining backfill batches: 4 review lanes + 1 ordered release lane.

Usage: python -X utf8 -B kb/resume_backfill_driver.py [--lanes 4] [--first b075] [--last b217]
Stops all lanes when STOP file (kb/results/backfill/DRIVER_STOP) exists or a Codex
usage-limit message appears in a runner log. Appends one line to the handoff after
each verified Pages receipt.
"""
import argparse, json, os, re, subprocess, sys, threading, time
from datetime import datetime, timezone, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
TEMP = Path(os.environ.get("TEMP") or __import__("tempfile").gettempdir())
BACK = ROOT / "kb/results/backfill"
PAR = ROOT / "kb/results/backfill_parallel"
STOP = BACK / "DRIVER_STOP"
LOG = BACK / "driver.log"
HANDOFF = ROOT / "handoff/HANDOFF_KB_2026-12-05.md"
TW = timezone(timedelta(hours=8))
QUOTA = re.compile(r"usage limit|rate limit|quota|insufficient_quota|429", re.I)
lock = threading.Lock()


def log(msg):
    line = f"{datetime.now(TW):%m-%d %H:%M:%S} {msg}"
    with lock:
        with LOG.open("a", encoding="utf-8") as f:
            f.write(line + "\n")
        print(line, flush=True)


def stopped():
    return STOP.exists()


def done(b):
    for p in (BACK / b / "progress.json", PAR / b / b / "progress.json"):
        try:
            if json.loads(p.read_text(encoding="utf-8")).get("complete"):
                return True
        except (OSError, ValueError):
            pass
    return False


def published(b):
    return (BACK / b / "release/pages_receipt.json").exists()


def review(b):
    out = PAR / b
    for attempt in range(3):
        if stopped() or done(b):
            return
        cmd = [sys.executable, "-X", "utf8", "-B", "kb/run_backfill.py", "--batch", b,
               "--local-only", "--out", str(out)]
        if out.exists():
            cmd[cmd.index("--out"):cmd.index("--out")] = ["--reuse-reader-checkpoints", b]
        logf = TEMP / f"xai-{b}-driver.log"
        log(f"review start {b} attempt {attempt + 1}")
        with logf.open("a", encoding="utf-8") as f:
            rc = subprocess.run(cmd, stdout=f, stderr=subprocess.STDOUT).returncode
        tail = logf.read_text(encoding="utf-8", errors="replace")[-4000:]
        if done(b):
            log(f"review complete {b}")
            return
        if QUOTA.search(tail):
            log(f"quota signal in {b}; stopping all lanes")
            STOP.write_text(f"quota signal in {b}\n", encoding="utf-8")
            return
        log(f"review exit {b} rc={rc}; see {logf}")
    log(f"review gave up {b} after 3 attempts")


def lane(queue):
    while not stopped():
        with lock:
            if not queue:
                return
            b = queue.pop(0)
        review(b)


def append_handoff(b, n_pub):
    r = json.loads((BACK / b / "release/pages_receipt.json").read_text(encoding="utf-8"))
    stats = ""
    try:
        counts = {}
        for line in (BACK / b / "decisions.jsonl").read_text(encoding="utf-8").splitlines():
            if line.strip():
                d = json.loads(line)
                k = d.get("disposition") or d.get("decision") or d.get("status")
                counts[k] = counts.get(k, 0) + 1
        stats = f"判定統計 {json.dumps(counts, ensure_ascii=False)}。"
    except (OSError, ValueError):
        pass
    text = (f"\n第 {b[1:]} 批 GitHub Pages 已驗證，提交 {r.get('commit')}，"
            f"{stats}累計 {n_pub:,}/8,650 篇已發布（自動續跑程式 {datetime.now(TW):%Y-%m-%d %H:%M}）。\n")
    with HANDOFF.open("a", encoding="utf-8") as f:
        f.write(text)


def release(batches):
    for b in batches:
        if published(b):
            continue
        while not stopped() and not done(b):
            time.sleep(20)
        if stopped():
            return
        script = TEMP / f"xai-backfill-release-{b}.ps1"
        log(f"release start {b}")
        logf = TEMP / f"xai-{b}-release-driver.log"
        with logf.open("a", encoding="utf-8") as f:
            rc = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(script)],
                                stdout=f, stderr=subprocess.STDOUT).returncode
        if rc != 0 or not published(b):
            log(f"release FAILED {b} rc={rc}; see {logf}; release lane halted")
            STOP.write_text(f"release failed {b}\n", encoding="utf-8")
            return
        n = sum(1 for p in BACK.glob("b*/release/pages_receipt.json")) * 40
        append_handoff(b, n)
        log(f"release verified {b}; ~{n} papers published")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lanes", type=int, default=4)
    ap.add_argument("--first", default="b075")
    ap.add_argument("--last", default="b217")
    a = ap.parse_args()
    lo, hi = int(a.first[1:]), int(a.last[1:])
    batches = [f"b{n:03d}" for n in range(lo, hi + 1)]
    queue = [b for b in batches if not done(b)]
    log(f"driver start; review queue {len(queue)}: {queue[:6]}...")
    ts = [threading.Thread(target=lane, args=(queue,)) for _ in range(a.lanes)]
    ts.append(threading.Thread(target=release, args=(batches,)))
    for t in ts:
        t.start()
    for t in ts:
        t.join()
    log("driver exit")


if __name__ == "__main__":
    main()
