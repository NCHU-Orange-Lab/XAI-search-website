"""Collect weekly literature metadata; each completed page is committed atomically."""
import argparse
import datetime as dt
import json
import sqlite3
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TERMS = ("mechanistic interpretability", "interpretability readout", "activation steering",
         "concept bottleneck", "training data attribution", "sparse autoencoder", "linear probing")
ATOM = "{http://www.w3.org/2005/Atom}"

def request(url, params):
    uri = url + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(uri, headers={"User-Agent":"XAI2-survey/1.0"})
    with urllib.request.urlopen(req, timeout=50) as response:
        return response.read()

# Pauses before each arXiv API attempt. The first keeps requests >= 3 s apart; the rest are used only when arXiv answers
# 429 "Rate exceeded" or 503 (its server-side capacity limit, seen since 2025 even for single requests). After the last
# attempt the error is raised and the checkpoint is kept, so the next run continues from the same page.
ARXIV_WAITS = (3.5, 30, 60, 120, 240, 480)


def arxiv(term, start, end, cursor):
    query = 'all:"'+term+'" AND submittedDate:['+start.replace("-","")+'0000 TO '+end.replace("-","")+'2359]'
    params = dict(search_query=query,start=int(cursor or 0),max_results=100,sortBy="submittedDate",sortOrder="ascending")
    for attempt, wait in enumerate(ARXIV_WAITS, 1):
        time.sleep(wait)
        try:
            feed = ET.fromstring(request("https://export.arxiv.org/api/query",params))
            break
        except urllib.error.HTTPError as e:
            if e.code not in (429, 503) or attempt == len(ARXIV_WAITS):
                raise
            print(f"arXiv HTTP {e.code} for {term!r}; retry {attempt}/{len(ARXIV_WAITS) - 1} in {ARXIV_WAITS[attempt]} s", flush=True)
    rows=[]
    for entry in feed.findall(ATOM+"entry"):
        url=entry.findtext(ATOM+"id")
        if not url or "/abs/" not in url:
            raise ValueError("Unexpected arXiv entry; keeping checkpoint")
        rows.append((url,dict(title=" ".join(entry.findtext(ATOM+"title").split()),url=url,abstract=entry.findtext(ATOM+"summary"),updated=entry.findtext(ATOM+"updated"),doi=entry.findtext("{http://arxiv.org/schemas/atom}doi"))))
    total=int(feed.findtext("{http://a9.com/-/spec/opensearch/1.1/}totalResults"))
    pos=int(cursor or 0)+len(rows)
    if not rows and pos<total:
        raise ValueError("Incomplete arXiv page")
    return rows,str(pos) if pos<total else None

def openalex(term, start, end, cursor):
    import os
    params={"search":'"'+term+'"',"filter":"from_publication_date:"+start+",to_publication_date:"+end,"per_page":100,"cursor":cursor or "*","select":"id,title,doi,publication_date,primary_location,is_retracted"}
    import sys, urllib.error
    sys.path.insert(0, str(ROOT/"kb"))
    import openalex_keys
    while True:
        if openalex_keys.current():
            params["api_key"]=openalex_keys.current()
        try:
            page=json.loads(request("https://api.openalex.org/works",params))
            break
        except urllib.error.HTTPError as e:
            if e.code==429 and openalex_keys.rotate():
                continue
            raise
    rows=[(r["id"],r) for r in page["results"]]
    return rows,page["meta"].get("next_cursor") if rows else None

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--until", default=(dt.datetime.now(dt.timezone.utc).date()-dt.timedelta(days=1)).isoformat())
    parser.add_argument("--since",default="2026-11-23",help="initial lower bound for a new query")
    parser.add_argument("--source",choices=["arxiv","openalex"],required=True)
    parser.add_argument("--term",choices=TERMS)
    args=parser.parse_args()
    until=dt.date.fromisoformat(args.until)
    initial=dt.date.fromisoformat(args.since)
    path=ROOT/"kb/results/discovery.sqlite3"
    with sqlite3.connect(path,timeout=60) as db:
        db.executescript("""CREATE TABLE IF NOT EXISTS works(source TEXT,id TEXT,payload TEXT,PRIMARY KEY(source,id));
        CREATE TABLE IF NOT EXISTS matches(source TEXT,id TEXT,term TEXT,PRIMARY KEY(source,id,term));
        CREATE TABLE IF NOT EXISTS checkpoints(source TEXT,term TEXT,start TEXT,end TEXT,cursor TEXT,done INTEGER,PRIMARY KEY(source,term));""")
        for term in ([args.term] if args.term else TERMS):
            while True:
                db.execute("BEGIN IMMEDIATE")
                old=db.execute("SELECT start,end,cursor,done FROM checkpoints WHERE source=? AND term=?",(args.source,term)).fetchone()
                if old and old[3] and dt.date.fromisoformat(old[1])>=until:
                    db.commit()
                    break
                begin = max(initial,dt.date.fromisoformat(old[1])-dt.timedelta(days=6)) if old and old[3] else initial
                start,end,cursor=(begin.isoformat(),until.isoformat(),"") if not old or old[3] else old[:3]
                if start>end:
                    raise ValueError("Invalid date range")
                method=arxiv if args.source=="arxiv" else openalex
                rows,nxt=method(term,start,end,cursor)
                for uid,r in rows:
                    db.execute("INSERT OR REPLACE INTO works VALUES(?,?,?)",(args.source,uid,json.dumps(r,ensure_ascii=False)))
                    db.execute("INSERT OR IGNORE INTO matches VALUES(?,?,?)",(args.source,uid,term))
                db.execute("INSERT OR REPLACE INTO checkpoints VALUES(?,?,?,?,?,?)",(args.source,term,start,end,nxt,int(nxt is None)))
                db.commit()
                print(args.source,term,start,end,len(rows),flush=True)
if __name__=="__main__":
    main()
