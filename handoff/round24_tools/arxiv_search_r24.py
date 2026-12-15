"""Round 24 candidate search (user decision 2026-11-23: search 2024-2025 and the rest of 2026).
- all round-20 themes for 2024 and 2025 (round 20 ran them only for 2026);
- new themes (gaps found in rounds 22-23: generic 'LLM steering', control-theoretic steering, VLA, diffusion, speech, ...)
  for 2024, 2025 and 2026.
Polite arXiv API use: 1 request / 3.5 s, back-off on errors (429). Output: handoff/checks/r24_search/results.json, log.tsv.
Usage: python -X utf8 arxiv_search_r24.py"""
import os, sys, time, json, urllib.request, urllib.parse, xml.etree.ElementTree as ET
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'round20_tools'))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))).replace('\\', '/')
OUT = ROOT + '/handoff/checks/r24_search'
os.makedirs(OUT, exist_ok=True)
src = open(ROOT + '/handoff/round20_tools/arxiv_search.py', encoding='utf-8').read()
q_block = src[src.index('Q = {'):src.index('\n}\n') + 2]
ns_q = {}
exec(q_block, ns_q)
OLD = ns_q['Q']
NEW = {
 'llm-steer-generic': 'abs:"LLM steering" OR abs:"steering large language models" OR abs:"steering language models" OR abs:"model steering" OR abs:"inference-time steering"',
 'control-steer': '(abs:steering OR abs:intervention OR abs:"activation editing") AND (abs:"control theory" OR abs:"control-theoretic" OR abs:PID OR abs:LQR OR abs:"closed-loop" OR abs:"feedback control" OR abs:"optimal control")',
 'vla-steer': '(abs:"vision-language-action" OR abs:VLA OR abs:"robot policy" OR abs:"robot policies") AND (abs:steering OR abs:interpretability OR abs:neurons OR abs:"sparse autoencoder" OR abs:probe)',
 'diffusion-steer': 'abs:diffusion AND (abs:"sparse autoencoder" OR abs:"steering vector" OR abs:"activation steering" OR abs:"attention heads" OR abs:"concept erasure" OR abs:interpretability) AND (abs:steer OR abs:steering OR abs:erase OR abs:erasure OR abs:intervention OR abs:guidance)',
 'speech-steer': '(abs:speech OR abs:audio OR abs:Whisper OR abs:ASR) AND (abs:steering OR abs:probe OR abs:"attention heads" OR abs:"sparse autoencoder" OR abs:interpretability) AND (abs:mitigate OR abs:improve OR abs:hallucination OR abs:intervention)',
 'concept-erasure': 'abs:"concept erasure" OR abs:"concept removal" OR abs:LEACE OR abs:"null space projection" OR abs:"nullspace projection" OR abs:"iterative nullspace"',
 'neuron-intervene': '(abs:neurons OR abs:"neuron-level" OR abs:"knowledge neurons" OR abs:"language-specific neurons" OR abs:"safety neurons") AND (abs:intervention OR abs:deactivate OR abs:deactivating OR abs:steer OR abs:editing OR abs:"fine-tuning")',
 'head-intervene': '(abs:"attention heads" OR abs:"attention head") AND (abs:intervention OR abs:steering OR abs:scaling OR abs:reweighting) AND (abs:improve OR abs:mitigate OR abs:enhance OR abs:reduce)',
 'internal-adaptive': '(abs:"hidden states" OR abs:"internal states" OR abs:"internal representations") AND (abs:"early exit" OR abs:abstain OR abs:abstention OR abs:"self-correction" OR abs:"adaptive computation" OR abs:routing OR abs:"adaptive retrieval")',
 'reward-internal': '(abs:"reward model" OR abs:RLHF OR abs:GRPO OR abs:"reinforcement learning") AND (abs:probe OR abs:probes OR abs:"sparse autoencoder" OR abs:"internal representations" OR abs:"hidden states" OR abs:interpretability)',
 'sae-other': '(abs:"sparse autoencoder" OR abs:"sparse autoencoders" OR abs:transcoder OR abs:crosscoder) AND (abs:editing OR abs:debias OR abs:debiasing OR abs:"data selection" OR abs:distillation OR abs:quantization OR abs:pruning)',
 'cbm-intervene': '(abs:"concept bottleneck" OR abs:prototype OR abs:prototypical) AND (abs:intervention OR abs:interventions OR abs:debugging OR abs:correction OR abs:"test-time")',
 'grad-attr-train': '(abs:"integrated gradients" OR abs:saliency OR abs:"gradient-based attribution" OR abs:"input attribution") AND (abs:"fine-tuning" OR abs:regularization OR abs:"data augmentation" OR abs:pruning)',
}
CAT = '(cat:cs.CL OR cat:cs.LG OR cat:cs.AI OR cat:cs.CV OR cat:stat.ML OR cat:cs.CR OR cat:cs.RO OR cat:cs.SD OR cat:eess.AS)'
WIN = {'2024': 'submittedDate:[202401010000 TO 202412312359]', '2025': 'submittedDate:[202501010000 TO 202512312359]',
       '2026': 'submittedDate:[202601010000 TO 202611232359]'}
