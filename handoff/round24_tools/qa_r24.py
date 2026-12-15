"""Round-24 quality gate. Checks reader / verifier / judge / final outputs mechanically.
Usage:
  python -X utf8 qa_r24.py --root <OUT_ROOT> --paper <arXiv id> [--stage rows|final]   one paper (readers and verifiers use this)
  python -X utf8 qa_r24.py --root <OUT_ROOT> --all [--stage rows|final] [--batches <index.json>]   everything; writes <OUT_ROOT>/qa_report.json
Exit code 1 if any ERROR. Checks:
  E1 file exists, valid JSON, top-level keys; verdict / category valid; exclude ⇔ rows == []
  E2 every loop has exactly the required keys (READ_V6.md §3); list fields are lists; id / link / codebook_version format
  E3 derive.validate + strict_checks (same as check_batch.py)            W3 derive.checks warnings
  E4 every quoted evidence string is found in the full text (normalised; ≥ 80 % of its word 4-grams = near match, warned)
  E5 detail has the minimum keys for included loops; evidence non-empty for included loops
  E6 paper already in loops_v6.json / loops.json / exclusion lists (should not be re-coded)
  W7 numbers in E not found in the full text (verifier must check them)
  W8 title differs from the arXiv title (and title_detail does not explain it); year ≠ arXiv v1 year
  W9 venue not in the §9 format; pub_year inconsistent with venue
  E10 (stage final / --all) verify file missing; judge missing although verify proposed errors or a verdict change
  E11 rule pack stale or codebook_version ≠ codebook.VERSION"""
import json, os, re, sys, glob, argparse, collections, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))).replace('\\', '/')
sys.path.insert(0, ROOT + '/xai/v6')
import codebook as C, derive as D  # noqa: E402
CACHE = ROOT + '/handoff/fulltext_cache/papers'
CATS = {'pure diagnosis', 'detection only', 'attack / safety removal', 'learned intervention, no interpretability readout',
        'readout not interpretability', 'efficiency threshold (B06)', 'no improvement experiment', 'withdrawn by authors',
        'out of year range', 'other'}
BIB = ['id', 'name', 'title', 'title_detail', 'link', 'year', 'venue', 'venue_detail', 'pub_year', 'grade', 'codebook_version',
       'E', 'P1', 'P2', 'P3', 'detail', 'evidence', 'uncertain', 'notes', 'read_fulltext']
CODES = [k for k in C.ALL_ENUMS if k != 'grade'] + list(C.TEXT_CODE_FIELDS)
REQUIRED_KEYS = set(BIB) | set(CODES)
LISTS = {k for k, (_, multi) in C.ALL_ENUMS.items() if multi} | {'evidence', 'uncertain'}
DETAIL_MIN = ['U1', 'M2', 'R1', 'R2', 'pi1', 'pi3', 'U2', 'U4', 'G1', 'behavior', 'V1']
VENUE_RE = re.compile(r'^(arXiv|(Findings of )?[A-Z][A-Za-z\-]+(\*[A-Z]+)? 20\d\d( Workshop \(.+\))?|.+ \d+ \(20\d\d\)|.+ 20\d\d)$')


def norm(s):
    s = s.replace('\u00ad', '').replace('ﬁ', 'fi').replace('ﬂ', 'fl')
    s = re.sub(r'[\u2018\u2019\u201a\u2032]', "'", s)
    s = re.sub(r'[\u201c\u201d\u201e\u2033]', '"', s)
    s = re.sub(r'[\u2010-\u2015\u2212]', '-', s)
    s = re.sub(r'-\s*\n\s*', '', s)
    s = re.sub(r'\s+', ' ', s)
    return s.lower().strip()


_text_cache = {}


def fulltext(aid):
    paths = [f'{CACHE}/{aid}{suffix}' for suffix in ('.txt', '.pdf.txt')]
    versions = tuple(os.stat(path).st_mtime_ns if os.path.exists(path) else None for path in paths)
    cached = _text_cache.get(aid)
    if cached is None or cached[0] != versions:
        chunks = []
        for path, version in zip(paths, versions):
            if version is not None:
                with open(path, encoding='utf-8', errors='replace') as stream:
                    chunks.append(stream.read())
        t = '\n'.join(chunks)
        nt = norm(t)
        words = re.findall(r'[a-z0-9]+', nt)
        grams = {' '.join(words[i:i + 4]) for i in range(len(words) - 3)}
        nums = set(re.findall(r'\d+(?:\.\d+)?', nt))
        cached = (versions, (nt, grams, nums, len(t)))
        _text_cache[aid] = cached
    return cached[1]


QUOTE_RE = re.compile(r'"([^"]{8,400})"|\u201c([^\u201d]{8,400})\u201d|\'([^\']{12,400})\'')


