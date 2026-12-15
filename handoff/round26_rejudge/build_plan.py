"""Build the round-26 re-judge plan (第 24 輪規則裁定後的重判).
For every paper whose round-24 rule_questions belong to an issue (T/S decided by the user; O/C kept as the judge's
provisional ruling), write <WORK>/plan/<id>.json with: fulltext path, the issues it belongs to with the user's decision
text, this paper's own questions (row_id, field, why_unclear, provisional), and group the papers into batches of 4.
Extra papers (e.g. flagged by screening) can be added with --extra <json list of {paper, reasons}>.
Usage: python -X utf8 build_plan.py [--extra flagged.json --tag screen]"""
import json, os, re, sys, collections, argparse
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))).replace('\\', '/')
R24 = ROOT + '/handoff/checks/r24_read'
WORK = R24 + '/rejudge_2026-12'
CACHE = ROOT + '/handoff/fulltext_cache/papers'


def load(p):
    return json.load(open(p, encoding='utf-8'))


def issue_tags():
    """reproduce the T/S/O/C numbering of RULE_QUESTIONS_THEMES_2026-11-30.md (same sort as its generator)"""
    Q = load(R24 + '/RULE_QUESTIONS_2026-11-30.json')
    T = load(R24 + '/RULE_QUESTIONS_THEMES_2026-11-30.json')['issues']
    cnt, qid = collections.Counter(), {}
    for q in Q:
        g = q['group'].split('（')[0]
        cnt[g] += 1
        qid[f'{g}-{cnt[g]:03d}'] = q
    gen = sorted([i for i in T if not i['is_case_specific']], key=lambda i: (-len(i['qids']), i['refs'][0]))
    case = [i for i in T if i['is_case_specific']]
    big = [i for i in gen if len(i['qids']) >= 3]
    two = [i for i in gen if len(i['qids']) == 2]
    one = [i for i in gen if len(i['qids']) == 1]
    tagged = ([(f'T{n:02d}', i) for n, i in enumerate(big, 1)] + [(f'S{n:02d}', i) for n, i in enumerate(two, 1)] +
              [(f'O{n:03d}', i) for n, i in enumerate(one, 1)] + [(f'C{n:02d}', i) for n, i in enumerate(case, 1)])
    md = open(R24 + '/RULE_QUESTIONS_THEMES_2026-11-30.md', encoding='utf-8').read()
    for t, i in tagged:   # guard: numbering must match the published md
        assert (f'### {t} ' + i['title']) in md or (f'| {t} | ' + i['title']) in md, t
    return tagged, qid


def decisions():
    """user decisions keyed by tag: T01–T09 from RULE_DECISIONS_R24.md, others from the two form submissions"""
    md = open(R24 + '/RULE_DECISIONS_R24.md', encoding='utf-8').read()
    out = {}
    for m in re.finditer(r'^## (T0\d) · (.+?)\n(.*?)(?=^## )', md, re.S | re.M):
        out[m.group(1)] = m.group(3).strip()
    for m in re.finditer(r'^### ([TS]\d\d) · (.+?)\n\n- \*\*使用者選擇\*\*：(.+?)\n', md, re.M):
        out[m.group(1)] = m.group(3).strip()
    q = {}
    for m in re.finditer(r'^### (Q\d\d) · (.+?)（相關：(.*?)）\n\n- \*\*使用者選擇\*\*：(.+?)\n', md, re.M):
        q[m.group(1)] = {'title': m.group(2), 'related': m.group(3).split('、'), 'decision': m.group(4)}
    sup = md[md.find('## 定稿前的補充決定'):md.find('## 條文套用紀錄')]
    return out, q, sup


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--extra')
    ap.add_argument('--tag', default='questions')
    a = ap.parse_args()
    tagged, qid = issue_tags()
    dec, qdec, sup = decisions()
    assert all(t in dec for t, _ in tagged if t[0] in 'TS'), [t for t, _ in tagged if t[0] in 'TS' and t not in dec]
    plan = collections.defaultdict(lambda: {'issues': [], 'questions': [], 'extra_reasons': []})
    for t, i in tagged:
        for x in i['qids']:
            q = qid[x]
            p = plan[q['paper']]
            p['batch_r24'] = q['batch']
            if not any(z['tag'] == t for z in p['issues']):
                kind = 'decided' if t[0] in 'TS' else 'provisional_kept'
                rel = [k for k, v in qdec.items() if t in v['related']]
                p['issues'].append({'tag': t, 'kind': kind, 'title': i['title'],
                                    'user_decision': dec.get(t) if kind == 'decided' else
                                    '使用者 2026-12-01 決定：O／C 議題不另裁定，維持裁判的暫判；重判時若新條文已涵蓋就依新條文，否則保留暫判並在 notes 註明。',
                                    'related_Q': {k: qdec[k]['decision'] for k in rel}})
            p['questions'].append({'qid': x, 'issue': t, 'row_id': q['row_id'], 'field': q['field'], 'rule': q['rule'],
                                   'why_unclear': q['why_unclear'], 'options': q['options'], 'provisional': q['provisional']})
    if a.extra:
        idx = {p: b['batch'] for b in load(R24 + '/batches/index.json') for p in b['ids']}
        for e in load(a.extra):
            p = plan[e['paper']]
            p.setdefault('batch_r24', idx.get(e['paper']))
            p['extra_reasons'] += e['reasons']
    os.makedirs(WORK + '/plan', exist_ok=True)
    ids = sorted(plan, key=lambda p: (plan[p].get('batch_r24') or '', p))
    for p in ids:
        d = plan[p]
        ft = f'{CACHE}/{p}.txt'
        d.update(paper=p, fulltext=ft if os.path.exists(ft) else None,
                 final=f'{R24}/final/{p}.json', verify=f'{R24}/verify/{p}.json', judge=f'{R24}/judge/{p}.json',
                 supplementary_decisions=sup.strip())
        json.dump(d, open(f'{WORK}/plan/{p}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    if not a.extra:
        batches = [{'batch': f'rj{n:03d}', 'ids': ids[i:i + 4], 'set': a.tag} for n, i in enumerate(range(0, len(ids), 4))]
        json.dump(batches, open(WORK + '/batches.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('papers', len(ids), 'batches', len(batches), 'no fulltext', [p for p in ids if not plan[p].get('fulltext')])


if __name__ == '__main__':
    main()