PLAN = [(k, q, y) for y in ('2024', '2025') for k, q in list(OLD.items()) + list(NEW.items())] + [(k, q, '2026') for k, q in NEW.items()]
res_path = OUT + '/results.json'
seen = {r['id']: r for r in json.load(open(res_path, encoding='utf-8'))} if os.path.exists(res_path) else {}
done = set(open(OUT + '/done.txt', encoding='utf-8').read().split('\n')) if os.path.exists(OUT + '/done.txt') else set()
log = open(OUT + '/log.tsv', 'a', encoding='utf-8')
ns = {'a': 'http://www.w3.org/2005/Atom', 'o': 'http://a9.com/-/spec/opensearch/1.1/'}
for k, q, y in PLAN:
    tag = f'{k}@{y}'
    if tag in done:
        continue
    full = f'({q}) AND {CAT} AND {WIN[y]}'
    start = 0
    while True:
        url = 'https://export.arxiv.org/api/query?' + urllib.parse.urlencode({'search_query': full, 'start': start, 'max_results': 200,
                                                                             'sortBy': 'submittedDate', 'sortOrder': 'descending'})
        data = None
        for attempt in range(6):
            try:
                req = urllib.request.Request(url, headers={'User-Agent': 'survey-candidate-search/1.0'})
                data = urllib.request.urlopen(req, timeout=90).read(); break
            except Exception as e:
                print('retry', tag, start, e, flush=True); time.sleep(15 * (attempt + 1))
        if data is None:
            log.write(f'{tag}\t{start}\tFAILED\n'); log.flush(); break
        root = ET.fromstring(data)
        total = int(root.find('o:totalResults', ns).text)
        ents = root.findall('a:entry', ns)
        for e in ents:
            aid = e.find('a:id', ns).text.rsplit('/', 1)[-1]; base = aid.split('v')[0]
            cm = e.find('{http://arxiv.org/schemas/atom}comment')
            rec = seen.setdefault(base, {'id': base, 'title': ' '.join(e.find('a:title', ns).text.split()),
                                         'abstract': ' '.join(e.find('a:summary', ns).text.split()), 'published': e.find('a:published', ns).text[:10],
                                         'comment': cm.text if cm is not None else '', 'cats': [c.get('term') for c in e.findall('a:category', ns)], 'q': []})
            if tag not in rec['q']:
                rec['q'].append(tag)
        log.write(f'{tag}\t{start}\t{total}\t{len(ents)}\n'); log.flush()
        print(tag, start, total, len(ents), flush=True)
        start += 200
        time.sleep(3.5)
        if start >= total or start >= 1000 or not ents:
            break
    done.add(tag)
    open(OUT + '/done.txt', 'w', encoding='utf-8').write('\n'.join(sorted(done)))
    json.dump(list(seen.values()), open(res_path, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print('unique', len(seen))
