"""Build the searchable catalog from a verified site build and reviewed decisions."""
import argparse
from collections import defaultdict
from hashlib import sha256
from html import escape
import json
from pathlib import Path
import re
from urllib.parse import quote, urlsplit
if __package__:
    from .candidate_facets import apply_reviews, filter_terms
else:
    from candidate_facets import apply_reviews, filter_terms

ROOT = Path(__file__).resolve().parents[1]
RULES = ROOT / "kb/rules"
BASE_URL = "https://nchu-orange-lab.github.io/XAI-search-website/kb/"
def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))

def save(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(content, encoding="utf-8")
    tmp.replace(path)

def dump(path, obj):
    save(path, json.dumps(obj, ensure_ascii=False, separators=(",", ":")))

def document(title, body):
    return '<!doctype html><html lang="zh-Hant"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>'+escape(title)+'</title><style>body{max-width:76ch;margin:2rem auto;padding:0 1rem;font:17px/1.7 system-ui}a{color:#185f89}pre{white-space:pre-wrap;overflow-wrap:anywhere}</style><main><h1>'+escape(title)+'</h1>'+body+'</main></html>'

def paper_key(row):
    if row.get("paper_id"):
        return row["paper_id"]
    link = (row.get("link") or "").strip().rstrip("/")
    arxiv = re.search(r"arxiv\.org/(?:abs|pdf|html)/(\d{4}\.\d{4,5})", link)
    if arxiv:
        return arxiv[1]
    return "ref-" + sha256((link or row["title"] or row["id"]).encode()).hexdigest()[:24]

def build(site, out):
    groups = {}
    data = site / "data"
    assets = {p.name:sha256(p.read_bytes()).hexdigest() for p in sorted(data.glob("*.json"))}
    for r in read(data / "loops.json"):
        pid = paper_key(r)
        rec = groups.setdefault(pid, dict(id=pid,title=r["title"],source=r["link"],status="正式收錄",loops=[]))
        rec["loops"].append({k:r.get(k) for k in ("id","R1","U2","pi3","research_purpose","uncertain","E","E_locator")})
        rec["loops"][-1]["B06_status"] = r.get("derived",{}).get("B06_status")
        for key in ("source_url", "source_sha256", "evidence"):
            if r.get(key):
                rec["loops"][-1][key] = r[key]
    history = defaultdict(list)
    for r in read(data / "excluded.json"):
        history[r["id"]].append({k:r.get(k) for k in ("category","reason","former_loop_id")})
    baseline = ROOT / "kb/results/baseline/excluded.json"
    if baseline.is_file():
        for old in read(baseline):
            if old["id"] in groups:
                groups[old["id"]].setdefault("history", []).append({
                    "status": "歷史排除", "category": old.get("category"), "reason": old.get("reason")
                })
    candidates = read(data / "candidates.json")
    if any("decision" not in paper for paper in candidates):
        apply_reviews(candidates, ROOT / "kb/results")
    terms = filter_terms(candidates)
    for r in candidates:
        pid = r["id"]
        if pid in groups:
            continue
        groups[pid] = dict(id=pid,title=r["title"],source=r["link"],status=terms["decisions"][r["decision"]]["label"],legacy_status=r["status"],history=history[pid],source_note=r["reason"])
        if r.get("review"):
            groups[pid]["review"] = r["review"]
            if not groups[pid]["source"]:
                groups[pid]["source"] = r["review"].get("source_url") or ""
    sections = defaultdict(list)
    related = defaultdict(set)
    for pid, rec in groups.items():
        for loop in rec.get("loops", []):
            if loop.get("R1"):
                related[loop["R1"]].add(pid)
    mappings = {code:"class-"+quote(code,safe="")+".html" for code in related}
    for code,ids in related.items():
        links = "".join('<li><a href="papers/'+quote(pid,safe=".-_")+'.html">'+escape(groups[pid]["title"] or pid)+'</a></li>' for pid in sorted(ids))
        label = terms["mappings"].get(code, {}).get("label", "")
        save(out/mappings[code],document("正式 loop · "+" · ".join(filter(None,(code,label))),"<ul>"+links+"</ul>"))
    for pid,rec in sorted(groups.items()):
        slug = quote(pid,safe=".-_")
        if not re.fullmatch(r"[A-Za-z0-9._%-]+",slug) or slug in (".",".."):
            raise ValueError(pid)
        path = "papers/"+slug
        dump(out/(path+".json"),rec)
        url = rec.get("source") or ""
        anchor = '<a href="'+escape(url,quote=True)+'">論文原文</a>' if urlsplit(url).scheme in ("https","http") else ""
        body = '<a href="../index.html">知識庫</a> · '+anchor+' · <a href="'+slug+'.json">JSON</a><pre>'+escape(json.dumps(rec,ensure_ascii=False,indent=2))+'</pre>'
        for item in rec.get("review",{}).get("mapping",[]):
            code = item["target"]
            if code in mappings:
                label = terms["mappings"][code]["label"]
                body += '<p><a href="../'+mappings[code]+'">查有 '+escape(code+' · '+label)+' 的正式 loop</a></p>'
        save(out/(path+".html"),document(rec["title"] or pid,body))
        sections[rec["status"]].append((path,rec["title"] or pid))
    links=[]
    for status, entries in sorted(sections.items()):
        prefix=sha256(status.encode()).hexdigest()[:8]
        for i in range(0,len(entries),100):
            name=f"{prefix}-{i//100+1}.html"
            title=f"{status} {i+1}–{min(i+100,len(entries))}"
            links.append('<a href="'+name+'">'+escape(title)+'</a>')
            save(out/name,document(title,'<ul>'+''.join('<li><a href="'+path+'.html">'+escape(t)+'</a></li>' for path,t in entries[i:i+100])+'</ul>'))
    for name in ("intake.md","candidates.md"):
        save(out/name,(RULES/name).read_text("utf8"))
    pack = (RULES/"RULEPACK_V6.md").read_text("utf8").replace(ROOT.as_posix()+"/","")
    # the rule pack may have been generated on another machine (different user folder): drop any workspace prefix
    pack = re.sub(r"[A-Za-z]:/Users/[^/`\s]+/Desktop/XAI2/", "", pack)
    save(out/"loops.md",pack)
    dump(out/"candidate_filters.json",terms)
    manifest=dict(source_assets=assets,counts={s:len(v) for s,v in sections.items()},rules=["intake.md","candidates.md","loops.md"],candidate_filters="candidate_filters.json",paper_pattern="papers/{id}.json",base_url=BASE_URL)
    dump(out/"manifest.json",manifest)
    save(out/"index.html",document("XAI 研究知識庫",'<p><a href="../">Survey 搜尋</a> · <a href="manifest.json">AI 資料入口</a></p><p><a href="intake.md">收錄規則</a> · <a href="loops.md">正式分類</a> · <a href="candidates.md">候選規則</a></p>'+' · '.join(links)))
    urls = ["index.html"] + list(mappings.values()) + ["papers/"+quote(pid,safe=".-_")+".html" for pid in sorted(groups)]
    save(out/"sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+"".join("<url><loc>"+escape(BASE_URL+url)+"</loc></url>" for url in urls)+"</urlset>")
    return manifest

if __name__ == "__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--site",type=Path,required=True)
    parser.add_argument("--out",type=Path,required=True)
    args=parser.parse_args()
    print(build(args.site,args.out)["counts"])
