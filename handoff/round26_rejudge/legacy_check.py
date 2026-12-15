"""Check a legacy re-judge output <WORK>/legacy/<src>/<key>.json against its base and with xai/v6/check_batch.py.
src = rj | arb | fix (auto: fix, then arb, then rj). The output must have "rows": the complete new rows of this paper (flat legacy
format, no 'derived'); every base row id must be kept or listed in "removed_row_ids"; new ids must follow the paper's
id pattern. Prints check_batch output; exit 1 on any ERROR. --write copies the chosen file to <WORK>/legacy/final_new/.
Usage: python -X utf8 legacy_check.py (--paper <key> | --all) [--src auto|rj|arb] [--write]"""
import json, os, sys, subprocess, tempfile, shutil, argparse
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))).replace('\\', '/')
WORK = ROOT + '/handoff/checks/r24_read/rejudge_2026-12/legacy'
CB = ROOT + '/xai/v6/check_batch.py'


def load(p):
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else None


def check(k, src):
    base = load(f'{WORK}/base/{k}.json')
    if src in ('auto', 'fix') and os.path.exists(f'{WORK}/fix/{k}.json'):
        sp = f'{WORK}/fix/{k}.json'
    elif src in ('auto', 'arb') and os.path.exists(f'{WORK}/arb/{k}.json'):
        sp = f'{WORK}/arb/{k}.json'
    else:
        sp = f'{WORK}/rj/{k}.json'
    o = load(sp)
    if base is None or o is None:
        return 1, f'{k}: missing base or {sp}', None
    err = []
    if o.get('paper_key') != k:
        err.append(f"paper_key {o.get('paper_key')!r}")
    rows = o.get('rows')
    if not isinstance(rows, list):
        return 1, f'{k}: rows missing', None
    old = {r['id'] for r in base['rows']}
    new = [r.get('id') for r in rows]
    if len(set(new)) != len(new):
        err.append('duplicate row ids')
    gone = old - set(new)
    if gone - set(o.get('removed_row_ids') or []):
        err.append(f'base rows dropped without removed_row_ids: {sorted(gone - set(o.get("removed_row_ids") or []))}')
    for r in rows:
        if 'derived' in r:
            err.append(f"{r.get('id')}: remove 'derived' (recomputed at merge)")
    tmp = tempfile.mkdtemp()
    try:
        p = tmp + '/rows.json'
        json.dump({'rows': rows}, open(p, 'w', encoding='utf-8'), ensure_ascii=False)
        r = subprocess.run([sys.executable, '-X', 'utf8', CB, p], capture_output=True, text=True, encoding='utf-8')
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    out = r.stdout.strip()
    rc = 1 if (err or r.returncode) else 0
    return rc, f'{k}: ' + ('; '.join(err) if err else 'structure ok') + '\n' + out, sp


def main():
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument('--paper'); g.add_argument('--all', action='store_true')
    ap.add_argument('--src', default='auto', choices=['auto', 'rj', 'arb', 'fix'])
    ap.add_argument('--write', action='store_true')
    a = ap.parse_args()
    keys = [a.paper] if a.paper else [k for b in load(WORK + '/batches.json') for k in b['ids']]
    bad = 0
    os.makedirs(WORK + '/final_new', exist_ok=True)
    for k in keys:
        rc, msg, sp = check(k, a.src)
        print(msg)
        bad += rc
        if a.write and not rc:
            shutil.copyfile(sp, f'{WORK}/final_new/{k}.json')
    print('papers', len(keys), 'with errors', bad)
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