def quote_status(q, aid):
    nt, grams, _, n = fulltext(aid)
    if not n:
        return 'no fulltext'
    nq = norm(q).strip(' .,;:')
    nq = re.sub(r'\s*(\.\.\.|…)\s*', ' … ', nq)
    parts = [p.strip() for p in nq.split('…') if len(p.strip()) >= 6]
    if parts and all(p in nt for p in parts):
        return 'ok'
    words = re.findall(r'[a-z0-9]+', nq)
    if len(words) < 4:
        return 'ok' if ' '.join(words) in nt else 'not found'
    g = [' '.join(words[i:i + 4]) for i in range(len(words) - 3)]
    frac = sum(x in grams for x in g) / len(g)
    return 'near' if frac >= 0.8 else 'not found'


def arxiv_meta():
    p = ROOT + '/handoff/checks/r24_search/results.json'
    return {c['id']: c for c in json.load(open(p, encoding='utf-8'))} if os.path.exists(p) else {}


def existing_ids():
    s = set()
    for p in ('/xai/data/loops_v6.json', '/xai/data/loops.json'):
        for r in json.load(open(ROOT + p, encoding='utf-8')):
            s.update(re.findall(r'(\d{4}\.\d{4,5})', r.get('link', '')))
    for p in ('/xai/data/excluded_v6.json', '/xai/data/r20_excluded.json'):
        if os.path.exists(ROOT + p):
            s.update(e['id'] for e in json.load(open(ROOT + p, encoding='utf-8')))
    return s


def ntitle(t):
    return re.sub(r'[^a-z0-9]', '', (t or '').lower())


def check_paper(root, aid, stage, meta, existing, rulepack_ok):
    E, W = [], []
    path = f'{root}/{stage}/{aid}.json'
    if not os.path.exists(path):
        return [f'E1 missing {stage}/{aid}.json'], W
    try:
        d = json.load(open(path, encoding='utf-8'))
    except Exception as e:
        return [f'E1 invalid JSON: {e}'], W
    for k in ('paper', 'verdict', 'exclusion_category', 'reason', 'rows'):
        if k not in d:
            E.append(f'E1 top-level key missing: {k}')
    if d.get('paper') != aid:
        E.append(f'E1 paper field {d.get("paper")!r} ≠ {aid}')
    v, rows = d.get('verdict'), d.get('rows') or []
    if v not in ('include', 'exclude'):
        E.append(f'E1 verdict {v!r}')
    if v == 'exclude':
        if rows:
            E.append('E1 exclude but rows not empty')
        if d.get('exclusion_category') not in CATS:
            E.append(f'E1 exclusion_category {d.get("exclusion_category")!r} not in the list')
    if v == 'include':
        if not rows:
            E.append('E1 include but no rows')
        if d.get('exclusion_category') not in (None, ''):
            E.append('E1 include with an exclusion_category')
    if aid in existing:
        E.append('E6 paper already in loops / exclusion lists')
    if not rulepack_ok:
        E.append('E11 RULEPACK_V6.md is stale (run build_rulepack.py)')
    m = meta.get(aid, {})
    seen = set()
    for i, r in enumerate(rows):
        rid = r.get('id', f'#{i}')
        tag = f'[{rid}] '
        miss = REQUIRED_KEYS - set(r)
        extra = set(r) - REQUIRED_KEYS - {'changes'}
        if miss:
            E.append(tag + f'E2 missing keys {sorted(miss)}')
        if extra:
            W.append(tag + f'W2 extra keys {sorted(extra)}')
        exp = f'x{aid}' if i == 0 else None
        if not re.fullmatch(rf'x{re.escape(aid)}(-\d+)?(-s\d+)?', rid):
            E.append(tag + 'E2 id format')
        elif i > 0 and re.fullmatch(rf'x{re.escape(aid)}-\d+', rid):
            W.append(tag + f'W2 split loop id should use -sN instead of {rid}')
        if i == 0 and rid != exp:
            W.append(tag + f'W2 first loop id should be {exp}')
        if rid in seen:
            E.append(tag + 'E2 duplicate id')
        seen.add(rid)
        if r.get('link') != f'https://arxiv.org/abs/{aid}':
            E.append(tag + 'E2 link')
        for k in LISTS:
            if k in r and not isinstance(r[k], list):
                E.append(tag + f'E2 {k} must be a list')
        if r.get('codebook_version') != C.VERSION:
            E.append(tag + f'E11 codebook_version {r.get("codebook_version")!r} ≠ {C.VERSION}')
        if not isinstance(r.get('detail'), dict):
            E.append(tag + 'E2 detail must be an object')
            det = {}
        else:
            det = r['detail']
        excluded_loop = r.get('exclude') not in (None, '', 'none')
        dd = D.derive(dict(r))
        val = D.validate(r) + D.strict_checks(r, dd)
        E += [tag + 'E3 ' + p for p in val]
        W += [tag + 'W3 ' + p for p in dd['problems'] if p not in val]
        if not excluded_loop:
            lack = [k for k in DETAIL_MIN if not str(det.get(k) or r.get(k + '_detail') or '').strip()]
            if lack:
                E.append(tag + f'E5 detail lacks {lack}')
            if not r.get('evidence'):
                E.append(tag + 'E5 evidence empty')
        for ev in r.get('evidence') or []:
            qs = [next(x for x in g if x) for g in QUOTE_RE.findall(ev)]
            if not qs:
                W.append(tag + f'W4 evidence without a verbatim quote: {ev[:80]}')
            for q in qs:
                st = quote_status(q, aid)
                if st == 'not found':
                    E.append(tag + f'E4 quote not in full text: "{q[:100]}"')
                elif st == 'near':
                    W.append(tag + f'W4 quote only near-matches: "{q[:100]}"')
                elif st == 'no fulltext':
                    W.append(tag + 'W4 no full text to check quotes')
        _, _, nums, n = fulltext(aid)
        if n:
            en = set(re.findall(r'\d+(?:\.\d+)?', norm(r.get('E') or '')))
            missing_n = sorted(x for x in en if x not in nums and not re.fullmatch(r'\d', x))
            if missing_n:
                W.append(tag + f'W7 numbers in E not in full text: {missing_n[:15]}')
        if m:
            at = m.get('title', '')
            if ntitle(at) != ntitle(r.get('title')) and ntitle(at) not in ntitle(r.get('title_detail')):
                W.append(tag + f'W8 title differs from arXiv title "{at[:80]}" and title_detail does not mention it')
            y = int(m.get('published', '0000')[:4] or 0)
            if y and r.get('year') != y:
                W.append(tag + f'W8 year {r.get("year")} ≠ arXiv v1 year {y}')
        ven = r.get('venue') or ''
        if not VENUE_RE.match(ven):
            W.append(tag + f'W9 venue format {ven!r}')
        if ven == 'arXiv' and r.get('pub_year') not in (None, ''):
            W.append(tag + 'W9 venue arXiv but pub_year set')
        vy = re.search(r'(20\d\d)', ven)
        if vy and r.get('pub_year') != int(vy.group(1)):
            W.append(tag + f'W9 pub_year {r.get("pub_year")} ≠ venue year {vy.group(1)}')
    return E, W


