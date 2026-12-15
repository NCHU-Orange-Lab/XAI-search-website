"""Model-model agreement (design §10): Cohen's kappa with 95% bootstrap CI per field, coder1 vs coder2,
and each coder vs the final data (xai/data/loops_v6.json after the draft5 merge).
Single-valued fields: nominal kappa. List fields (M2, behavior): exact-set agreement and macro-averaged per-code binary kappa.
pi3: coded L2 vs not (as in §10) and the derived three-way pi3. mech: derived by xai/v6/derive.py from each coder's row.
Writes handoff/checks/r25_agree/kappa.json and prints a table.
Usage: python -X utf8 kappa_agree.py [--reference-label LABEL]"""
import argparse, hashlib, json, glob, os, sys, random, collections
from pathlib import Path
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))).replace('\\', '/')
sys.path.insert(0, ROOT + '/xai/v6')
import derive as D  # noqa: E402
A = ROOT + '/handoff/checks/r25_agree'


def load(coder):
    rows = {}
    for f in sorted(glob.glob(f'{A}/{coder}/a*.json')):
        for r in json.load(open(f, encoding='utf-8'))['rows']:
            rows[r['id']] = r
    return rows


c1, c2 = load('coder1'), load('coder2')
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--reference-label', help='Label for the formal data revision in the website report')
args = parser.parse_args()
reference = Path(ROOT, 'xai/data/loops_v6.json').read_bytes()
final = {r['id']: r for r in json.loads(reference)}
sample = json.load(open(A + '/sample.json', encoding='utf-8'))['ids']


def lst(v):
    return v if isinstance(v, list) else ([] if v in (None, '') else [v])


def feats(r):
    d = D.derive(dict(r))
    b20 = 'B20' in (r.get('boundary') or '')
    f = {'U1': r.get('U1'), 'U6_override': 'yes' if (r.get('U6_override') or '') else 'no', 'R1': r.get('R1'),
         'R2': r.get('R2'), 'R5': r.get('R5'), 'U2': r.get('U2'), 'pi2': r.get('pi2'), 'edit_read': r.get('edit_read'),
         'gen_operator': r.get('gen_operator') if b20 else None, 'remove_target': r.get('remove_target'),
         'localize_only': r.get('localize_only'), 'modality': r.get('modality'),
         'pi3_L2': 'L2' if r.get('pi3') == 'L2' else 'not L2', 'period': r.get('period') if r.get('pi3') == 'L2' else None,
         'pi3_derived': d['pi3'], 'mech': d['mech'], 'exclude': r.get('exclude') or 'none',
         'M2': frozenset(lst(r.get('M2'))), 'behavior': frozenset(lst(r.get('behavior')))}
    return f


SINGLE = ['mech', 'U1', 'R1', 'pi3_L2', 'pi3_derived', 'period', 'R2', 'R5', 'U2', 'pi2', 'edit_read', 'gen_operator',
          'remove_target', 'localize_only', 'modality', 'U6_override', 'exclude']
LISTF = ['M2', 'behavior']


def kappa(pairs):
    pairs = [(a, b) for a, b in pairs if a is not None and b is not None]
    n = len(pairs)
    if n == 0:
        return None, 0, None
    po = sum(a == b for a, b in pairs) / n
    ca, cb = collections.Counter(a for a, _ in pairs), collections.Counter(b for _, b in pairs)
    pe = sum(ca[k] * cb[k] for k in set(ca) | set(cb)) / n / n
    k = None if pe >= 1 else (po - pe) / (1 - pe)
    return k, n, po


def boot(pairs, fn, B=2000, seed=7):
    rng = random.Random(seed)
    vals = []
    for _ in range(B):
        s = [pairs[rng.randrange(len(pairs))] for _ in pairs]
        v = fn(s)
        if v is not None:
            vals.append(v)
    if len(vals) < B * 0.5:
        return None
    vals.sort()
    return [round(vals[int(0.025 * len(vals))], 3), round(vals[int(0.975 * len(vals)) - 1], 3)]


def macro_k(pairs):
    codes = set().union(*[a | b for a, b in pairs]) if pairs else set()
    ks = [kappa([(c in a, c in b) for a, b in pairs])[0] for c in codes]
    ks = [k for k in ks if k is not None]
    return sum(ks) / len(ks) if ks else None


def compare(X, Y, ids):
    res = {}
    fx = {i: feats(X[i]) for i in ids}
    fy = {i: feats(Y[i]) for i in ids}
    for f in SINGLE:
        pairs = [(fx[i][f], fy[i][f]) for i in ids if fx[i][f] is not None and fy[i][f] is not None]
        k, n, po = kappa(pairs)
        res[f] = {'kappa': None if k is None else round(k, 3), 'n': n, 'agree': None if po is None else round(po, 3),
                  'ci95': boot(pairs, lambda s: kappa(s)[0]) if n >= 10 else None,
                  'disagreements': [i for i in ids if fx[i][f] is not None and fy[i][f] is not None and fx[i][f] != fy[i][f]]}
    for f in LISTF:
        pairs = [(fx[i][f], fy[i][f]) for i in ids]
        res[f] = {'exact_set_agree': round(sum(a == b for a, b in pairs) / len(pairs), 3) if pairs else None,
                  'macro_code_kappa': None if macro_k(pairs) is None else round(macro_k(pairs), 3), 'n': len(pairs),
                  'ci95_macro': boot(pairs, macro_k) if len(pairs) >= 10 else None}
    return res


both = [i for i in sample if i in c1 and i in c2]
out = {'n_sample': len(sample), 'n_both_coded': len(both),
       'n_paired_final': sum(i in final for i in both),
       'missing_final': [i for i in sample if i not in final],
       'reference_label': args.reference_label, 'reference_sha256': hashlib.sha256(reference).hexdigest(),
       'missing_coder1': [i for i in sample if i not in c1], 'missing_coder2': [i for i in sample if i not in c2],
       'coder1_vs_coder2': compare(c1, c2, both)}
for name, X in (('coder1', c1), ('coder2', c2)):
    ids = [i for i in sample if i in X and i in final]
    out[f'{name}_vs_data'] = compare(X, final, ids)
json.dump(out, open(A + '/kappa.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=list)
print(f"sample {len(sample)}  coded by both {len(both)}")
print(f"{'field':14} {'k(c1,c2)':>9} {'95% CI':>16} {'n':>4} {'agree':>6} | {'k(c1,data)':>10} {'k(c2,data)':>10}")
for f in SINGLE:
    a, b, c = out['coder1_vs_coder2'][f], out['coder1_vs_data'][f], out['coder2_vs_data'][f]
    print(f"{f:14} {str(a['kappa']):>9} {str(a['ci95']):>16} {a['n']:>4} {str(a['agree']):>6} | {str(b['kappa']):>10} {str(c['kappa']):>10}")
for f in LISTF:
    a, b, c = out['coder1_vs_coder2'][f], out['coder1_vs_data'][f], out['coder2_vs_data'][f]
    print(f"{f:14} macro-k {a['macro_code_kappa']} CI {a['ci95_macro']} exact {a['exact_set_agree']} | data {b['macro_code_kappa']} {c['macro_code_kappa']}")
