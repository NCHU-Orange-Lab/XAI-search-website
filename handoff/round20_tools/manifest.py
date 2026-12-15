"""Build reading manifests: groups of N likely candidates that are downloaded and not yet annotated.
Usage: python manifest.py <scratchpad> <group size> <max groups> screen2.txt ...  -> prints one manifest block per group
and writes them to SCRATCH/search/manifests/mNNN.txt (numbering continues from existing files)."""
import sys, os, re, json, glob
S = sys.argv[1]; N = int(sys.argv[2]); MAXG = int(sys.argv[3]); files = sys.argv[4:]
meta = {c['id']: c for c in json.load(open(os.path.join(S, 'search', 'results.json'), encoding='utf-8'))}
done = {os.path.basename(f)[:-5] for f in glob.glob(os.path.join(S, 'rows', '*.json'))}
os.makedirs(os.path.join(S, 'search', 'manifests'), exist_ok=True)
assigned = set()
for f in glob.glob(os.path.join(S, 'search', 'manifests', 'm*.txt')):
    assigned |= set(re.findall(r'^ID (\S+)', open(f, encoding='utf-8').read(), re.M))
ids = []
for f in files:
    for ln in open(os.path.join(S, 'search', f), encoding='utf-8'):
        p = ln.rstrip('\n').split('\t')
        if len(p) >= 4 and p[1].strip() in ('likely',) + (('maybe',) if 'MAYBE' in os.environ else ()) and re.match(r'\d{4}\.\d{4,5}$', p[0].strip()):
            aid = p[0].strip()
            txt = os.path.join(S, 'papers', aid + '.txt')
            if aid in done or aid in assigned or not (os.path.exists(txt) and os.path.getsize(txt) > 5000): continue
            ids.append((aid, p[2].strip(), p[3].strip()))
start = len(glob.glob(os.path.join(S, 'search', 'manifests', 'm*.txt')))
for g in range(min(MAXG, (len(ids) + N - 1) // N)):
    grp = ids[g * N:(g + 1) * N]
    out = []
    for aid, route, why in grp:
        c = meta.get(aid, {})
        out.append(f"ID {aid}\nTITLE {c.get('title','')}\nARXIV_COMMENT {c.get('comment','') or '(none)'}\nFIRST_SUBMITTED {c.get('published','')}\nTEXT {os.path.join(S, 'papers', aid + '.txt')}\nSCREEN_NOTE {route}: {why}\n")
    name = os.path.join(S, 'search', 'manifests', f'm{start + g + 1:03d}.txt')
    open(name, 'w', encoding='utf-8').write('\n'.join(out))
    print(name, [a for a, _, _ in grp])
print('remaining eligible after this run:', max(0, len(ids) - MAXG * N))
