"""Venue string normalization (design_v6 §9 書目寫法, user decision 2026-11-23).
main: 'ACL 2026'; findings: 'Findings of ACL 2026'; workshop: 'ICLR 2026 Workshop (name)'; journal: 'Journal vol (year)'.
Returns (venue, venue_detail) where venue_detail keeps notes such as Oral / Spotlight / provenance."""
import re

MANUAL = {
    'Transformer Circuits': ('Transformer Circuits Thread (2024)', 'Anthropic research publication'),
    'not confirmed': ('arXiv', 'venue not confirmed'),
    'arXiv (no venue stated)': ('arXiv', ''),
    'Science (2026)': ('Science (2026)', ''),
    'TMLR': ('TMLR', ''),
    'TMLR 2026': ('TMLR (2026)', ''),
    'TACL': ('TACL', ''),
    'IEEE TCSVT 2026': ('IEEE TCSVT (2026)', ''),
    'IEEE TPAMI 2026': ('IEEE TPAMI (2026)', ''),
    'IEEE Transactions on Vehicular Technology (correspondence; accepted per arXiv comment)': ('IEEE Transactions on Vehicular Technology (2026)', 'correspondence; accepted per arXiv comment'),
    'Stanford University PhD dissertation 2026 (arXiv)': ('PhD dissertation, Stanford University (2026)', 'also on arXiv'),
    'Actionable Interpretability Workshop at COLM 2026': ('COLM 2026 Workshop (Actionable Interpretability)', ''),
    'COLM 2026 Workshop (Actionable Interpretability)': ('COLM 2026 Workshop (Actionable Interpretability)', ''),
    'ICML 2026 Mechanistic Interpretability Workshop': ('ICML 2026 Workshop (Mechanistic Interpretability)', ''),
    'ICML 2025 Actionable Interpretability Workshop': ('ICML 2025 Workshop (Actionable Interpretability)', ''),
    'ICML 2024 NextGenAISafety Workshop': ('ICML 2024 Workshop (NextGenAISafety)', ''),
    'NeurIPS 2024 SafeGenAI workshop': ('NeurIPS 2024 Workshop (SafeGenAI)', ''),
    'NeurIPS 2024 SafeGenAI Workshop': ('NeurIPS 2024 Workshop (SafeGenAI)', ''),
    'NeurIPS 2024 ATTRIB Workshop': ('NeurIPS 2024 Workshop (ATTRIB)', ''),
    'NeurIPS 2024 SciForDL Workshop': ('NeurIPS 2024 Workshop (SciForDL)', ''),
    'NeurIPS 2024 MINT Workshop': ('NeurIPS 2024 Workshop (MINT)', ''),
    'NeurIPS 2026 Workshop FMTS': ('NeurIPS 2026 Workshop (FMTS)', ''),
    'NeurIPS 2026 Workshop (Interp4Discovery)': ('NeurIPS 2026 Workshop (Interp4Discovery)', ''),
    'NeurIPS 2026 Workshop on Foundations of LLM Post-Training in Changing Environments (FLLMPT), poster': ('NeurIPS 2026 Workshop (FLLMPT)', 'poster'),
    'NeurIPS 2025 Workshop (Evaluating the Evolving LLM Lifecycle)': ('NeurIPS 2025 Workshop (Evaluating the Evolving LLM Lifecycle)', ''),
    'NeurIPS 2025 Workshops (CogInterp; Reliable ML)': ('NeurIPS 2025 Workshop (CogInterp; Reliable ML)', ''),
    'ICLR 2025 BuildingTrust Workshop': ('ICLR 2025 Workshop (BuildingTrust)', ''),
    'ICLR 2025 Workshop (Neural Network Weights as a New Data Modality)': ('ICLR 2025 Workshop (Neural Network Weights as a New Data Modality)', ''),
    'ICLR 2026 Workshop on Principled Design for Trustworthy AI': ('ICLR 2026 Workshop (Principled Design for Trustworthy AI)', ''),
    'ICML 2026 Workshop on Machine Learning for Audio (Learning to Listen)': ('ICML 2026 Workshop (Machine Learning for Audio)', ''),
    'ICML 2026 Workshop on Global South in Machine Learning': ('ICML 2026 Workshop (Global South in ML)', ''),
    'ICML 2026 Workshop on Epistemic Intelligence in Machine Learning (spotlight)': ('ICML 2026 Workshop (Epistemic Intelligence in ML)', 'spotlight'),
    'DEMO 2026: ICML Workshop on Decision-Making from Offline Datasets to Online Adaptation (non-archival)': ('ICML 2026 Workshop (DEMO)', 'non-archival'),
    'CVPR 2024 Workshop (XAI4CV)': ('CVPR 2024 Workshop (XAI4CV)', ''),
    'CVPR 2026 Workshop (Multimodal Algorithmic Reasoning)': ('CVPR 2026 Workshop (Multimodal Algorithmic Reasoning)', ''),
    'BlackBoxNLP 2026 (workshop)': ('EMNLP 2026 Workshop (BlackboxNLP)', ''),
    'BlackboxNLP 2026 (EMNLP 2026 workshop)': ('EMNLP 2026 Workshop (BlackboxNLP)', ''),
    'BlackboxNLP 2025': ('EMNLP 2025 Workshop (BlackboxNLP)', ''),
    'BlackboxNLP 2024 (workshop)': ('EMNLP 2024 Workshop (BlackboxNLP)', ''),
    'TrustNLP 2026 workshop': ('ACL 2026 Workshop (TrustNLP)', ''),
    'TrustNLP Workshop at ACL 2026': ('ACL 2026 Workshop (TrustNLP)', ''),
    'SemEval-2026 (ACL 2026 workshop)': ('ACL 2026 Workshop (SemEval-2026)', ''),
    'ACL 2026 SRW (non-archival)': ('ACL 2026 Workshop (SRW)', 'non-archival'),
    'NAACL 2025 Insights workshop': ('NAACL 2025 Workshop (Insights)', ''),
    'EMNLP 2025 (main); earlier version NeurIPS 2024 SafeGenAI Workshop': ('EMNLP 2025', 'earlier version: NeurIPS 2024 Workshop (SafeGenAI)'),
    'NeurIPS 2025 listing on neurips.cc (Mexico City); track not confirmed; PDF uses the ICML template': ('NeurIPS 2025', 'listed on neurips.cc (Mexico City); track not confirmed'),
    'AAAI 2026 (Student Abstract)': ('AAAI 2026 (Student Abstract)', ''),
    'EACL 2026 (Industry Track)': ('EACL 2026 (Industry Track)', ''),
    'PAKDD 2026 (special session on Data Science: Foundation and Applications)': ('PAKDD 2026', 'special session on Data Science: Foundation and Applications'),
    'MLHC 2026 (PMLR 340)': ('MLHC 2026', 'PMLR 340'),
    'AIxMHC 2026 (IEEE)': ('AIxMHC 2026', 'IEEE'),
}
CONF = r'(ACL|EMNLP|NAACL|EACL|COLING|NeurIPS|ICML|ICLR|CVPR|ICCV|ECCV|WACV|AAAI|IJCAI|COLM|ACM MM|MICCAI|ECML PKDD|SIGIR|WWW|CCS|ICASSP|Interspeech|ICRA|IJCNN|ICANN|FAccT|EUSIPCO|CICAI|CBMI|EXPLAINS|ICIC|EAI AFRICOMM)'
NOTE = re.compile(r'\s*\(([^)]*)\)\s*$')


