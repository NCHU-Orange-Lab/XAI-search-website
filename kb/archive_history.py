"""Compress history folders of the workspace into zip files, verify them, and move the originals out (reversibly).

    python -X utf8 -B kb/archive_history.py plan                 # list the units; check them against KEEP; nothing is written
    python -X utf8 -B kb/archive_history.py pack                 # write the zips and their SHA-256 manifests (originals untouched)
    python -X utf8 -B kb/archive_history.py verify               # read every member back and compare with the manifest and the source
    python -X utf8 -B kb/archive_history.py quarantine           # move the originals to QUARANTINE (same drive, so it is a rename)
    python -X utf8 -B kb/archive_history.py unquarantine         # move them back (rollback; unavailable since the
                                                                 # quarantine folder was deleted on 2026-12-16)
    python -X utf8 -B kb/archive_history.py restore <zip|all>    # extract a zip back to its folder, checking every SHA-256

Units and KEEP were decided on 2026-12-16 from four independent sweeps of every program, scheduled job and instruction
that reads or writes the workspace (see handoff/ARCHIVE_INDEX.md). Paths in KEEP are read or written by a current
workflow and must stay in place; `plan` refuses to run if a unit would contain one. handoff/fulltext_cache is never
touched (add-only by project rule).

Each zip holds the unit's files with their paths relative to the zip's folder, so extracting a zip into the folder it
sits in recreates the original layout. A manifest per zip (handoff/archive_manifests/*.tsv.gz: member, size, SHA-256,
mtime) records every file; handoff/archive_manifests/index.json lists the units and their state.
"""
import argparse
import gzip
import hashlib
import json
import os
import shutil
import sys
import time
import zipfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
QUARANTINE = ROOT.parent / "XAI2_quarantine_20261216"
MANIFESTS = ROOT / "handoff" / "archive_manifests"
INDEX = MANIFESTS / "index.json"
R24 = "handoff/checks/r24_read"
RR = f"{R24}/review_remaining_2026-12-03"
SITE = "handoff/checks/r26_site"

# read or written by a current workflow (site build, weekly intake, publish, citations and venue ranks, rules check,
# knowledge base, export, AI search scopes, preview configurations, current hand-over instructions)
KEEP = [
    f"{RR}/confidence_merge_trial_220/release_preview/translations", f"{R24}/rows", f"{R24}/final", f"{R24}/codex_logs/arxiv.lock",
    f"{R24}/RULE_DECISIONS_R24.md", "handoff/checks/r24_search", "handoff/checks/r23_code", "handoff/checks/r23_work",
    "handoff/checks/r25_agree", "handoff/checks/r25_recode", "handoff/checks/r22_scratch",
    f"{SITE}/loops_v6.json", f"{SITE}/citations.json", f"{SITE}/venue_rank.json", f"{SITE}/candidate_abstracts_supplement.json",
    f"{SITE}/rankings", f"{SITE}/archive_1214", f"{SITE}/build", f"{SITE}/build_rank",
    "kb/results/site_20261216_072456", "kb/results/site_20261216_015950", "kb/results/chrome_stream_1214",
    "kb/results/weekly", "kb/results/baseline", "handoff/fulltext_cache", "kb/research", "xai/data", "xai/v6", "xai/build_v6",
]


def children(rel, skip=()):
    base = ROOT / rel
    return sorted(p.name for p in base.iterdir() if p.name not in skip) if base.is_dir() else []


