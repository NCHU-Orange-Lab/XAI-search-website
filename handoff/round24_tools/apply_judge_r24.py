"""Apply judge decisions to reader rows -> OUT_ROOT/final/<id>.json (reader files are never modified).
Rules: no verify file -> not final (error). verify without errors / verdict change / split problem -> final = reader rows.
judge.verdict exclude -> excluded paper. judge.new_rows -> they replace the reader rows. Then every decision with
decision = change is applied to the row with that row_id (field may be 'detail.<f>'). Each final paper records judge_applied.
Usage: python -X utf8 apply_judge_r24.py --root OUT_ROOT (--paper <id> | --all) [--dry-run]
--dry-run writes nothing to final/ but prints the qa_r24 result of the would-be final file (used by judges)."""
import json, os, sys, copy, argparse, subprocess, tempfile, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))).replace('\\', '/')
QA = ROOT + '/handoff/round24_tools/qa_r24.py'


def load(p):
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else None


def needs_judge(v):
    return bool(v.get('proposed_verdict')) or v.get('split_ok') is False or \
        bool(v.get('verdict_debatable')) or bool(v.get('rule_questions')) or \
        any(x.get('severity') == 'error' or x.get('escalate') for x in v.get('row_checks') or [])


def build_final(root, aid):
    rows = load(f'{root}/rows/{aid}.json')
    if rows is None:
        return None, ['reader file missing']
    v = load(f'{root}/verify/{aid}.json')
    if v is None:
        return None, ['verify file missing']
    j = load(f'{root}/judge/{aid}.json')
    final = copy.deepcopy(rows)
    log = []
    if needs_judge(v) and j is None:
        return None, ['verify proposed changes but judge file missing']
    if j:
        jv = j.get('verdict')
        if jv == 'exclude':
            final.update(verdict='exclude', exclusion_category=j.get('exclusion_category'), reason=j.get('reason') or final.get('reason'), rows=[])
            log.append({'action': 'verdict -> exclude', 'category': j.get('exclusion_category')})
        else:
            if jv == 'include' and rows.get('verdict') == 'exclude' and not j.get('new_rows'):
                return None, ['judge verdict include but no new_rows']
            if j.get('new_rows'):
                final.update(verdict='include', exclusion_category=None, rows=copy.deepcopy(j['new_rows']))
                if jv == 'include':
                    final['reason'] = j.get('reason') or final.get('reason')
                log.append({'action': 'rows replaced by judge new_rows', 'n': len(j['new_rows'])})
            byid = {r.get('id'): r for r in final['rows']}
            for dcs in j.get('decisions') or []:
                if dcs.get('decision') != 'change':
                    continue
                r = byid.get(dcs.get('row_id'))
                if r is None:
                    if j.get('new_rows'):
                        continue          # decision refers to a reader row that the new rows replaced
                    return None, [f"decision for unknown row_id {dcs.get('row_id')}"]
                f = dcs.get('field', '')
                if f.startswith('detail.'):
                    r.setdefault('detail', {})[f[7:]] = dcs.get('final')
                else:
                    old = r.get(f)
                    r[f] = dcs.get('final')
                    r.setdefault('changes', []).append({'field': f, 'old': old, 'new': dcs.get('final'), 'by': 'judge',
                                                        'evidence': dcs.get('evidence'), 'rule': dcs.get('reason')})
                log.append({'row_id': dcs.get('row_id'), 'field': f, 'final': dcs.get('final')})
    final['judge_applied'] = log
    return final, []


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--root', required=True)
    ap.add_argument('--paper')
    ap.add_argument('--all', action='store_true')
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()
    root = a.root.rstrip('/\\')
    if a.paper:
        ids = [a.paper]
    else:
        idx = root + '/batches/index.json' if os.path.exists(root + '/batches/index.json') else ROOT + '/handoff/checks/r24_read/batches/index.json'
        ids = [p for b in json.load(open(idx, encoding='utf-8')) for p in b['ids']]
        # pre-decided papers (rows/ files written without a batch, e.g. withdrawn versions) are final as written
        ids += sorted(f[:-5] for f in os.listdir(root + '/rows') if f.endswith('.json') and f[:-5] not in ids
                      and (load(f'{root}/rows/{f}') or {}).get('pre_decided'))
    os.makedirs(root + '/final', exist_ok=True)
    bad = {}
    for aid in ids:
        pre = load(f'{root}/rows/{aid}.json')
        if pre and pre.get('pre_decided') and not os.path.exists(f'{root}/verify/{aid}.json'):
            final, err = dict(pre, judge_applied=[{'action': 'pre-decided, not verified', 'by': pre['pre_decided']}]), []
        else:
            final, err = build_final(root, aid)
        if err:
            bad[aid] = err
            continue
        if a.dry_run:
            tmp = tempfile.mkdtemp()
            os.makedirs(tmp + '/final')
            json.dump(final, open(f'{tmp}/final/{aid}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
            r = subprocess.run([sys.executable, '-X', 'utf8', QA, '--root', tmp, '--paper', aid, '--stage', 'final'],
                               capture_output=True, text=True, encoding='utf-8')
            print(r.stdout)
            shutil.rmtree(tmp, ignore_errors=True)
        else:
            json.dump(final, open(f'{root}/final/{aid}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for aid, err in bad.items():
        print('NOT FINAL', aid, err)
    if not a.dry_run:
        print('final written', len(ids) - len(bad), 'of', len(ids))
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
