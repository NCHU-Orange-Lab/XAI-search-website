"""Turn the legacy re-judge rows (rejudge_2026-12/legacy/final_new/<key>.json) into merge_v6.py inputs.
Writes under <DEST>:
  out/b*.json      copy of handoff/checks/r25_recode/out where the coded rows of the re-judged papers are replaced
                   (rows with ids of the paper's old included rows are dropped, the new rows are put into the batch file that held the paper's first old row)
  merge_in/stored.json   bibliographic + E/P fields of the new rows (merge_v6 --extra-in; stored.update)
  manifest.json    replaced papers, removed ids, added ids, id collisions
Nothing under xai/ or the original r25_recode/out is modified.
Usage: python -X utf8 legacy_to_merge.py --dest handoff/checks/r26_merge_trial/in"""
import json, os, re, glob, shutil, argparse, collections
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))).replace(os.sep, '/')
WORK = ROOT + '/handoff/checks/r24_read/rejudge_2026-12/legacy'
SRC_OUT = ROOT + '/handoff/checks/r25_recode/out'
BIB = ('name', 'title', 'link', 'year', 'venue', 'pub_year', 'grade', 'E', 'P1', 'P2', 'P3', 'title_detail', 'venue_detail')
TOP_DROP = {'derived', 'id', 'name', 'title', 'link', 'year', 'venue', 'pub_year', 'E', 'P1', 'P2', 'P3'}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dest', required=True)
    a = ap.parse_args()
    dest = a.dest if os.path.isabs(a.dest) else ROOT + '/' + a.dest
    os.makedirs(dest + '/out', exist_ok=True); os.makedirs(dest + '/merge_in', exist_ok=True)
    files = {}
    for f in sorted(glob.glob(SRC_OUT + '/b*.json')):
        files[os.path.basename(f)] = json.load(open(f, encoding='utf-8'))
    where = {r['id']: fn for fn, d in files.items() for r in d['rows']}
    keys = sorted(f[:-5] for f in os.listdir(WORK + '/final_new'))
    stored, man = {}, {'papers': {}, 'collisions': [], 'removed': [], 'added': []}
    for k in keys:
        base = json.load(open(f'{WORK}/base/{k}.json', encoding='utf-8'))['rows']
        new = json.load(open(f'{WORK}/final_new/{k}.json', encoding='utf-8'))['rows']
        old_ids = [r['id'] for r in base]
        new_ids = [r['id'] for r in new]
        host = next((where[i] for i in old_ids if i in where), None)
        if host is None:
            raise SystemExit(f'no host batch file for {k}: {old_ids}')
        d = files[host]
        d['rows'] = [r for r in d['rows'] if r['id'] not in set(old_ids)]
        for i in new_ids:
            if i in where and i not in old_ids:      # id used by a coded row that is not one of the old included rows (e.g. a row moved to the exclusion list)
                man['collisions'].append({'paper': k, 'id': i, 'in': where[i]})
        for r in new:
            c = {kk: v for kk, v in r.items() if kk not in TOP_DROP}
            c['id'] = r['id']
            c['detail'] = {'name': r.get('name', ''), 'E': r.get('E', ''), 'P1': r.get('P1', ''), 'P2': r.get('P2', ''), 'P3': r.get('P3', '')}
            c.setdefault('codebook_version', r.get('codebook_version'))
            d['rows'].append(c)
            stored[r['id']] = {b: r.get(b) for b in BIB if b in r}
        man['papers'][k] = {'old': old_ids, 'new': new_ids, 'host': host}
        man['removed'] += [i for i in old_ids if i not in new_ids]
        man['added'] += [i for i in new_ids if i not in old_ids]
    for fn, d in files.items():
        json.dump(d, open(f'{dest}/out/{fn}', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    json.dump(stored, open(dest + '/merge_in/stored.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    json.dump(man, open(dest + '/manifest.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('papers', len(keys), 'removed', len(man['removed']), 'added', len(man['added']), 'collisions', len(man['collisions']), man['collisions'][:5])


if __name__ == '__main__':
    main()