def units():
    """[(zip path, base folder, [entries relative to base])] - all paths relative to the workspace."""
    out = []
    trials = sorted((int(n.rsplit("_", 1)[1]), n) for n in children(RR) if n.startswith("confidence_merge_trial_") and n.rsplit("_", 1)[1].isdigit())
    for lo in range(1, 220, 20):
        hi = min(lo + 19, 219)
        names = [n for k, n in trials if lo <= k <= hi]
        if names:
            out.append((f"{RR}/confidence_merge_trial_{lo:03d}-{hi:03d}.zip", RR, names))
    t220 = "confidence_merge_trial_220"
    entries = [f"{t220}/{n}" for n in children(f"{RR}/{t220}", skip={"release_preview"})]
    entries += [f"{t220}/release_preview/{n}" for n in children(f"{RR}/{t220}/release_preview", skip={"translations"})]
    out.append((f"{RR}/{t220}_except_translations.zip", RR, entries))
    out.append((f"{RR}/review_remaining_other_items.zip", RR, [n for n in children(RR) if not (n.startswith("confidence_merge_trial_") and n.rsplit("_", 1)[1].isdigit()) and not n.endswith(".zip")]))
    for n in ("rejudge_2026-12", "judge", "verify", "batches", "merge_in", "audit_2026-12"):
        out.append((f"{R24}/{n}.zip", R24, [n]))
    out.append((f"{R24}/codex_logs/codex_logs_archived.zip", f"{R24}/codex_logs", children(f"{R24}/codex_logs", skip={"arxiv.lock", "codex_logs_archived.zip"})))
    for n in ("build_audit15_2026-12-03", "build_candidate_expansion", "build_candidate_zh_2026-12-03", "build_candidates", "build_candidates_zh_preview",
              "build_loop_review_178_2026-12-03", "candidate_translation_review_2026-12-03", "github_candidate_release_710de4d385c1411aa98d8da0bdcabb32",
              "site_candidate_release"):
        out.append((f"{SITE}/{n}.zip", SITE, [n]))
    for n in ("site_20261214_060522", "site_20261214_064046", "site_20261214_080621", "site_20261215_004130", "site_20261215_014845",
              "site_20261215_154614", "site_20261215_194127", "chrome_1214", "judgment_1213", "backfill_parallel", "backfill", "resume_20261212", "formal15"):
        out.append((f"kb/results/{n}.zip", "kb/results", [n]))
    for n in ("backups", "releases", "trials", "legacy-v4", "design"):
        out.append((f"handoff/archive/{n}.zip", "handoff/archive", [n]))
    out.append(("xai/sites-xai-v6.zip", "xai", ["sites-xai-v6"]))
    return out


def manifest_path(zip_rel):
    return MANIFESTS / (zip_rel.replace("/", "__") + ".tsv.gz")


def files_of(base, entries):
    """Yield (member name, absolute path or None for an empty folder)."""
    for e in entries:
        p = ROOT / base / e
        if p.is_file():
            yield e, p
        elif p.is_dir():
            empty = True
            for dp, dn, fn in os.walk(p):
                dn.sort()
                if not dn and not fn:
                    yield Path(dp).relative_to(ROOT / base).as_posix() + "/", None
                for f in sorted(fn):
                    empty = False
                    q = Path(dp) / f
                    yield q.relative_to(ROOT / base).as_posix(), q
            if empty and not any(True for _ in p.iterdir()):
                pass


def check_plan(us):
    problems = []
    keep = [ROOT / k for k in KEEP]
    for z, base, entries in us:
        if not entries:
            problems.append(f"{z}: no entries")
        for e in entries:
            p = (ROOT / base / e).resolve()
            if not p.exists():
                problems.append(f"{z}: {base}/{e} does not exist")
            for k in keep:
                k = k.resolve()
                if p == k or k.is_relative_to(p) or p.is_relative_to(k):
                    problems.append(f"{z}: {base}/{e} overlaps KEEP {k.relative_to(ROOT).as_posix()}")
    for k in KEEP:
        if not (ROOT / k).exists():
            problems.append(f"KEEP path missing: {k}")
    return problems


