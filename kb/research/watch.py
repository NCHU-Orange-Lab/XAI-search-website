"""Project profiles: tell a research project which newly added knowledge-base records are related to it.

    python -X utf8 -B kb/research/watch.py init <DIR> --name "..." --description "..." [-w FIELD=VALUE ...] [-k keyword ...]
    python -X utf8 -B kb/research/watch.py show <DIR>
    python -X utf8 -B kb/research/watch.py check <DIR> [--mark] [--top 10]
    python -X utf8 -B kb/research/watch.py check --all --mark          # every registered project (weekly, after a rebuild)
    python -X utf8 -B kb/research/watch.py list
    python -X utf8 -B kb/research/watch.py forget <DIR>                # take a project off the registry (its files stay)

Files in the project:
    .xai-kb/profile.json     what the project is about: free-text description, field conditions, keywords
    .xai-kb/seen.json        which records had already been considered (written by init and by check --mark)
    .xai-kb/new_<build>.md   the digest written by check

A record is listed when it is new since the last mark and (a) matches every field condition, or (b) contains a
keyword, or (c) is among the --top most similar new records by embedding. The digest states which of the three
applied. Without the embedding model only (a) and (b) are used. Registered projects are kept in
kb/research/projects.json (a list of folders on this machine).
"""
import argparse
import io
import json
import os
import sys
from contextlib import redirect_stdout
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import xkb  # noqa: E402

REGISTRY = HERE / "projects.json"


def run(*argv):
    buf = io.StringIO()
    with redirect_stdout(buf):
        code = xkb.main([*argv, "--format=json"])
    out = json.loads(buf.getvalue())
    if code not in (0, 3):
        raise SystemExit(out.get("error", f"xkb {argv} failed"))
    return out


