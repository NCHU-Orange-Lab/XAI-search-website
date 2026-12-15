"""Collect subagent row files into the repo files for the round-20 patch, applying judge decisions.
  REPO/xai/data/r20_rows.json      included rows (36 keys, validated)
  REPO/xai/data/r20_excluded.json  excluded papers with category and reason
  REPO/xai/data/r20_screen.json    every screened candidate (id, title, verdict likely/maybe, route guess, note, read status)
  REPO/xai/data/r20_review.json    verification / judging statistics per paper (for the page and HANDOFF)
Order per paper: rows/<id>.json (annotation) -> judge/<id>.json (decisions on the verifier's "error" proposals) -> normalise.
Normalisation: R1 wording so audit.py r4rule recognises 'trained <x> probe'; R4 recomputed by r4rule; obf null unless risky.
Usage: python collect_rows.py <scratchpad> <repo>"""
import sys, os, json, glob, re, collections
S, R = sys.argv[1], sys.argv[2]
L = json.load(open(os.path.join(R, 'xai', 'data', 'loops.json'), encoding='utf-8'))
KEYS = [k for k in L[0].keys()]
src = open(os.path.join(R, 'handoff', 'checks', 'audit.py'), encoding='utf-8').read()
ns = {}; exec('import re\n' + src[src.index('EXPLICIT_KEYS'):src.index('mism=')], ns)
def risky(x):
    u = str(x.get('U6', '')).lower()
    return x.get('pi3') == 'L2' and 'parameter' in str(x.get('M3', '')) and ('rl / preference' in u or 'direct differentiable' in u) and 'indirect' not in u
inc, exc, fixes, review = [], [], collections.Counter(), []
# the screen recorded 2607.28590 (VAD) under the wrong id 2607.28700 (a paper that is not in the search results);
# the file read under the wrong id is ignored and the screen entry is mapped to the right id
ID_FIX = {'2607.28700': '2607.28590'}
SKIP = set(ID_FIX)
# manual fixes after the validator (codebook consistency: becomes objective => U1 training)
MANUAL = {
 'x2605.15828': {'pi1': 'continuous proportional (fixed per-channel weights w_l[c] from the task-wise Fisher scale the block-wise MSE calibration loss, Eq. 16; post-hoc calibration, not training)'},
 'x2607.25907': {'pi1': 'iterative search / optimization (GCG prompt search whose score is the negated eval-awareness latent −f(t) plus fluency and task-KL terms, Eq. 3; top-128 candidates per position)'},
 'x2601.13018': {'year': 2025},   # presented at EAI AFRICOMM 2025 before the 2026 arXiv version (year = first public)
 'x2601.18939': {'year': 2025},   # NeurIPS 2025 workshops (CogInterp; Reliable ML) before the 2026 arXiv version
 'x2602.13286': {'year': 2025},   # CBMI 2025 before the 2026 arXiv version
 # link check (handoff/checks/linkcheck_r21.txt): use the arXiv-registered title, keep the title printed in the paper body
 'x2605.01733': {'title': 'Query-Dependent Use of Generated Descriptions for Reliable Visual Question Answering (title in the paper body: GEASS: Gated Evidence-Adaptive Selective Caption Trust for Vision-Language Models)'},
 'x2606.08408': {'title': 'TimpaTeks: Automatic In-place Text Sequence Modification via Diffusion Language Model Steering (title in the paper body: TimpaTeks: Token Localization for Masked Diffusion Language Model Text Editing)'},
 **{rid: {'title': 'Probe-Geometry Alignment: Erasing the Cross-Sequence Memorization Signature Below Chance (title in the v4 paper body: Probe-Geometry Alignment: Auditing and Suppressing Representational Memorization in Language Models)'} for rid in ['x2605.01699', 'x2605.01699-2', 'x2605.01699-3', 'x2605.01699-4']},
 'x2607.25907-2': {'pi1': 'iterative search / optimization (GCG prompt search whose score is the negated SAE feature −f_sae plus fluency and KL terms, Eq. 3)'},
}
for f in sorted(glob.glob(os.path.join(S, 'rows', '*.json'))):
    d = json.load(open(f, encoding='utf-8')); pid = d['paper']
    if pid in SKIP: continue
    rows = [dict(x) for x in (d.get('loops') or [])]
    verdict = d.get('verdict'); cat = d.get('exclusion_category'); reason = d.get('reason', '')
    vf = os.path.join(S, 'verify', pid + '.json'); jf = os.path.join(S, 'judge', pid + '.json')
    rv = dict(paper=pid, verified=os.path.exists(vf), errors=0, debatable=0, e_checked=0, e_ok=0, judged=os.path.exists(jf), changes=0, verdict_flip=None)
    if rv['verified']:
        v = json.load(open(vf, encoding='utf-8'))
        rv['errors'] = sum(1 for c in v.get('row_checks') or [] if c.get('severity') == 'error') + (1 if v.get('proposed_verdict') else 0)
        rv['debatable'] = sum(1 for c in v.get('row_checks') or [] if c.get('severity') == 'debatable')
        rv['e_checked'] = v.get('e_checked') or 0; rv['e_ok'] = v.get('e_ok') or 0
    if rv['judged']:
        j = json.load(open(jf, encoding='utf-8'))
        jv = j.get('verdict', 'keep')
        if jv in ('include', 'exclude') and jv != verdict:
            rv['verdict_flip'] = f'{verdict}->{jv}'; verdict = jv
            if jv == 'exclude':
                rows = []; cat = j.get('exclusion_category') or 'other'; reason = j.get('reason', '')
        if j.get('new_rows'):
            rows = [dict(x) for x in j['new_rows']]; rv['changes'] += 1
        by = {x.get('id'): x for x in rows}
        for dcs in j.get('decisions') or []:
            if dcs.get('decision') == 'change' and dcs.get('row_id') in by and dcs.get('field') in KEYS:
                val = dcs.get('final')
                if dcs['field'] == 'year':
                    try: val = int(val)
                    except Exception: pass
                if dcs['field'] == 'obf' and val in ('null', 'None', '', 'N/A'): val = None
                by[dcs['row_id']][dcs['field']] = val; rv['changes'] += 1
    review.append(rv)
    if verdict == 'exclude':
        exc.append(dict(id=pid, category=cat, reason=reason)); continue
    for x in rows:
        for k, v in MANUAL.get(x.get('id'), {}).items(): x[k] = v; fixes['manual consistency fix'] += 1
        r1 = x.get('R1', '')
        m = re.match(r'(linear direction / probe|linear direction) \((trained [a-z\- ]*?probe)', r1)
        if m and 'trained probe' not in r1:
            x['R1'] = r1.replace(m.group(2), 'trained probe: ' + m.group(2), 1); fixes['R1 trained-probe wording'] += 1
        if x.get('obf') in ('null', 'None', '', 'N/A'): x['obf'] = None
        if isinstance(x.get('obf'), str) and re.match(r'(yes|no)\b', x['obf'].strip().lower()) and x['obf'] not in ('yes', 'no'):
            x['obf'] = x['obf'].strip().lower()[:3].strip(); fixes['obf value normalised to yes/no'] += 1
        if isinstance(x.get('year'), str) and str(x['year']).isdigit(): x['year'] = int(x['year'])
        if not risky(x) and x.get('obf') is not None: x['obf'] = None; fixes['obf cleared on non-risky row'] += 1
        r4 = ns['r4rule'](x)
        if r4 != x.get('R4'): x['R4'] = r4; fixes['R4 recomputed by rule'] += 1
        inc.append({k: x.get(k) for k in KEYS})