def pack_one(args):
    z, base, entries = args
    dest = ROOT / z
    tmp = dest.with_suffix(".zip.partial")
    rows, raw = [], 0
    with zipfile.ZipFile(tmp, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6, allowZip64=True) as zf:
        for name, path in files_of(base, entries):
            if path is None:
                zf.writestr(zipfile.ZipInfo(name), b"")
                rows.append((name, -1, "", 0))
                continue
            st = path.stat()
            info = zipfile.ZipInfo.from_file(path, name)
            info.compress_type = zipfile.ZIP_DEFLATED
            h = hashlib.sha256()
            with open(path, "rb") as src, zf.open(info, "w", force_zip64=True) as out:
                for block in iter(lambda: src.read(1 << 20), b""):
                    h.update(block)
                    out.write(block)
            rows.append((name, st.st_size, h.hexdigest(), st.st_mtime_ns))
            raw += st.st_size
    os.replace(tmp, dest)
    MANIFESTS.mkdir(parents=True, exist_ok=True)
    with gzip.open(manifest_path(z), "wt", encoding="utf-8", newline="\n") as f:
        f.write("member\tsize\tsha256\tmtime_ns\n")
        for r in rows:
            f.write("\t".join(map(str, r)) + "\n")
    return {"zip": z, "base": base, "entries": entries, "files": sum(1 for r in rows if r[1] >= 0), "empty_dirs": sum(1 for r in rows if r[1] < 0),
            "bytes_raw": raw, "bytes_zip": dest.stat().st_size, "zip_sha256": file_sha(dest), "state": "packed"}


def file_sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def read_manifest(z):
    with gzip.open(manifest_path(z), "rt", encoding="utf-8") as f:
        next(f)
        return [(a, int(b), c, int(d)) for a, b, c, d in (line.rstrip("\n").split("\t") for line in f)]


def verify_one(u):
    z, base = u["zip"], u["base"]
    rows = {r[0]: r for r in read_manifest(z)}
    problems = []
    with zipfile.ZipFile(ROOT / z) as zf:
        names = [i.filename for i in zf.infolist()]
        if sorted(names) != sorted(rows):
            problems.append("member list differs from manifest")
        for info in zf.infolist():
            r = rows.get(info.filename)
            if r is None or r[1] < 0:
                continue
            h = hashlib.sha256()
            with zf.open(info) as m:
                for block in iter(lambda: m.read(1 << 20), b""):
                    h.update(block)
            if h.hexdigest() != r[2] or info.file_size != r[1]:
                problems.append(f"member {info.filename}: content differs")
    # the source must still match (it has not been moved yet when verify runs before quarantine)
    src = {n: p for n, p in files_of(base, u["entries"])}
    if (ROOT / base / u["entries"][0]).exists():
        if sorted(src) != sorted(rows):
            problems.append("source file list differs from manifest")
        for n, p in src.items():
            if p is not None and (p.stat().st_size != rows[n][1] or p.stat().st_mtime_ns != rows[n][3]):
                problems.append(f"source {n} changed since packing")
    if file_sha(ROOT / z) != u["zip_sha256"]:
        problems.append("zip file changed since packing")
    return z, problems


def load_index():
    return json.loads(INDEX.read_text(encoding="utf-8")) if INDEX.exists() else {"units": []}


