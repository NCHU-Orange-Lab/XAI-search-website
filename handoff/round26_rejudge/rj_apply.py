"""Apply a re-judge file onto the current round-24 final file (final files are never modified by this script).
Source of decisions: <WORK>/fix/<id>.json (2026-12-01 R-decision fixes) if it exists, else <WORK>/arb/<id>.json, else <WORK>/rj/<id>.json (same format, see REJUDGE.md §3).
  verdict exclude   -> excluded paper (rows = [])
  new_rows          -> replace all rows
  decisions[change] -> applied to the row with that row_id (field may be 'detail.<f>'); logged in row['changes'] with by = 'rejudge'
Output: --dry-run prints the qa_r24 final-stage result of the would-be file; --write writes <WORK>/final_new/<id>.json.
Usage: python -X utf8 rj_apply.py (--paper <id> | --batch rjNNN | --all) (--dry-run | --write) [--src rj|arb|auto]"""
import json, os, sys, copy, argparse, subprocess, tempfile, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))).replace('\\', '/')
R24 = ROOT + '/handoff/checks/r24_read'
WORK = R24 + '/rejudge_2026-12'
QA = ROOT + '/handoff/round24_tools/qa_r24.py'


def load(p):
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else None


def source(aid, src):
    if src in ('auto', 'fix') and os.path.exists(f'{WORK}/fix/{aid}.json'):
        return f'{WORK}/fix/{aid}.json'
    if src == 'fix':
        return None
    if src in ('auto', 'arb') and os.path.exists(f'{WORK}/arb/{aid}.json'):
        return f'{WORK}/arb/{aid}.json'
    if src == 'arb':
        return None
    return f'{WORK}/rj/{aid}.json'


def build(aid, src='auto'):
    base = load(f'{R24}/final/{aid}.json')
    if base is None:
        return None, ['base final missing']
    sp = source(aid, src)
    j = load(sp) if sp else None
    if j is None:
        return None, [f're-judge file missing ({src})']
    if j.get('paper') != aid:
        return None, [f"re-judge paper field {j.get('paper')!r}"]
    out = copy.deepcopy(base)
    log = []
    jv = j.get('verdict')
    if jv == 'exclude':
        out.update(verdict='exclude', exclusion_category=j.get('exclusion_category'), reason=j.get('reason') or out.get('reason'), rows=[])
        log.append({'action': 'verdict -> exclude', 'category': j.get('exclusion_category')})
    else:
        if jv == 'include' and base.get('verdict') == 'exclude' and not j.get('new_rows'):
            return None, ['re-judge verdict include but no new_rows']
        if j.get('new_rows'):
            out.update(verdict='include', exclusion_category=None, rows=copy.deepcopy(j['new_rows']))
            if jv == 'include':
                out['reason'] = j.get('reason') or out.get('reason')
            log.append({'action': 'rows replaced by re-judge new_rows', 'n': len(j['new_rows'])})
        byid = {r.get('id'): r for r in out['rows']}
        for d in j.get('decisions') or []:
            if d.get('decision') != 'change':
                continue
            r = byid.get(d.get('row_id'))
            if r is None:
                if j.get('new_rows'):
                    continue
                return None, [f"decision for unknown row_id {d.get('row_id')}"]
            f = d.get('field', '')
            if f.startswith('detail.'):
                r.setdefault('detail', {})[f[7:]] = d.get('final')
            else:
                old = r.get(f)
                r[f] = d.get('final')
                r.setdefault('changes', []).append({'field': f, 'old': old, 'new': d.get('final'), 'by': 'rejudge',
                                                    'evidence': d.get('evidence'), 'rule': d.get('reason')})
            log.append({'row_id': d.get('row_id'), 'field': f, 'final': d.get('final')})
    out['rejudge_applied'] = {'source': os.path.relpath(sp, ROOT).replace('\\', '/'), 'log': log}
    return out, []


def qa(aid, obj):
    tmp = tempfile.mkdtemp()
    try:
        os.makedirs(tmp + '/final')
        json.dump(obj, open(f'{tmp}/final/{aid}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        r = subprocess.run([sys.executable, '-X', 'utf8', QA, '--root', tmp, '--paper', aid, '--stage', 'final'],
                           capture_output=True, text=True, encoding='utf-8')
        return r.returncode, r.stdout.strip()
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument('--paper'); g.add_argument('--batch'); g.add_argument('--all', action='store_true')
    m = ap.add_mutually_exclusive_group(required=True)
    m.add_argument('--dry-run', action='store_true'); m.add_argument('--write', action='store_true')
    ap.add_argument('--src', default='auto', choices=['auto', 'rj', 'arb', 'fix'])
    a = ap.parse_args()
    batches = load(WORK + '/batches.json') or []
    if a.paper:
        ids = [a.paper]
    elif a.batch:
        ids = next(b['ids'] for b in batches if b['batch'] == a.batch)
    else:
        ids = [p for b in batches for p in b['ids']]
    os.makedirs(WORK + '/final_new', exist_ok=True)
    bad = 0
    for aid in ids:
        obj, err = build(aid, a.src)
        if err:
            print('NOT BUILT', aid, err); bad += 1; continue
        rc, out = qa(aid, obj)
        print(out)
        if rc:
            bad += 1
        if a.write and not rc:
            json.dump(obj, open(f'{WORK}/final_new/{aid}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
