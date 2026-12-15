"""Register one display label for non-formal mapping codes that received conflicting label_zh
across reviewed papers (display-only; keeps the first-used label, as in the b055 precedent)."""
import json, glob, collections, sys, argparse
from pathlib import Path
sys.path.insert(0, 'kb'); import candidate_facets as cf
from run_backfill import save
parser = argparse.ArgumentParser()
parser.add_argument('--through', help="Include pending batches only through this ID, using settled decisions first")
parser.add_argument('--revisions',type=Path,help="Prefer the QA-complete revisions in this directory")
args = parser.parse_args()
p = 'kb/rules/candidate_filters.json'; T = json.load(open(p, encoding='utf8')); reg = T['mappings']
labels = collections.defaultdict(list)
paths = sorted(glob.glob('kb/results/backfill/b*/decisions.jsonl'))
if args.revisions:
    def current_record(old):
        batch = Path(old).parent.name
        revised = args.revisions / batch / 'decisions.jsonl'
        if revised.exists() and (args.revisions.parent / 'qa' / (batch + '.json')).exists():
            return str(revised)
        return old
    paths = [current_record(path) for path in paths]
pending = sorted(glob.glob('kb/results/backfill_parallel/b*/b*/native/reader/outputs/*.json'))
if args.through:
    settled = {Path(p).parent.name for p in paths}
    pending = [p for p in pending if Path(p).parents[3].name <= args.through and Path(p).parents[3].name not in settled]
for f in paths + pending:
    try:
        recs = [json.loads(l) for l in open(f, encoding='utf8') if l.strip()] if f.endswith('l') else [json.load(open(f, encoding='utf8'))]
    except ValueError:
        continue
    for r in recs:
        for m in r.get('mapping', []):
            c = m.get('target')
            if isinstance(c, str) and m.get('label_zh') and c not in reg and c.removeprefix('MECH/') not in cf.FORMAL_MAPPING_TERMS:
                labels[c].append((m['label_zh'], m.get('description_zh', '')))
added = {c: ls[0] for c, ls in labels.items() if len({l for l, _ in ls}) > 1}
for c, (l, d) in added.items():
    reg[c] = {'label': l, 'help': d}
if added:
    save(Path(p), json.dumps(T, ensure_ascii=False, indent=2))
print(json.dumps({c: l for c, (l, _) in added.items()}, ensure_ascii=False))