def save_index(ix):
    MANIFESTS.mkdir(parents=True, exist_ok=True)
    tmp = INDEX.with_suffix(".tmp")
    tmp.write_text(json.dumps(ix, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    os.replace(tmp, INDEX)


def main():
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["plan", "pack", "verify", "quarantine", "unquarantine", "restore", "index-md"])
    ap.add_argument("target", nargs="?")
    ap.add_argument("--workers", type=int, default=6)
    a = ap.parse_args()
    if a.cmd in ("plan", "pack"):
        us = units()
        problems = check_plan(us)
        if problems:
            print("\n".join(problems))
            sys.exit(f"{len(problems)} problems; nothing was written")
        if a.cmd == "plan":
            tot_f = tot_b = 0
            for z, base, entries in us:
                fs = [p for _, p in files_of(base, entries) if p is not None]
                b = sum(p.stat().st_size for p in fs)
                tot_f += len(fs)
                tot_b += b
                print(f"{b / 1e9:7.3f} GB {len(fs):7d} files  {z}  ({len(entries)} entries)")
            print(f"{len(us)} zips, {tot_f} files, {tot_b / 1e9:.2f} GB; KEEP checked: {len(KEEP)} paths stay in place")
            return
        done = {u["zip"] for u in load_index()["units"]}
        todo = [u for u in us if u[0] not in done]
        t = time.time()
        ix = load_index()
        with ProcessPoolExecutor(a.workers) as ex:
            for r in ex.map(pack_one, todo):
                ix["units"].append(r)
                save_index(ix)
                print(f"packed {r['zip']}: {r['files']} files, {r['bytes_raw'] / 1e9:.2f} GB -> {r['bytes_zip'] / 1e9:.2f} GB  ({time.time() - t:.0f}s)", flush=True)
        return
    ix = load_index()
    if a.cmd == "index-md":
        what = {"confidence_merge_trial_": "第 24 輪補審的信心合併試跑快照（每份為一次完整試合併的輸入、輸出與報告）",
                "review_remaining_other_items": "補審期間的其他試跑、稽核、追蹤與腳本", "rejudge_2026-12": "第八至十批規則重判的逐篇工作檔",
                "judge": "第 24 輪裁判輸出", "verify": "第 24 輪核對輸出", "batches": "第 24 輪批次定義", "merge_in": "第 24 輪合併輸入",
                "audit_2026-12": "第 24 輪 5% 稽核", "codex_logs_archived": "第 24 輪 Codex 執行紀錄（arxiv.lock 留在原位）",
                "build_": "12-03 前後的網站試建置", "candidate_translation_review": "候選摘要譯文審查", "github_candidate_release": "候選頁的 GitHub 發布包",
                "site_candidate_release": "候選頁的發布包", "site_2026": "已被取代的正式建置（每份含 production/ 與發布紀錄）",
                "chrome_1214": "12-14 Chrome 實測時的建置", "judgment_1213": "12-13 爭議裁定的逐題紀錄與建置", "backfill_parallel": "歷史補審（b001–b217）平行批次的輸入、輸出與紀錄",
                "backfill": "歷史補審的批次紀錄", "resume_20261212": "補審續跑的檢查點與最終驗證", "formal15": "首批 15 篇正式資格試辦與舊站下架紀錄",
                "backups": "各輪規則修訂前、重判前、合併前備份", "releases": "歷史網站建置與第 32 版發布包", "trials": "合成測試、推導比較、誤合併輸出",
                "legacy-v4": "v4 CSV 與 Excel 匯出", "design": "舊分類設計、代號草案和當期待辦", "sites-xai-v6": "已下架的 ChatGPT Site 專案"}
        L = ["# 歷史資料壓縮索引（2026-12-16）", "",
             "下列資料夾已壓成 zip，放在原資料夾所在的位置。zip 內的路徑相對於 zip 所在的資料夾，所以交接文件中的連結 `<資料夾>/<路徑>` 對應到 `<資料夾>.zip` 內的同名成員"
             "（AI 搜尋以 `<zip 路徑>!<成員路徑>` 表示）。每個檔案的大小、SHA-256 與修改時間記在 `handoff/archive_manifests/` 的 `.tsv.gz`。", "",
             "還原單一 zip：`python -X utf8 -B kb/archive_history.py restore <zip 路徑>`；全部還原：`... restore all`。還原時逐檔核對 SHA-256，"
             "遇到內容不同的既有檔案會停下。", "",
             "仍被網站建置、每週收錄、發布、引用數與分級、規則檢查、知識庫、匯出、AI 搜尋或現行交接指令讀寫的路徑都留在原位，清單見 `kb/archive_history.py` 的 `KEEP`。"
             "論文全文快取 `handoff/fulltext_cache/` 依專案規範只新增、不刪改，未壓縮。", "",
             "| zip | 內容 | 檔案數 | 原始大小 | zip 大小 |", "|---|---|---:|---:|---:|"]
        for u in ix["units"]:
            name = Path(u["zip"]).stem
            desc = next((v for k, v in what.items() if name.startswith(k) or k in name), "")
            L.append(f"| `{u['zip']}` | {desc} | {u['files']:,} | {u['bytes_raw'] / 1e9:.2f} GB | {u['bytes_zip'] / 1e9:.2f} GB |")
        raw, z, n = sum(u["bytes_raw"] for u in ix["units"]), sum(u["bytes_zip"] for u in ix["units"]), sum(u["files"] for u in ix["units"])
        L += ["", f"合計 {len(ix['units'])} 個 zip、{n:,} 個檔案，原始 {raw / 1e9:.2f} GB，壓縮後 {z / 1e9:.2f} GB。"]
        (ROOT / "handoff" / "ARCHIVE_INDEX.md").write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
        print("wrote handoff/ARCHIVE_INDEX.md")
        return
    if a.cmd == "verify":
        bad = 0
        with ProcessPoolExecutor(a.workers) as ex:
            for z, problems in ex.map(verify_one, ix["units"]):
                print(("ok   " if not problems else "FAIL ") + z, "; ".join(problems[:3]), flush=True)
                bad += bool(problems)
                for u in ix["units"]:
                    if u["zip"] == z and not problems and u["state"] == "packed":
                        u["state"] = "verified"
        save_index(ix)
        sys.exit(1 if bad else 0)
    if a.cmd == "quarantine":
        if any(u["state"] != "verified" for u in ix["units"]):
            sys.exit("every unit must be verified first")
        for u in ix["units"]:
            for e in u["entries"]:
                src, dst = ROOT / u["base"] / e, QUARANTINE / u["base"] / e
                if src.exists():
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    os.rename(src, dst)
            u["state"] = "quarantined"
            save_index(ix)
        print(f"moved the originals of {len(ix['units'])} units to {QUARANTINE}")
        return
    if a.cmd == "unquarantine":
        if not QUARANTINE.exists() or any(u["state"] == "originals_deleted" for u in ix["units"]):
            sys.exit(f"{QUARANTINE} was deleted on 2026-12-16 (user decision); the zips are the only copy: use restore")
        for u in ix["units"]:
            for e in u["entries"]:
                src, dst = QUARANTINE / u["base"] / e, ROOT / u["base"] / e
                if src.exists() and not dst.exists():
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    os.rename(src, dst)
            if u["state"] == "quarantined":
                u["state"] = "verified"
            save_index(ix)
        print("originals moved back")
        return
    if a.cmd == "restore":
        if not a.target:
            sys.exit("give a zip path (as listed in handoff/ARCHIVE_INDEX.md) or 'all'")
        want = Path(a.target).as_posix().strip("/")
        sel = [u for u in ix["units"] if a.target == "all" or u["zip"] == want]
        if not sel:
            sys.exit(f"no unit {a.target}; units: {[u['zip'] for u in ix['units']]}")
        for u in sel:
            rows = {r[0]: r for r in read_manifest(u["zip"])}
            with zipfile.ZipFile(ROOT / u["zip"]) as zf:
                for info in zf.infolist():
                    dst = ROOT / u["base"] / info.filename
                    if info.filename.endswith("/"):
                        dst.mkdir(parents=True, exist_ok=True)
                        continue
                    data = zf.read(info)
                    if hashlib.sha256(data).hexdigest() != rows[info.filename][2]:
                        sys.exit(f"{u['zip']}!{info.filename}: SHA-256 differs from the manifest; stopped")
                    if dst.exists() and dst.read_bytes() != data:
                        sys.exit(f"{dst} exists with other content; stopped")
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    dst.write_bytes(data)
                    os.utime(dst, ns=(rows[info.filename][3], rows[info.filename][3]))
            print(f"restored {u['zip']} into {u['base']}")


if __name__ == "__main__":
    main()
