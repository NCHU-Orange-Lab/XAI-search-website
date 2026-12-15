"""Validate subagent row files (SCRATCH/rows/*.json) against the codebook vocabulary and audit rules.
Usage: python validate_rows.py <scratchpad> <repo> [--summary]"""
import sys, os, json, re, glob, collections
S, R = sys.argv[1], sys.argv[2]
SUMMARY = '--summary' in sys.argv
L = json.load(open(os.path.join(R, 'xai', 'data', 'loops.json'), encoding='utf-8'))
KEYS = list(L[0].keys()); have = {x['id'] for x in L}
src = open(os.path.join(R, 'handoff', 'checks', 'audit.py'), encoding='utf-8').read()
ns = {}
# pull the pure functions out of audit.py (pfam, rfam, u2f, g1f, r4rule + key lists)
for name in ['def pfam', 'def rfam', 'def u2f', 'def g1f']:
    i = src.index(name); j = src.index('\ndef ', i + 1) if '\ndef ' in src[i + 1:] else len(src)
    j2 = src.find('\nfor x in L', i); j = min(j, j2) if j2 > 0 else j
    exec(src[i:j], ns)
i = src.index('EXPLICIT_KEYS'); j = src.index('mism=')
exec('import re\n' + src[i:j], ns)
probs = collections.defaultdict(list); rows = []; papers = []
for f in sorted(glob.glob(os.path.join(S, 'rows', '*.json'))):
    try:
        d = json.load(open(f, encoding='utf-8'))
    except Exception as e:
        probs['json'].append((os.path.basename(f), str(e)[:80])); continue
    papers.append(d)
    if d.get('verdict') not in ('include', 'exclude'): probs['verdict'].append((d.get('paper'), d.get('verdict')))
    if d.get('verdict') == 'include' and not d.get('loops'): probs['verdict'].append((d.get('paper'), 'include without loops'))
    for x in d.get('loops') or []:
        rows.append(x); rid = x.get('id')
        miss = set(KEYS) - set(x); extra = set(x) - set(KEYS)
        if miss or extra: probs['keys'].append((rid, sorted(miss), sorted(extra))); continue
        if rid in have: probs['id-clash'].append(rid)
        def bad(cat, msg): probs[cat].append((rid, msg))
        if x['route'] not in [f'C{i}' for i in range(1, 9)]: bad('enum', 'route ' + str(x['route']))
        if x['grade'] not in ('A', 'B', 'C'): bad('enum', 'grade ' + str(x['grade']))
        if x['pi3'] not in ('L0', 'L1', 'L2'): bad('enum', 'pi3 ' + str(x['pi3']))
        if x['framing'] not in ('method', 'analysis', 'evaluation'): bad('enum', 'framing ' + str(x['framing']))
        if x['R4'] not in ('explicit method', 'contrastive direction', 'heuristic statistic'): bad('enum', 'R4 ' + str(x['R4']))
        if x['pi2'] not in ('fixed rule', 'human', 'learned controller', 'other model') and not str(x['pi2']).startswith(('human', 'fixed rule', 'learned controller', 'other model')): bad('enum', 'pi2 ' + str(x['pi2']))
        if not str(x['U1']).startswith(('pre-training-data', 'training', 'post-hoc one-shot', 'inference')): bad('enum', 'U1 ' + str(x['U1']))
        if not isinstance(x['year'], int): bad('enum', 'year not int')
        if not str(x['link']).startswith('https://arxiv.org/abs/'): bad('link', x['link'])
        for k in ['name', 'title', 'R1', 'R2', 'pi1', 'U2', 'G1', 'E', 'P3', 'M2', 'M1', 'M3', 'V1', 'V3', 'U6']:
            if not str(x.get(k, '')).strip(): bad('empty', k)
        if x['pi3'] in ('L1', 'L2') and not str(x['period']).strip(): bad('period', 'L1/L2 without period')
        if ns['pfam'](x['pi1']) == 'other': bad('vocab-pi1', x['pi1'][:70])
        if ns['rfam'](x['R1']) == 'other': bad('vocab-R1', x['R1'][:70])
        if ns['u2f'](x['U2']) == 'other': bad('vocab-U2', x['U2'][:70])
        if ns['g1f'](x['G1']) == 'other': bad('vocab-G1', x['G1'][:70])
        r4 = ns['r4rule'](x)
        if r4 != x['R4']: bad('R4-rule', f"stored {x['R4']} rule {r4} | {x['R1'][:60]}")
        u1 = str(x['U1']); u6 = str(x['U6']).lower()
        if u1.startswith('inference') and not u6.startswith('none'): bad('U6', 'inference but U6 ' + u6)
        if u1.startswith('post-hoc') and not u6.startswith('none'): bad('U6', 'post-hoc but U6 ' + u6)
        if u1.startswith('pre-training-data') and 'indirect' not in u6: bad('U6', 'pre-training-data but U6 ' + u6)
        if ns['pfam'](x['pi1']) == 'becomes objective' and not u1.startswith('training'): bad('U6', 'becomes objective but U1 ' + u1)
        risky = x['pi3'] == 'L2' and 'parameter' in str(x['M3']) and ('rl / preference' in u6 or 'direct differentiable' in u6) and 'indirect' not in u6
        if risky and x['obf'] not in ('yes', 'no'): bad('obf', 'risky L2 without obf yes/no')
        if not risky and x['obf'] is not None: bad('obf-extra', f"obf={x['obf']} on non-risky row")
        if x['grade'] in 'AB' and re.search(r'figures? only|only in (the )?figure', x['E'] + ' ' + x['P3'], re.I): bad('grade-warn', 'A/B but text mentions figures only (check main results)')
ids = collections.Counter(x.get('id') for x in rows)
for k, v in ids.items():
    if v > 1: probs['dup-id'].append((k, v))
inc = [p for p in papers if p.get('verdict') == 'include']; exc = [p for p in papers if p.get('verdict') == 'exclude']
print(f'papers {len(papers)}: include {len(inc)} ({len(rows)} rows), exclude {len(exc)}')
print('exclusion categories', collections.Counter(p.get('exclusion_category') for p in exc))
print('problems', {k: len(v) for k, v in probs.items()})
for k, v in probs.items():
    for item in v[:40]: print(f'  [{k}]', item)
if SUMMARY:
    print('pi3', collections.Counter(x.get('pi3') for x in rows), 'grade', collections.Counter(x.get('grade') for x in rows))
    print('route', sorted(collections.Counter(x.get('route') for x in rows).items()))
    print('R4', collections.Counter(x.get('R4') for x in rows))
