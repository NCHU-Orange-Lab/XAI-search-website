"""Prepare legacy (pre-round-24, already merged into xai/data/loops_v6.json) papers for re-judging.
For each flagged legacy paper, write <WORK>/legacy/base/<key>.json = {"paper_key", "link", "rows": [the current rows
from loops_v6.json, unchanged, including 'derived']} and <WORK>/legacy/plan/<key>.json (screening reasons, fulltext
candidates). <key> is the last segment of the row link with characters outside [A-Za-z0-9._-] replaced by '_'.
Also writes <WORK>/legacy/batches.json (4 papers per batch). xai/data/loops_v6.json is only read.
Usage: python -X utf8 legacy_prep.py --flagged <flagged_all.json> --confidence high"""
import json, os, re, glob, argparse, collections
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))).replace('\\', '/')
WORK = ROOT + '/handoff/checks/r24_read/rejudge_2026-12'
CACHE = ROOT + '/handoff/fulltext_cache/papers'


def key_of(seg):
    return re.sub(r'[^A-Za-z0-9._-]', '_', seg)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--flagged', required=True)
    ap.add_argument('--confidence', nargs='+', default=['high'])
    a = ap.parse_args()
    rows = json.load(open(ROOT + '/xai/data/loops_v6.json', encoding='utf-8'))
    rows = rows['loops'] if isinstance(rows, dict) else rows
    by = collections.OrderedDict()
    for r in rows:
        seg = (r.get('link') or '').rsplit('/', 1)[-1] or re.sub(r'-s?\d+$', '', str(r.get('id')))   # same grouping as the screening input
        by.setdefault(seg, []).append(r)
    fl = [x for x in json.load(open(a.flagged, encoding='utf-8')) if x['src'] == 'legacy' and x['confidence'] in a.confidence]
    os.makedirs(WORK + '/legacy/base', exist_ok=True); os.makedirs(WORK + '/legacy/plan', exist_ok=True)
    keys = []
    for x in fl:
        seg = x['paper']
        assert seg in by, seg
        k = key_of(seg)
        assert k not in keys, k
        keys.append(k)
        rs = by[seg]
        json.dump({'paper_key': k, 'link_segment': seg, 'link': rs[0].get('link'), 'rows': rs},
                  open(f'{WORK}/legacy/base/{k}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        cands = sorted(set(glob.glob(f'{CACHE}/{seg}*') + glob.glob(f'{CACHE}/{k}*') +
                           [p for r in rs for p in glob.glob(f"{CACHE}/{re.sub(r'^x', '', str(r.get('id')).split('-')[0])}*")]))
        json.dump({'paper_key': k, 'link': rs[0].get('link'), 'row_ids': [r.get('id') for r in rs],
                   'flagged_row_ids': x.get('row_ids'), 'screen_confidence': x['confidence'], 'screen_reasons': x['reasons'],
                   'fulltext_candidates': cands},
                  open(f'{WORK}/legacy/plan/{k}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    batches = [{'batch': f'lg{n:03d}', 'ids': keys[i:i + 4]} for n, i in enumerate(range(0, len(keys), 4))]
    json.dump(batches, open(WORK + '/legacy/batches.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    nof = [k for k in keys if not json.load(open(f'{WORK}/legacy/plan/{k}.json', encoding='utf-8'))['fulltext_candidates']]
    print('legacy papers', len(keys), 'rows', sum(len(by[x['paper']]) for x in fl), 'batches', len(batches), 'no cached fulltext', nof)


if __name__ == '__main__':
    main()
