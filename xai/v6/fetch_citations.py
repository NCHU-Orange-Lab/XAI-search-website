"""Fetch citation counts from OpenAlex for every paper of xai/data/loops_v6.json and write data/citations.json.
Key = arXiv id (or the link segment for non-arXiv papers). Value = {"n": int, "src": "OpenAlex", "oa": <OpenAlex id>}.
arXiv papers are looked up by their arXiv DOI (10.48550/arxiv.<id>) in batches of 50; the rest (and misses) by an exact
normalised-title match that must be unique and within one year of the paper's year. No e-mail is sent; an API key is
used only when OPENALEX_API_KEY is set. Papers that cannot be matched are left out (the page shows '—').
Every item carries its own "fetched" date. --resume keeps earlier items (from any source) and looks up only the gaps;
--refresh additionally re-reads the count of earlier OpenAlex items by their OpenAlex id.
Usage: python -X utf8 fetch_citations.py --loops <loops.json> --out <citations.json> [--resume [--from <old.json>] [--refresh]] [--delay 0.5]"""
import json, re, sys, time, argparse, os, urllib.request, urllib.parse, urllib.error
UA = {'User-Agent': 'xai-survey-citation-fetch/1.0'}
API = 'https://api.openalex.org/works'
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kb'))
import openalex_keys


def api_url(qs):
    return API + '?' + qs


def with_key(url):
    k = openalex_keys.current()
    return url + '&api_key=' + urllib.parse.quote(k) if k else url


def get(url, tries=6):
    t = 0
    while t < tries:
        t += 1
        try:
            return json.loads(urllib.request.urlopen(urllib.request.Request(with_key(url), headers=UA), timeout=60).read())
        except urllib.error.HTTPError as e:
            rem = e.headers.get('X-RateLimit-Remaining-USD')
            if e.code == 429 and rem is not None and float(rem) < 0.001:
                if openalex_keys.rotate():
                    t = 0
                    continue
                raise
            if t == tries:
                raise
            wait = int(e.headers.get('Retry-After') or 0) if e.code == 429 else 0
            time.sleep(min(max(wait, 5 * t), 60) if e.code == 429 else 2 * t)
        except Exception:
            if t == tries:
                raise
            time.sleep(2 * t)