def stage_checks(root, aid):
    E = []
    vp, jp = f'{root}/verify/{aid}.json', f'{root}/judge/{aid}.json'
    if not os.path.exists(vp):
        return [f'E10 verify/{aid}.json missing']
    try:
        v = json.load(open(vp, encoding='utf-8'))
    except Exception as e:
        return [f'E10 verify invalid JSON: {e}']
    needs = bool(v.get('proposed_verdict')) or any(x.get('severity') == 'error' or x.get('escalate') for x in v.get('row_checks') or [])
    needs = needs or (v.get('split_ok') is False) or bool(v.get('verdict_debatable')) or bool(v.get('rule_questions'))
    if needs and not os.path.exists(jp):
        E.append('E10 verify proposed changes but judge file missing')
    return E


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--root', required=True)
    ap.add_argument('--paper')
    ap.add_argument('--all', action='store_true')
    ap.add_argument('--stage', default='rows', choices=['rows', 'final'])
    ap.add_argument('--batches', help='index.json listing the papers of this run (default <root>/batches/index.json or the real index)')
    a = ap.parse_args()
    root = a.root.rstrip('/\\')
    rp = subprocess.run([sys.executable, '-X', 'utf8', ROOT + '/handoff/round24_tools/build_rulepack.py', '--check'], capture_output=True, text=True)
    rulepack_ok = rp.returncode == 0
    meta, existing = arxiv_meta(), existing_ids()
    if a.paper:
        E, W = check_paper(root, a.paper, a.stage, meta, existing, rulepack_ok)
        for x in E: print('ERROR', x)
        for x in W: print('WARN ', x)
        print(f'{a.paper}: {len(E)} errors, {len(W)} warnings')
        sys.exit(1 if E else 0)
    idx = a.batches or (root + '/batches/index.json' if os.path.exists(root + '/batches/index.json') else ROOT + '/handoff/checks/r24_read/batches/index.json')
    papers = [p for b in json.load(open(idx, encoding='utf-8')) for p in b['ids']]
    rep, tot = {}, collections.Counter()
    for aid in papers:
        E, W = check_paper(root, aid, a.stage, meta, existing, rulepack_ok)
        if a.stage == 'final':
            E += stage_checks(root, aid)
        rep[aid] = {'errors': E, 'warnings': W}
        tot['papers'] += 1; tot['errors'] += len(E); tot['warnings'] += len(W); tot['papers_with_errors'] += bool(E)
        for x in E:
            tot['E:' + x.split('] ')[-1].split(' ')[0]] += 1
        for x in W:
            tot['W:' + x.split('] ')[-1].split(' ')[0]] += 1
    json.dump({'summary': tot, 'papers': rep}, open(f'{root}/qa_report_{a.stage}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps(tot, ensure_ascii=False, indent=1))
    sys.exit(1 if tot['errors'] else 0)


if __name__ == '__main__':
    main()
