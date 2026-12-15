"""Validate one translated part: python -X utf8 -B kb/weekly_abstract_check.py <in.json> <out.jsonl>"""
import json, re, sys
src = json.load(open(sys.argv[1], encoding="utf-8"))
out = [json.loads(l) for l in open(sys.argv[2], encoding="utf-8-sig") if l.strip()]
num = re.compile(r"\d+(?:[.,]\d+)*")
bad = []
if [o["id"] for o in out] != list(src):
    bad.append("id 順序或數量與輸入不一致")
for o in out:
    t = o.get("abstract_zh", "")
    if o["id"] in src:
        miss = set(num.findall(src[o["id"]])) - set(num.findall(t))
        if miss: bad.append(f"{o['id']} 缺數字 {sorted(miss)}")
        if not re.search(r"[㐀-鿿]", t): bad.append(f"{o['id']} 沒有中文")
        if len(t) < len(src[o["id"]]) * 0.25: bad.append(f"{o['id']} 譯文過短")
print("FAIL " + "; ".join(bad) if bad else "OK"); sys.exit(1 if bad else 0)
