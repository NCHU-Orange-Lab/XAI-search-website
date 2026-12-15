"""Map each paper's `venue` string to a CORE (ICORE) conference rank and write data/venue_rank.json.
Source of ranks: the public ICORE export downloaded from https://portal.core.edu.au/conf-ranks/ (CSV given with --core).
Only the conference ranks A*, A, B, C are used; everything else is 'unranked'. Mapping is by acronym: the venue string is normalised
(year, 'Findings of', 'Workshop', track words removed) and looked up in ALIAS (explicit, below) or among the CORE acronyms.
Workshop papers and arXiv-only papers are never ranked; 'Findings of X' takes the rank of X (recorded as kind = findings);
non-main tracks listed in TRACKS take the rank of the main conference and record the track name (field 'track').
A line is printed for every distinct venue base that could not be mapped so it can be reviewed or added to ALIAS.
Journals: with --sjr <scimagojr.csv> (the public SCImago Journal & Country Rank export, semicolon separated) a venue whose normalised title equals
a journal title (or an acronym in JOURNAL_ALIAS below) gets sjr = the 'SJR Best Quartile' (Q1-Q4); no fuzzy matching.
Usage: python -X utf8 build_venue_rank.py --loops <loops.json> --core <core.csv> [--sjr <scimagojr.csv>] --out <venue_rank.json>"""
import csv, json, re, sys, argparse, collections

ALIAS = {
    'neurips': 'NeurIPS', 'nips': 'NeurIPS', 'advances in neural information processing systems': 'NeurIPS',
    'icml': 'ICML', 'iclr': 'ICLR', 'acl': 'ACL', 'emnlp': 'EMNLP', 'naacl': 'NAACL', 'eacl': 'EACL', 'coling': 'COLING',
    'cvpr': 'CVPR', 'iccv': 'ICCV', 'eccv': 'ECCV', 'aaai': 'AAAI', 'ijcai': 'IJCAI', 'colm': 'COLM',
    'proceedings of the aaai conference on artificial intelligence': 'AAAI',
    'proceedings of the thirty-fifth international joint conference on artificial intelligence': 'IJCAI',
    'acm mm': 'ACMMM', 'acm multimedia': 'ACMMM', 'www': 'WWW', 'kdd': 'KDD', 'sigir': 'SIGIR', 'cikm': 'CIKM',
    'wacv': 'WACV', 'miccai': 'MICCAI', 'icassp': 'ICASSP', 'interspeech': 'Interspeech', 'corl': 'CoRL', 'icra': 'ICRA',
    'ijcnn': 'IJCNN', 'icme': 'ICME', 'ccs': 'CCS', 'acm ccs': 'CCS',
    'proceedings of the acm sigsac conference on computer and communications security': 'CCS',
    'usenix security': 'USENIX-Security', 'ndss': 'NDSS', 'mlsys': None, 'ismir': None, 'pakdd': 'PAKDD',
    'ecml pkdd': 'ECML PKDD', 'aamas': 'AAMAS', 'sdm': 'SDM', 'ecai': 'ECAI', 'acml': 'ACML', 'bmvc': 'BMVC',
    'ijcnlp-aacl': 'IJCNLP', 'ijcnlp-aacl (main)': 'IJCNLP', 'aacl-ijcnlp': 'IJCNLP', 'aacl': 'IJCNLP',
    'siggraph asia': 'SiggraphA', 'slt': None, 'ieee slt': None, 'iros': 'IROS', 'icip': 'ICIP', 'icdm': 'ICDM',
    'uai': 'UAI', 'aistats': 'AISTATS', 'colt': 'COLT', 'iccsa': 'ICCSA', 'icaps': 'ICAPS', 'lrec': 'LREC',
    # 2026-12-14: spelling variants of venues already in CORE (same conference, main track only)
    'acm web conference': 'WWW', 'the web conference': 'WWW', 'ecml-pkdd': 'ECML PKDD', 'ieee big data': 'BigData',
    'ieee bigdata': 'BigData', 'cikm (oral)': 'CIKM', 'iconip (springer lncs)': 'ICONIP',
    # ECML PKDD main (Research) track proceedings, published in LNCS
    'lecture notes in computer science machine learning and knowledge discovery in databases. research track': 'ECML PKDD',
}
# 2026-12-14 使用者裁定：非主軌道（Student Abstract、Industry、Demo、NIER、Creative AI 等）沿用主會議的 CORE 等級，並在標籤註明軌道。
# Each entry: (pattern removed from the venue string, track label stored as items[k]['track']).
TRACKS = [
    (r'\(?\bStudent Abstracts?\b\)?', 'Student Abstract'),
    (r'\(?\bIndustry Track\b\)?', 'Industry Track'),
    (r'\(?\bSystem Demonstrations?\b\)?', 'System Demonstrations'),
    (r'\(?\bDemo(?:nstrations?)?\b\)?', 'Demo'),
    (r'\(?\bNIER track\b\)?', 'NIER Track'),
    (r'\(?\bCreative AI Track\b\)?', 'Creative AI Track'),
]
JOURNAL_ALIAS = {'tmlr': 'Transactions on Machine Learning Research', 'ieee tpami': 'IEEE Transactions on Pattern Analysis and Machine Intelligence',
                 'tpami': 'IEEE Transactions on Pattern Analysis and Machine Intelligence', 'ieee tcsvt': 'IEEE Transactions on Circuits and Systems for Video Technology',
                 'tacl': 'Transactions of the Association for Computational Linguistics'}
