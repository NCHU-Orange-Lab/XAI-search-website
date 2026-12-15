"""Recount a sample of xkb answers straight from the published JSON files. Exit code 0 only if every check agrees.

    python -X utf8 -B kb/research/test_xkb.py [--site kb/results/site_.../production]
"""
import argparse, io, json, random, re, sys
from contextlib import redirect_stdout
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build_kb, xkb  # noqa: E402


def run(*argv):
    buf = io.StringIO()
    with redirect_stdout(buf):
        xkb.main(list(argv))
    return json.loads(buf.getvalue())


def vals(row, f):
    d = row.get("derived") or {}
    v = d.get(f) if f in {x[0] for x in build_kb.DERIVED_FIELDS} else row.get(f)
    return set(build_kb.values(v))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--site"); a = ap.parse_args()
    site = Path(a.site).resolve() if a.site else build_kb.default_site()
    L = json.loads((site / "data/loops.json").read_text(encoding="utf-8"))
    C = json.loads((site / "data/candidates.json").read_text(encoding="utf-8"))
    cites = json.loads((site / "data/citations.json").read_text(encoding="utf-8"))["items"]
    rng = random.Random(20261216)
    fields = [f[0] for f in build_kb.LOOP_FIELDS + build_kb.DERIVED_FIELDS]
    bad, n = [], 0

    def check(name, got, want):
        nonlocal n
        n += 1
        if got != want:
            bad.append((name, got, want))

    info = run("info")["meta"]
    check("meta loops", int(info["n_loops"]), len(L))
    check("meta candidates", int(info["n_candidates"]), len(C))
    # 1. single-condition and two-condition counts
    for _ in range(60):
        f1, f2 = rng.sample(fields, 2)
        r = rng.choice(L)
        v1, v2 = rng.choice(sorted(vals(r, f1))), rng.choice(sorted(vals(r, f2)))
        want1 = [x for x in L if v1 in vals(x, f1)]
        want2 = [x for x in want1 if v2 in vals(x, f2)]
        got = run("find", "-w", f"{f1}={v1}", "--limit", "1")["total"]
        check(f"find {f1}={v1}", (got["loops"], got["papers"]), (len(want1), len({build_kb.paper_key(x) for x in want1})))
        got = run("find", "-w", f"{f1}={v1}", "-w", f"{f2}={v2}", "--limit", "1")["total"]
        check(f"find {f1}={v1} & {f2}={v2}", got["loops"], len(want2))
        got = run("find", "-w", f"{f1}={v1}", "-w", f"{f2}!={v2}", "--limit", "1")["total"]
        check(f"find {f1}={v1} & {f2}!={v2}", got["loops"], len(want1) - len(want2))
    # 2. cross tables (single x single, multi x single, with a filter)
    for fa, fb, flt in (("U1", "V1", None), ("M1", "G1", None), ("R1", "U2", ("U1", "inference")), ("views", "mech", None), ("pi3_functional", "modality", ("G1", "safety"))):
        pool = [x for x in L if not flt or flt[1] in vals(x, flt[0])]
        want = {}
        for x in pool:
            for p in vals(x, fa):
                for q in vals(x, fb):
                    want[(p, q)] = want.get((p, q), 0) + 1
        args = ["cross", fa, fb] + (["-w", f"{flt[0]}={flt[1]}"] if flt else [])
        out = run(*args)
        check(f"cross {fa}x{fb} cells", {(c["a"], c["b"]): c["loops"] for c in out["results"]}, want)
        check(f"cross {fa}x{fb} total", out["total_loops"], len(pool))
        emp = run(*args, "--empty", "--min-margin", "1", "--limit", "100000")
        ma, mb = out["margin_a"], out["margin_b"]
        check(f"cross {fa}x{fb} empty", {(c["a"], c["b"]) for c in emp["results"]}, {(p, q) for p in ma for q in mb if (p, q) not in want})
    # 3. text search
    for term in ("refusal", "sparse autoencoder", "幻覺", "KV cache"):
        blob = lambda x: "\n".join([str(x.get(k) or "") for k in build_kb.TEXT_FIELDS] + [str(v) for k, v in x.items() if k.endswith("_detail") and isinstance(v, str)]).lower()
        want = [x for x in L if all(w.lower() in blob(x) for w in term.split())]
        check(f"phrase {term}", run("find", "--phrase", term, "--limit", "1")["total"]["loops"], len([x for x in L if term.lower() in blob(x)]))
        check(f"text {term}", run("find", "-t", term, "--limit", "1")["total"]["loops"], len(want))
    # 4. year / citations / sort
    want = [x for x in L if str(x.get("year")) in ("2025", "2026")]
    check("year 2025..2026", run("find", "--year", "2025..2026", "--limit", "1")["total"]["loops"], len(want))
    top = run("find", "--limit", "5")["results"]
    check("sorted by citations", [t["citations"] for t in top], sorted([t["citations"] for t in top], reverse=True))
    best = max(v["n"] for k, v in cites.items())
    check("top citation", top[0]["citations"], max(cites[build_kb.legacy_key(x)]["n"] for x in L if build_kb.legacy_key(x) in cites))
    # 5. paper cards
    for r in rng.sample(L, 40):
        pid = build_kb.paper_key(r)
        out = run("paper", r["id"])
        check(f"paper {r['id']} loops", sorted(x["loop_id"] for x in out["loops"]), sorted(x["id"] for x in L if build_kb.paper_key(x) == pid))
        check(f"paper {r['id']} citations", out["paper"]["citations"] in {cites[k]["n"] for k in (pid, build_kb.legacy_key(r)) if k in cites}, True)
        mine = next(x for x in out["loops"] if x["loop_id"] == r["id"])
        check(f"paper {r['id']} P2", mine["P2"], r.get("P2"))
        check(f"paper {r['id']} R1", re.sub(r" \(.*", "", str(mine["facets"]["R1"])), r["R1"])
    # 6. similar: recompute the score of every returned loop
    tgt = rng.choice(L)
    out = run("similar", "--loop", tgt["id"], "--limit", "15")
    byid = {x["id"]: x for x in L}
    w = out["weights"]
    for res in out["results"]:
        o = byid[res["loop_id"]]
        s = sum(wt * (len(vals(tgt, f) & vals(o, f)) / len(vals(tgt, f) | vals(o, f))) for f, wt in w.items()) / sum(w.values())
        check(f"similar score {res['loop_id']}", res["score"], round(s, 3))
        check(f"similar other paper {res['loop_id']}", build_kb.paper_key(o) != build_kb.paper_key(tgt), True)
    allscores = sorted((round(sum(wt * (len(vals(tgt, f) & vals(o, f)) / len(vals(tgt, f) | vals(o, f))) for f, wt in w.items()) / sum(w.values()), 3)
                        for o in L if build_kb.paper_key(o) != build_kb.paper_key(tgt)), reverse=True)[:15]
    check("similar top-15 scores", [r["score"] for r in out["results"]], allscores)
    # 7. components and candidates (codes re-derived here, not through build_kb)
    CODES = {"R", "pi", "U", "M", "E", "scope", "source"}
    def miss(k):
        m = k.get("missing")
        if isinstance(m, list):
            return {("pi" if str(x).strip() == "π" else str(x).strip()) for x in m} & CODES
        text = str(m or "").strip()
        toks = [("pi" if t == "π" else t) for t in re.split(r"[、,，/\s]+", text) if t]
        if toks and all(t in CODES for t in toks):
            return set(toks)
        lead = re.match(r"^((?:R|pi|π|U|M|E|scope|source)(?:\s*[、,，/]\s*(?:R|pi|π|U|M|E|scope|source))*)\s*[：:；;。.]", text)
        return {("pi" if t == "π" else t) for t in re.split(r"[、,，/\s]+", lead.group(1)) if t} if lead else set()
    dec = lambda c: c.get("decision") or c["review"].get("status")
    comps = [(c, k) for c in C for k in (c["review"].get("components") or [])]
    want = [1 for c, k in comps if dec(c) == "candidate" and "steering" in str(k.get("output") or "").lower() and "R" in miss(k)]
    check("components output~steering missing R", run("components", "--output", "steering", "--missing", "R", "--limit", "1")["total"]["components"], len(want))
    want = [1 for c, k in comps if dec(c) == "candidate" and miss(k) == {"pi"}]
    check("components only missing pi", run("components", "--missing", "pi", "--only-missing", "--limit", "1")["total"]["components"], len(want))
    check("components any decision", run("components", "--decision", "any", "--limit", "1")["total"]["components"], len(comps))
    pm = lambda c: {("pi" if x == "π" else x) for x in (c["review"].get("missing") or [])}
    want = [1 for c, k in comps if dec(c) == "candidate" and "pi" in pm(c) and "steering" in "\n".join(
        str(x or "") for x in (c.get("title"), c.get("abstract"), c["review"].get("component"), c["review"].get("gap"), c["review"].get("research_purpose"))).lower()]
    zh = json.loads((site / "data/candidate_abstracts_zh.json").read_text(encoding="utf-8"))
    want = [1 for c, k in comps if dec(c) == "candidate" and "pi" in pm(c) and "steering" in "\n".join(
        str(x or "") for x in (c.get("title"), c.get("abstract"), zh.get(c["id"]), c["review"].get("component"), c["review"].get("gap"), c["review"].get("research_purpose"))).lower()]
    check("components paper-text steering paper-missing pi", run("components", "--paper-text", "steering", "--paper-missing", "pi", "--limit", "1")["total"]["components"], len(want))
    want = [c for c in C if dec(c) == "candidate" and "pi" in pm(c)]
    check("candidates missing pi", run("candidates", "--missing", "pi", "--limit", "1")["total"], len(want))
    def tval(t):
        m = re.match(r"^\s*(R1|R1b|U2|pi1|pi2|M1|M2|V1|mech|MECH)\s*[/:=]\s*(.+)$", str(t))
        return (m.group(2) if m else str(t)).strip().lower()
    for code in ("read.10", "read.07", "threshold gate"):
        want = [c for c in C if dec(c) == "candidate" and any(isinstance(m, dict) and tval(m.get("target")) == code for m in (c["review"].get("mapping") or []))]
        check(f"candidates target {code}", run("candidates", "--target", code, "--limit", "1")["total"], len(want))
    # 8. virtual field R, paper grouping, closure field, every non-arXiv link resolves
    for code in ("read.07", "read.05"):
        want = [x for x in L if code in (x["R1"], x["R1b"])]
        check(f"R={code}", run("find", "-w", f"R={code}", "--limit", "1")["total"]["loops"], len(want))
    want = [x for x in L if x["derived"]["pi3"] == "L2"]
    check("closed=True equals derived pi3 L2", run("find", "-w", "closed=True", "--limit", "1")["total"]["loops"], len(want))
    check("pi3=L1 is derived", run("find", "-w", "pi3=L1", "--limit", "1")["total"]["loops"], len([x for x in L if x["derived"]["pi3"] == "L1"]))
    bp = run("find", "-w", "U1=training", "-w", "closed=True", "--by", "paper", "--limit", "100000")
    want = {}
    for x in L:
        if x["U1"] == "training" and x["derived"]["pi3"] == "L2":
            want.setdefault(build_kb.paper_key(x), set()).add(x["id"])
    check("by paper", {r["paper_id"]: {m["loop_id"] for m in r["matching_loops"]} for r in bp["results"]}, want)
    for x in L:
        if "arxiv.org/abs/" not in x["link"]:
            out = run("paper", x["link"])
            check(f"paper by link {x['link']}", x["id"] in [l["loop_id"] for l in out.get("loops", [])], True)
    for q, loop in (("2503.00049", "x2503.00049"), ("3696410.3714642", "x2503.00049"), ("https://arxiv.org/abs/2603.12598v2", "x2603.12598")):
        check(f"paper {q}", loop in [l["loop_id"] for l in run("paper", q).get("loops", [])], True)
    for q, loop in (("10.48550/arXiv.2603.12598", "x2603.12598"), ("doi:10.1145/3696410.3714642", "x2503.00049")):
        check(f"paper {q}", loop in [l["loop_id"] for l in run("paper", q).get("loops", [])], True)
    check("former loop id resolves to formal paper", run("paper", "p42a")["current"], "formal")
    check("where year echoed", run("find", "-w", "year=2025", "--limit", "1")["query"]["where"], ["year=2025"])
    for bad_args in (("find", "-t", "|"), ("find", "-w", "R1=|"), ("cross", "R1", "U2", "--limit", "0"), ("find", "--show", "nosuch")):
        check(f"error {bad_args}", "error" in run(*bad_args), True)
    check("show lower-case text name", "E" in run("find", "--show", "e,p3", "--limit", "1")["results"][0], True)
    k = run("components", "--decision", "any", "--limit", "1")["total"]
    check("component kinds add up", k["with_missing_codes"] + k["with_missing_text"] + k["with_missing_none"], k["components"])
    check("components with codes", k["with_missing_codes"], len([1 for c, x in comps if miss(x)]))
    out = run("paper", "2601.03047")
    check("history vs current", (out["current"], "history:excluded-paper" in out["status"]), ("candidate-list:candidate", True))
    print(f"{n - len(bad)} / {n} checks agree")
    for b in bad[:20]:
        print("MISMATCH", b[0], "got", str(b[1])[:200], "want", str(b[2])[:200])
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