def registry():
    try:
        reg = json.loads(REGISTRY.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return []
    except json.JSONDecodeError as e:
        raise SystemExit(f"{REGISTRY} is not valid JSON ({e}); fix or delete it. Nothing was changed.")
    if not isinstance(reg, list) or not all(isinstance(x, str) for x in reg):
        raise SystemExit(f"{REGISTRY} must be a JSON list of folders; fix or delete it. Nothing was changed.")
    return reg


def save_registry(reg):
    tmp = REGISTRY.with_suffix(".tmp")
    tmp.write_text(json.dumps(reg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    os.replace(tmp, REGISTRY)


def same(a, b):
    return os.path.normcase(str(Path(a).resolve())) == os.path.normcase(str(Path(b).resolve()))


def db_path():
    return str(Path(os.environ.get("XAI_KB_DB") or HERE / "xai_kb.sqlite3"))


def all_ids(db):
    loops = {r[0] for r in db.execute("SELECT loop_id FROM loops")}
    cands = {r[0] for r in db.execute("SELECT cand_id FROM candidates")}
    return loops, cands


def paths(d):
    k = Path(d).resolve() / ".xai-kb"
    return k, k / "profile.json", k / "seen.json"


def cmd_init(a):
    d = Path(a.dir).resolve()
    if not d.is_dir():
        raise SystemExit(f"{d} is not a folder")
    k, prof, seen = paths(d)
    reg = registry()                                         # fails early, before anything is written
    keywords = None if a.keyword is None else [x.strip() for x in a.keyword]
    if keywords is not None and not all(keywords):
        raise SystemExit("-k: a keyword cannot be empty")
    db = xkb.connect(None)
    notes = []
    where = [f"{f}{'!=' if neg else '='}{'|'.join(v)}" for f, neg, v in xkb.parse_where(db, a.where, notes)]   # validates the conditions
    old = json.loads(prof.read_text(encoding="utf-8")) if prof.exists() else {}
    profile = {"name": a.name or old.get("name") or d.name, "description": a.description or old.get("description") or "",
               "where": where if a.where is not None else old.get("where", []),
               "keywords": keywords if keywords is not None else old.get("keywords", [])}
    if not profile["description"]:
        raise SystemExit("--description is required the first time: one or two sentences on what the project studies")
    k.mkdir(exist_ok=True)
    prof.write_text(json.dumps(profile, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    if not seen.exists():                                    # baseline: everything present now counts as already considered
        loops, cands = all_ids(db)
        src = xkb.source(db)
        seen.write_text(json.dumps({"site_build": src["site_build"], "loops": sorted(loops), "candidates": sorted(cands)}, ensure_ascii=False) + "\n",
                        encoding="utf-8", newline="\n")
        print(f"baseline set at {src['site_build']}: {len(loops)} loops and {len(cands)} candidate records count as already seen")
    if not any(same(d, x) for x in reg):
        save_registry(reg + [str(d)])
    for n in notes:
        print("note:", n)
    print(f"{prof}: written")


def check_one(d, mark, top):
    k, prof, seen = paths(d)
    if not prof.exists():
        return f"{d}: no .xai-kb/profile.json (run init)"
    profile = json.loads(prof.read_text(encoding="utf-8"))
    name, description = profile.get("name") or Path(d).name, profile.get("description") or ""
    state = json.loads(seen.read_text(encoding="utf-8")) if seen.exists() else {}
    seen_loops, seen_cands = set(state.get("loops") or []), set(state.get("candidates") or [])
    db = xkb.connect(None)
    src = xkb.source(db)
    loops, cands = all_ids(db)
    new_loops, new_cands = loops - seen_loops, cands - seen_cands
    out = k / f"new_{src['site_build']}.md"
    if not (new_loops or new_cands):                         # nothing new: keep any digest already written for this build
        return f"{d}: no new records since {state.get('site_build')}" + (f" (digest kept: {out})" if out.exists() else "")
    by_field, by_semantic, unranked = {}, [], set()

    def add(kind, i, why):
        by_field.setdefault((kind, i), []).append(why)
    if new_loops and profile.get("where"):
        args = [f"--where={w}" for w in profile["where"]]
        for r in run("find", *args, "--limit=100000")["results"]:
            if r["loop_id"] in new_loops:
                add("loop", r["loop_id"], "符合欄位條件")
    for kw in profile.get("keywords") or []:
        if new_loops:
            for r in run("find", f"--phrase={kw}", "--limit=100000")["results"]:
                if r["loop_id"] in new_loops:
                    add("loop", r["loop_id"], f"含關鍵詞「{kw}」")
        if new_cands:
            for r in run("candidates", f"--phrase={kw}", "--decision=any", "--limit=100000")["results"]:
                if r["cand_id"] in new_cands:
                    add("candidate", r["cand_id"], f"含關鍵詞「{kw}」")
    sem_note = ""
    try:
        scores, notes = xkb.semantic_scores(db, db_path(), description)
        ranked = []
        for kind, new, table, key in (("loop", new_loops, "loops", "loop_id"), ("candidate", new_cands, "candidates", "cand_id")):
            texts = dict(db.execute(f"SELECT {key}, search_text FROM {table}").fetchall())
            sims = {i: scores[(kind, i)] for i in texts if (kind, i) in scores}           # ranked against the whole knowledge base
            unranked |= {(kind, i) for i in new if i not in sims}
            rows, _ = xkb.hybrid_rank(description, list(sims), sims, texts)
            ranked += [(sc, kind, i, terms) for sc, i, _, terms in rows if i in new and terms]   # no shared term: not listed
        ranked.sort(key=lambda x: -x[0])
        by_semantic = ranked[:max(top, 0)]
        sem_note = "；".join(notes)
    except xkb.UserError as e:
        sem_note = f"未做語意比對：{e}"
        unranked = {("loop", i) for i in new_loops} | {("candidate", i) for i in new_cands}

    def section(kind, i, why):
        if kind == "loop":
            r = db.execute("SELECT name, title, link, year, P2 FROM loops WHERE loop_id=?", (i,)).fetchone()
            return [f"### loop {i} — {r['name']}", f"- 論文：{r['title']}（{r['year']}）{r['link']}", f"- 列入原因：{why}", f"- P2：{r['P2']}", ""]
        r = db.execute("SELECT title, link, year, decision, component, gap FROM candidates WHERE cand_id=?", (i,)).fetchone()
        return ([f"### 候選 {i} — {r['title']}", f"- {r['year']}，判定 {r['decision']}，{r['link']}", f"- 列入原因：{why}"]
                + ([f"- 元件：{r['component']}"] if r["component"] else []) + ([f"- 缺口：{r['gap']}"] if r["gap"] else []) + [""])
    lines = [f"# 「{name}」的新紀錄檢查", "",
             f"知識庫版本 {src['site_build']}（commit {str(src['published_commit'])[:8]}）；上次標記為已看過的版本：{state.get('site_build') or '無'}。",
             f"自上次標記以來新增 {len(new_loops)} 個正式 loop、{len(new_cands)} 筆候選紀錄。", "",
             f"專案描述：{description}", f"欄位條件：{profile.get('where') or '（無）'}　關鍵詞：{profile.get('keywords') or '（無）'}", "",
             "## 符合欄位條件或含關鍵詞的新紀錄", ""]
    if not by_field:
        lines += ["沒有。", ""]
    for (kind, i), why in sorted(by_field.items(), key=lambda x: (-len(x[1]), x[0])):
        lines += section(kind, i, "；".join(why))
    lines += ["## 語意最接近的新紀錄（不一定相關）", ""]
    rest = [x for x in by_semantic if (x[1], x[2]) not in by_field]
    if not by_semantic:
        lines += ["新紀錄中沒有與專案描述用詞重疊者。" if not sem_note.startswith("未做") else "未做語意比對。", ""]
    elif not rest:
        lines += ["語意最接近的幾筆都已列在上一節。", ""]
    for n, (sc, kind, i, terms) in enumerate(by_semantic, 1):
        if (kind, i) not in by_field:
            lines += section(kind, i, f"新紀錄中語意第 {n} 接近；與專案描述共有的詞：{'、'.join(terms)}")
    lines += ["> 註：「語意最接近」只是新紀錄中與專案描述最接近的幾筆，共有的詞只是字面比對；請用 `paper <ID>` 看完整紀錄後再判斷是否相關，數字引用前回原文核對。"]
    if unranked:
        lines.append(f"> 註：有 {len(unranked)} 筆新紀錄沒有向量，未做語意比對" + ("；它們不會被標為已看過，執行 embed.py build 後會再檢查。" if mark else "。"))
    if sem_note:
        lines.append(f"> 註：{sem_note}")
    k.mkdir(exist_ok=True)
    out.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    if mark:                                                 # records that could not be compared stay "new" for the next check
        keep_l = sorted(loops - {i for kind, i in unranked if kind == "loop"})
        keep_c = sorted(cands - {i for kind, i in unranked if kind == "candidate"})
        seen.write_text(json.dumps({"site_build": src["site_build"], "loops": keep_l, "candidates": keep_c}, ensure_ascii=False) + "\n",
                        encoding="utf-8", newline="\n")
    return (f"{d}: {len(new_loops)} new loops, {len(new_cands)} new candidate records, {len(by_field)} by condition or keyword, "
            f"{len(rest)} more by similarity -> {out}" + (" (marked as seen)" if mark else ""))


def main():
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8")
        except Exception:
            pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("init")
    p.add_argument("dir")
    p.add_argument("--name")
    p.add_argument("--description")
    p.add_argument("-w", "--where", action="append")
    p.add_argument("-k", "--keyword", action="append")
    p = sub.add_parser("show")
    p.add_argument("dir")
    p = sub.add_parser("check")
    p.add_argument("dir", nargs="?")
    p.add_argument("--all", action="store_true")
    p.add_argument("--mark", action="store_true", help="afterwards count everything now in the knowledge base as seen")
    p.add_argument("--top", type=int, default=10, help="how many of the most similar new records to list")
    sub.add_parser("list")
    p = sub.add_parser("forget")
    p.add_argument("dir")
    a = ap.parse_args()
    try:
        if a.cmd == "init":
            cmd_init(a)
        elif a.cmd == "show":
            k, prof, seen = paths(a.dir)
            print(prof.read_text(encoding="utf-8") if prof.exists() else f"{prof} does not exist")
            for f in sorted(k.glob("new_*.md")):
                print("digest:", f)
        elif a.cmd == "list":
            for d in registry():
                print(d, "" if (Path(d) / ".xai-kb" / "profile.json").exists() else "(profile missing)")
        elif a.cmd == "forget":
            reg = registry()
            left = [x for x in reg if not same(x, a.dir)]
            if len(left) == len(reg):
                raise SystemExit(f"{a.dir} is not registered")
            save_registry(left)
            print(f"{a.dir}: removed from the registry (the project's .xai-kb files were not touched)")
        else:
            if a.top < 0:
                raise SystemExit("--top must be 0 or more")
            dirs = registry() if a.all else ([a.dir] if a.dir else [])
            if not dirs and a.all:
                print("no projects are registered; nothing to check")
                return
            if not dirs:
                raise SystemExit("give a project folder or --all")
            failed = 0
            for d in dirs:
                if not Path(d).is_dir():
                    print(f"{d}: folder not found, skipped (use `forget` to take it off the registry)")
                    continue
                try:                                         # one broken project must not stop the others
                    print(check_one(d, a.mark, a.top))
                except (SystemExit, xkb.UserError, json.JSONDecodeError, KeyError, TypeError, OSError) as e:
                    failed += 1
                    print(f"{d}: skipped ({type(e).__name__}: {e})")
            if failed:
                raise SystemExit(1)
    except xkb.UserError as e:
        raise SystemExit(str(e))


if __name__ == "__main__":
    main()