def normalize(v):
    v = (v or '').strip()
    if v in MANUAL:
        return MANUAL[v]
    if v.startswith('arXiv'):
        return 'arXiv', NOTE.search(v).group(1) if NOTE.search(v) else ''
    notes = []
    # findings variants
    m = re.match(rf'^(?:Findings of\s+{CONF}\s+(\d{{4}})|{CONF}\s+(\d{{4}})\s+\(?Findings\)?|{CONF}\s+Findings\s+(\d{{4}})|{CONF} Findings (\d{{4}}))(.*)$', v)
    if m:
        g = [x for x in m.groups() if x]
        conf, year = g[0], g[1]
        rest = (g[2] if len(g) > 2 else '').strip(' ;,')
        return f'Findings of {conf} {year}', rest.strip('()')
    m = re.match(rf'^{CONF}\s+(\d{{4}})(.*)$', v)
    if m:
        conf, year, rest = m.group(1), m.group(2), m.group(3).strip()
        if re.search(r'workshop', rest, re.I):
            return v, ''   # should be in MANUAL; leave as is for review
        rest = rest.strip()
        if rest.startswith('(') and rest.endswith(')'):
            inner = rest[1:-1]
            keep = re.sub(r'\b(main conference|main track|main|long)\b[,;]?\s*', '', inner, flags=re.I).strip(' ,;')
            return f'{conf} {year}', keep
        rest = re.sub(r'^(main conference|main track|main)$', '', rest, flags=re.I)
        return f'{conf} {year}', rest
    return v, ''


if __name__ == '__main__':
    import json, collections, os
    d = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'loops.json'), encoding='utf-8'))
    c = collections.Counter(x['venue'] for x in d)
    for v, n in sorted(c.items(), key=lambda t: -t[1]):
        nv, det = normalize(v)
        if nv != v or det:
            print(f'{n:4d} | {v}  →  {nv}  ||  {det}')