meta = {c['id']: c for c in json.load(open(os.path.join(S, 'search', 'results.json'), encoding='utf-8'))}
done = {os.path.basename(f)[:-5] for f in glob.glob(os.path.join(S, 'rows', '*.json'))}
scr, seen = [], set()
for k in range(1, 7):
    for ln in open(os.path.join(S, 'search', f'screen{k}.txt'), encoding='utf-8'):
        p = ln.rstrip('\n').split('\t')
        if len(p) >= 4 and re.match(r'\d{4}\.\d{4,5}$', p[0].strip()) and ID_FIX.get(p[0].strip(), p[0].strip()) not in seen:
            aid = ID_FIX.get(p[0].strip(), p[0].strip()); seen.add(aid); c = meta.get(aid, {})
            scr.append(dict(id=aid, title=c.get('title', ''), comment=c.get('comment', ''), verdict=p[1].strip(), route=p[2].strip()[:2], note=p[3].strip(), read=aid in done))
D = os.path.join(R, 'xai', 'data')
json.dump(inc, open(os.path.join(D, 'r20_rows.json'), 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1)
json.dump(exc, open(os.path.join(D, 'r20_excluded.json'), 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1)
json.dump(scr, open(os.path.join(D, 'r20_screen.json'), 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=0)
json.dump(review, open(os.path.join(D, 'r20_review.json'), 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=0)
print('included rows', len(inc), '| excluded papers', len(exc), '| screened', len(scr), 'read', sum(s['read'] for s in scr))
print('verified', sum(r['verified'] for r in review), 'judged', sum(r['judged'] for r in review), 'verdict flips', collections.Counter(r['verdict_flip'] for r in review if r['verdict_flip']))
print('fields changed by judges', sum(r['changes'] for r in review), '| E numbers', sum(r['e_ok'] for r in review), '/', sum(r['e_checked'] for r in review))
print('normalisation fixes', dict(fixes))