JOURNAL_WORDS = re.compile(r'\b(transactions|journal|tmlr|science|nature|letters|magazine|thread|review)\b', re.I)


def base_of(v):
    s = re.sub(r'\s*\(?\b(19|20)\d\d\b\)?', ' ', v)
    s = re.sub(r'\b(Findings of|Findings|Main|Industry Track|Research Track|Workshop|Proceedings of the)\b', ' ', s, flags=re.I) if False else s
    return re.sub(r'\s+', ' ', s).strip(' ,;')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--loops', required=True); ap.add_argument('--core', required=True); ap.add_argument('--sjr'); ap.add_argument('--out', required=True)
    a = ap.parse_args()
    core = {}
    for r in csv.reader(open(a.core, encoding='utf-8')):
        if len(r) > 4 and r[4] in ('A*', 'A', 'B', 'C'):
            core.setdefault(r[2].lower(), (r[2], r[4], r[1].strip()))
    sjr = {}
    if a.sjr:
        rd = list(csv.reader(open(a.sjr, encoding='utf-8-sig'), delimiter=';'))
        h = rd[0]
        ti, qi, ni = h.index('Title'), h.index('SJR Best Quartile'), h.index('SJR')
        for r in rd[1:]:
            if len(r) > qi and r[qi] in ('Q1', 'Q2', 'Q3', 'Q4'):
                sjr.setdefault(re.sub(r'[^a-z0-9]', '', r[ti].lower()), (r[ti], r[qi], r[ni]))
    rows = json.load(open(a.loops, encoding='utf-8'))
    venue = {}
    for r in rows:
        m = re.search(r'arxiv\.org/abs/(\d{4}\.\d{4,5})', r.get('link', ''))
        k = m.group(1) if m else ((r.get('link') or '').rsplit('/', 1)[-1] or r['id'])
        venue.setdefault(k, r.get('venue') or 'arXiv')
    out, unm, st = {}, collections.Counter(), collections.Counter()
    for k, v in venue.items():
        if v == 'arXiv':
            st['arXiv'] += 1; continue
        if re.search(r'workshop', v, re.I):
            st['workshop'] += 1; out[k] = {'kind': 'workshop'}; continue
        # 2026-12-14 使用者裁定：CVPRF（CVPR Findings）比照 Findings of CVPR
        v = re.sub(r'^\s*CVPRF\b', 'Findings of CVPR', v)
        findings = bool(re.match(r'\s*Findings of', v, re.I))
        track = None
        for pat, lab in TRACKS:
            if re.search(pat, v, re.I):
                track = lab; v = re.sub(pat, ' ', v, flags=re.I); break
        b = re.sub(r'^\s*Findings of\s+', '', v, flags=re.I)
        b = re.sub(r'\s*\((Main|Industry Track|Research Track|[^)]*Track)\)', '', b, flags=re.I)
        b = re.sub(r'（[^）]*）', '', b)  # full-width notes added by reviewers, e.g. （原文標示已接受）
        b = re.sub(r'\s*\(?\b(19|20)\d\d\b\)?', '', b).strip(' ,;')
        b = re.sub(r'\s+\d+$', '', b)
        low = b.lower()
        jn = JOURNAL_ALIAS.get(low, b)
        hit = sjr.get(re.sub(r'[^a-z0-9]', '', jn.lower())) if sjr else None
        if hit:
            out[k] = {'kind': 'journal', 'name': hit[0], 'sjr': hit[1]}; st['journal_ranked'] += 1; continue
        if JOURNAL_WORDS.search(b) and low not in ALIAS:
            st['journal'] += 1; out[k] = {'kind': 'journal', 'name': b}; continue
        acr = ALIAS.get(low, low if low in core else None) if low in ALIAS else (low if low in core else None)
        if acr is not None and acr.lower() in core:
            c = core[acr.lower()]
            out[k] = {'kind': 'findings' if findings else 'conference', 'acr': c[0], 'rank': c[1], 'name': c[2]}
            if track:
                out[k]['track'] = track; st['track'] += 1
            st['ranked'] += 1
        else:
            out[k] = {'kind': 'unranked', 'name': b}; st['unranked'] += 1; unm[b] += 1
    json.dump({'_meta': {'source': 'CORE ICORE2026 conference ranking (portal.core.edu.au/conf-ranks)', 'ranks': ['A*', 'A', 'B', 'C'], 'journal_source': 'SCImago Journal & Country Rank 2025, SJR Best Quartile (scimagojr.com)' if sjr else None}, 'items': out},
              open(a.out, 'w', encoding='utf-8'), ensure_ascii=False)
    print(dict(st), 'papers', len(venue))
    print('unmapped bases (top):', unm.most_common(60))


if __name__ == '__main__':
    main()
