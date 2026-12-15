"""Round 20 candidate search: arXiv API keyword queries restricted to 2026 submissions.
Writes search/results.json (dedup by arXiv id, with the queries that hit each paper) and search/log.tsv.
Usage: python arxiv_search.py <scratchpad>"""
import sys, os, time, json, urllib.request, urllib.parse, xml.etree.ElementTree as ET

S = sys.argv[1]; OUT = os.path.join(S, 'search'); os.makedirs(OUT, exist_ok=True)
DATE = 'submittedDate:[202601010000 TO 202611222359]'
CAT = '(cat:cs.CL OR cat:cs.LG OR cat:cs.AI OR cat:cs.CV OR cat:stat.ML OR cat:cs.CR)'
Q = {
 # already-used round-17 themes, now restricted to 2026
 'steer-adaptive': '(abs:"activation steering" OR abs:"steering vector" OR abs:"steering vectors") AND (abs:adaptive OR abs:dynamic OR abs:conditional OR abs:gate OR abs:gated OR abs:probe)',
 'repe': 'abs:"representation engineering" OR abs:"representation steering"',
 'probe-intervene': '(abs:"linear probe" OR abs:"linear probes" OR abs:probing) AND (abs:steer OR abs:steering OR abs:intervention OR abs:"early exit" OR abs:abstain)',
 'sae-steer': '(abs:"sparse autoencoder" OR abs:"sparse autoencoders") AND (abs:steer OR abs:steering OR abs:intervention)',
 'sae-train': '(abs:"sparse autoencoder" OR abs:"sparse autoencoders") AND (abs:reward OR abs:"fine-tuning" OR abs:regularization OR abs:loss OR abs:RL)',
 'sae-unlearn': '(abs:"sparse autoencoder" OR abs:"sparse autoencoders" OR abs:neuron OR abs:neurons) AND abs:unlearning',
 'sae-safety': '(abs:"sparse autoencoder" OR abs:"sparse autoencoders") AND (abs:safety OR abs:refusal OR abs:jailbreak OR abs:toxicity)',
 'cot-monitor': 'abs:"CoT monitor" OR abs:"chain-of-thought monitor" OR abs:"chain-of-thought monitoring" OR abs:"CoT monitoring"',
 'deception-probe': '(abs:probe OR abs:probes) AND (abs:deception OR abs:deceptive OR abs:obfuscation OR abs:obfuscated)',
 'attr-prune': '(abs:attribution OR abs:relevance OR abs:saliency) AND (abs:pruning OR abs:quantization) AND (abs:LLM OR abs:"language model" OR abs:transformer)',
 'lrp': 'abs:"layer-wise relevance propagation" OR abs:LRP',
 'tda-select': '(abs:"influence function" OR abs:"influence functions" OR abs:"data attribution") AND (abs:"data selection" OR abs:curation OR abs:filtering OR abs:"fine-tuning")',
 'egl': 'abs:"explanation-guided" OR abs:"explanation regularization" OR abs:"explanation regularisation" OR abs:"right for the right reasons" OR abs:"attribution prior"',
 'attr-credit': '(abs:attribution OR abs:"internal" OR abs:"hidden states") AND (abs:"credit assignment" OR abs:"token-level reward" OR abs:"advantage")',
 'edit-locate': '(abs:"knowledge editing" OR abs:"model editing") AND (abs:"causal tracing" OR abs:locate OR abs:localization OR abs:neurons)',
 'reasoning-steer': '(abs:steering OR abs:steer OR abs:intervention) AND (abs:overthinking OR abs:"reasoning model" OR abs:"reasoning models" OR abs:"long chain-of-thought")',
 'logit-lens': 'abs:"logit lens" OR abs:"tuned lens"',
 'circuit-ft': '(abs:circuit OR abs:circuits) AND (abs:"fine-tuning" OR abs:repair OR abs:editing OR abs:pruning) AND (abs:mechanistic OR abs:interpretability)',
 'mi-apply': 'abs:"mechanistic interpretability" AND (abs:improve OR abs:mitigate OR abs:mitigating OR abs:defense OR abs:steering)',
 'refusal-dir': 'abs:"refusal direction" OR abs:"refusal feature" OR abs:"refusal vector" OR abs:"safety direction"',
 'truth-heads': '(abs:truthfulness OR abs:hallucination) AND (abs:"attention heads" OR abs:"inference-time intervention")',
 'rag-internal': '(abs:"adaptive retrieval" OR abs:"retrieval-augmented") AND (abs:"internal states" OR abs:"hidden states" OR abs:uncertainty OR abs:probe)',
 # themes not yet searched (HANDOFF section 9, item 1)
 'vlm-halluc-attn': '(abs:hallucination OR abs:hallucinations) AND (abs:attention OR abs:heads) AND (abs:LVLM OR abs:LVLMs OR abs:MLLM OR abs:MLLMs OR abs:"vision-language")',
 'kv-heads': '(abs:"KV cache" OR abs:"key-value cache") AND (abs:"retrieval heads" OR abs:"attention heads" OR abs:heads OR abs:interpretability OR abs:"attention sink")',
 'xil-cbm': 'abs:"explanatory interactive" OR abs:"interactive debugging" OR (abs:"concept bottleneck" AND abs:intervention) OR abs:"concept intervention"',
 'xil-human': '(abs:"human feedback" OR abs:"user feedback") AND (abs:explanation OR abs:explanations) AND (abs:shortcut OR abs:spurious OR abs:debugging)',
}
seen = {}; log = []
for k, q in Q.items():
    full = f'({q}) AND {CAT} AND {DATE}'
    start = 0
    while True:
        url = 'https://export.arxiv.org/api/query?' + urllib.parse.urlencode({'search_query': full, 'start': start, 'max_results': 200, 'sortBy': 'submittedDate', 'sortOrder': 'descending'})
        for attempt in range(4):
            try:
                req = urllib.request.Request(url, headers={'User-Agent': 'survey-candidate-search/1.0'})
                data = urllib.request.urlopen(req, timeout=90).read(); break
            except Exception as e:
                time.sleep(10 * (attempt + 1)); data = None
        if data is None: log.append((k, start, 'FAILED')); break
        ns = {'a': 'http://www.w3.org/2005/Atom', 'o': 'http://a9.com/-/spec/opensearch/1.1/'}
        root = ET.fromstring(data)
        total = int(root.find('o:totalResults', ns).text)
        ents = root.findall('a:entry', ns)
        for e in ents:
            aid = e.find('a:id', ns).text.rsplit('/', 1)[-1]; base = aid.split('v')[0]
            rec = seen.setdefault(base, {'id': base, 'title': ' '.join(e.find('a:title', ns).text.split()),
                   'abstract': ' '.join(e.find('a:summary', ns).text.split()), 'published': e.find('a:published', ns).text[:10],
                   'comment': (e.find('{http://arxiv.org/schemas/atom}comment').text if e.find('{http://arxiv.org/schemas/atom}comment') is not None else ''),
                   'cats': [c.get('term') for c in e.findall('a:category', ns)], 'q': []})
            if k not in rec['q']: rec['q'].append(k)
        log.append((k, start, total, len(ents)))
        print(k, start, total, len(ents), flush=True)
        start += 200
        time.sleep(3.5)
        if start >= total or start >= 1000 or not ents: break
json.dump(list(seen.values()), open(os.path.join(OUT, 'results.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
open(os.path.join(OUT, 'log.tsv'), 'w', encoding='utf-8').write('\n'.join('\t'.join(map(str, r)) for r in log))
print('unique', len(seen))