def norm(s):
    return re.sub(r'[^a-z0-9]', '', (s or '').lower())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--loops', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--delay', type=float, default=0.5)
    ap.add_argument('--resume', action='store_true', help='keep matches already in --out (or --from) and only look up the unmatched papers')
    ap.add_argument('--from', dest='src', help='earlier citations.json to resume from (default: --out)')
    ap.add_argument('--refresh', action='store_true', help='with --resume: also update the counts of earlier OpenAlex items')
    a = ap.parse_args()
    today = time.strftime('%Y-%m-%d')
    rows = json.load(open(a.loops, encoding='utf-8'))
    papers = {}
    for r in rows:
        m = re.search(r'arxiv\.org/abs/(\d{4}\.\d{4,5})', r.get('link', ''))
        k = m.group(1) if m else ((r.get('link') or '').rsplit('/', 1)[-1] or r['id'])
        papers.setdefault(k, r)
    arx = [k for k in papers if re.fullmatch(r'\d{4}\.\d{4,5}', k)]
    res, meta = {}, {}
    src = a.src or a.out
    if a.resume and os.path.exists(src):
        old = json.load(open(src, encoding='utf-8'))
        meta = old.get('_meta', {})
        res = old['items']
        for v in res.values():  # older files kept one date in _meta; write it onto each item
            v.setdefault('fetched', meta.get('fetched'))
    if a.refresh:
        oa = sorted({v['oa'] for v in res.values() if v.get('src') == 'OpenAlex' and v.get('oa')})
        by_oa = {v['oa']: v for v in res.values() if v.get('src') == 'OpenAlex' and v.get('oa')}
        refreshed = 0
        for i in range(0, len(oa), 50):
            chunk = oa[i:i + 50]
            d = get(api_url('per-page=100&select=id,cited_by_count&filter=openalex_id:' + '|'.join(chunk)))
            for w in d.get('results', []):
                v = by_oa.get(w['id'].rsplit('/', 1)[-1])
                if v is not None:
                    v['n'] = int(w.get('cited_by_count') or 0)
                    v['fetched'] = today
                    refreshed += 1
            print('refresh batch', i // 50 + 1, 'of', (len(oa) + 49) // 50, 'refreshed', refreshed, flush=True)
            time.sleep(a.delay)
    todo = [k for k in arx if k not in res]
    for i in range(0, len(todo), 50):
        chunk = todo[i:i + 50]
        flt = '|'.join('https://doi.org/10.48550/arxiv.' + k for k in chunk)
        d = get(api_url('per-page=100&select=id,doi,cited_by_count&filter=doi:' + urllib.parse.quote(flt, safe='|:/.')) )
        by = {(w.get('doi') or '').lower().rsplit('arxiv.', 1)[-1]: w for w in d.get('results', [])}
        for k in chunk:
            w = by.get(k)
            if w is not None:
                res[k] = {'n': int(w.get('cited_by_count') or 0), 'src': 'OpenAlex', 'oa': w['id'].rsplit('/', 1)[-1], 'fetched': today}
        print('batch', i // 50 + 1, 'of', (len(todo) + 49) // 50, 'matched so far', len(papers.keys() & res.keys()), flush=True)
        time.sleep(a.delay)
    def save():
        sources = sorted({v.get('src') or 'OpenAlex' for v in res.values()}, key=lambda x: (x != 'OpenAlex', x))
        dates = sorted({v['fetched'] for v in res.values() if v.get('fetched')})
        out = {'_meta': {'source': ' + '.join(sources), 'fetched': dates[0] if dates else today,
                         'last_update': dates[-1] if dates else today, 'papers': len(papers), 'matched': len(papers.keys() & res.keys())},
               'items': res}
        tmp = a.out + '.tmp'
        json.dump(out, open(tmp, 'w', encoding='utf-8'), ensure_ascii=False)
        os.replace(tmp, a.out)

    miss = [k for k in papers if k not in res]
    print('missing after DOI pass', len(miss), flush=True)
    for idx, k in enumerate(miss, 1):
        title = papers[k].get('title') or ''
        if not title:
            continue
        try:
            d = get(api_url('per-page=10&select=id,title,publication_year,cited_by_count&search=' + urllib.parse.quote(title[:200])))
        except urllib.error.HTTPError as e:
            print('title search failed', k, e, flush=True)
            rem = e.headers.get('X-RateLimit-Remaining-USD')
            if e.code == 429 and rem is not None and float(rem) < 0.001:
                print('daily budget exhausted, stopping cleanly', flush=True)
                break
            continue
        except Exception as e:
            print('title search failed', k, e, flush=True)
            continue
        try:
            year = int(str(papers[k].get('year') or '')[:4])
        except ValueError:
            year = None
        hits = [w for w in d.get('results', []) if norm(w.get('title')) == norm(title)
                and (year is None or w.get('publication_year') is None or abs(int(w['publication_year']) - year) <= 1)]
        if len(hits) == 1:  # several works with the same title: leave the gap rather than guess
            w = hits[0]
            res[k] = {'n': int(w.get('cited_by_count') or 0), 'src': 'OpenAlex', 'oa': w['id'].rsplit('/', 1)[-1], 'fetched': today, 'match': 'title'}
        elif len(hits) > 1:
            print('ambiguous title', k, [w['id'] for w in hits], flush=True)
        if idx % 25 == 0:
            print('title pass', idx, 'of', len(miss), 'matched so far', len(papers.keys() & res.keys()), flush=True)
        if idx % 50 == 0:
            save()
        time.sleep(a.delay)
    save()
    print('papers', len(papers), 'matched', len(papers.keys() & res.keys()), 'unmatched', len(papers) - len(papers.keys() & res.keys()), flush=True)


if __name__ == '__main__':
    main()
