"""Score new candidates by readout-term x use-term co-occurrence in title+abstract; write search/shortlist.tsv.
Usage: python prefilter.py <scratchpad> [min_score]"""
import sys, json, os, re
S = sys.argv[1]; MIN = float(sys.argv[2]) if len(sys.argv) > 2 else 4
C = json.load(open(os.path.join(S, 'search', 'results.json'), encoding='utf-8'))
READ = ['probe', 'probing', 'sparse autoencoder', ' sae', 'transcoder', 'attribution', 'saliency', 'relevance propagation', 'lrp', 'logit lens',
        'attention head', 'retrieval head', 'neuron', 'circuit', 'hidden state', 'internal state', 'internal representation', 'activation',
        'influence function', 'steering vector', 'interpretab', 'mechanistic', 'causal tracing', 'causal mediation', 'latent direction',
        'refusal direction', 'monitor', 'concept bottleneck', 'explanation', 'attention map', 'attention score']
USE = ['steer', 'mitigat', 'improv', 'prun', 'edit', 'unlearn', 'reward', 'fine-tun', 'finetun', 'select', 'interven', 'reduc', 'defen',
       'gate', 'gating', 'trigger', 'early exit', 'early-exit', 'compress', 'quantiz', 'regulariz', 'suppress', 'correct', 'guid', 'abstain', 'adaptive']
NEG = ['survey', 'position paper', 'we introduce a benchmark', 'we present a benchmark', 'tutorial']
out = []
for c in C:
    if c['status'] != 'new': continue
    t = (c['title'] + ' ' + c['abstract']).lower()
    r = sum(1 for k in READ if k in t); u = sum(1 for k in USE if k in t)
    neg = any(k in t for k in NEG)
    score = min(r, 6) * min(u, 6) / 3 + len(c['q']) - (3 if neg else 0)
    c['score'] = round(score, 1); c['r'] = r; c['u'] = u
    out.append(c)
out.sort(key=lambda c: -c['score'])
keep = [c for c in out if c['score'] >= MIN]
with open(os.path.join(S, 'search', 'shortlist.tsv'), 'w', encoding='utf-8') as f:
    for c in keep: f.write(f"{c['id']}\t{c['score']}\t{','.join(c['q'])}\t{c['title']}\n")
json.dump(keep, open(os.path.join(S, 'search', 'shortlist.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
import collections
print('new', len(out), 'kept', len(keep))
print(collections.Counter(int(c['score']) for c in out).most_common())
