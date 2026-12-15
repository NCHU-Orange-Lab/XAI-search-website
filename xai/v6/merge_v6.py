"""Assemble xai/data/loops_v6.json from the coded batch outputs + bibliographic fixes.
python -X utf8 merge_v6.py [--allow-missing] [--outdir out] [--dest PATH] [--exc-dest PATH] [--loop-exc-dest PATH] [--report PATH]
Without --dest the four outputs go to their default paths (xai/data/loops_v6.json, xai/data/excluded_v6.json,
xai/data/excluded_loops_v6.json, handoff/checks/r23_code/merge_report.json). With --dest, every output not given explicitly
goes to the folder of --dest, so a trial run never overwrites the default files. Unknown arguments are an error (--help prints usage).
draft5 (design §1「不收的判定」(1), §6 exclude, §7 B06 收錄判定): rows with a confirmed exclusion
are not written to loops_v6.json. A paper all of whose loops are moved gets one entry in the exclusion list (one per arXiv id,
reason lists every former loop); a moved loop whose paper still has an included loop goes to the loop-level list
excluded_loops_v6.json instead, so that the page counts only whole papers as excluded.
codebook_version: each row keeps the version its batch row (or, failing that, its batch file) was coded with (§6 codebook_version,
§9 統計只用同一字串的列); rows whose version is not codebook.VERSION are listed in merge_report codebook_version_not_current."""
import json, os, re, sys, glob, collections, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import codebook as C, derive as D, venue_norm as V
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))).replace('\\', '/')
_ap = argparse.ArgumentParser(description='Merge coded v6 batch outputs into loops_v6.json and the exclusion lists.')
_ap.add_argument('--allow-missing', action='store_true', help='merge even when some expected ids have no coded row')
_ap.add_argument('--outdir', default='out', help='batch output folder under handoff/checks/r23_code/ (default: out)')
_ap.add_argument('--dest', help='loops output (default: xai/data/loops_v6.json); other outputs then default to its folder')
_ap.add_argument('--exc-dest', help='paper-level exclusion list (default: excluded_v6.json next to --dest, else xai/data/excluded_v6.json)')
_ap.add_argument('--loop-exc-dest', help='loop-level exclusion list (default: excluded_loops_v6.json next to --dest, else xai/data/)')
_ap.add_argument('--report', help='merge report (default: merge_report.json next to --dest, else handoff/checks/r23_code/merge_report.json)')
_ap.add_argument('--extra-in', action='append', default=[],
                 help='folder written by handoff/round24_tools/r24_to_merge.py (coded/*.json, stored.json, excluded.json); repeatable')
_ap.add_argument('--review-patches', help='approved evidence-copy changes keyed by included loop ID')
_ap.add_argument('--revision-input', help='Incremental revision JSON with exact source hashes, replacement rows, additions and excluded setting notes. Requires --dest.')
_args = _ap.parse_args()
OUTDIR = ROOT + '/handoff/checks/r23_code/' + _args.outdir
ALLOW_MISSING = _args.allow_missing
if _args.dest:
    _d = os.path.dirname(os.path.abspath(_args.dest))
    DEST = _args.dest
    EXC_DEST = _args.exc_dest or os.path.join(_d, 'excluded_v6.json')
    LOOP_EXC_DEST = _args.loop_exc_dest or os.path.join(_d, 'excluded_loops_v6.json')
    REPORT = _args.report or os.path.join(_d, 'merge_report.json')
else:
    DEST = ROOT + '/xai/data/loops_v6.json'
    EXC_DEST = _args.exc_dest or ROOT + '/xai/data/excluded_v6.json'
    LOOP_EXC_DEST = _args.loop_exc_dest or ROOT + '/xai/data/excluded_loops_v6.json'
    REPORT = _args.report or ROOT + '/handoff/checks/r23_code/merge_report.json'
# exclusion-list categories for §1 criterion n (criterion 1–4, 6 reuse the existing category names of the exclusion list)
EXCLUDE_CATEGORY = {'criterion-1': 'readout not interpretability', 'criterion-2': 'readout does not change the model',
                    'criterion-3': 'attack / safety removal', 'criterion-4': 'learned intervention, no interpretability readout',
                    'criterion-5': 'out of year range', 'criterion-6': 'withdrawn by authors'}

if _args.revision_input:
    if not _args.dest or _args.extra_in or _args.allow_missing or _args.review_patches or _args.outdir != 'out':
        _ap.error('use --revision-input with --dest and no legacy batch options')
    from merge_revision import merge_revision
    merge_revision(ROOT, _args.revision_input, DEST, EXC_DEST, LOOP_EXC_DEST, REPORT, EXCLUDE_CATEGORY)
    sys.exit(0)

old = {r['id']: r for r in json.load(open(ROOT + '/xai/data/loops.json', encoding='utf-8'))}
batches = json.load(open(ROOT + '/handoff/checks/r23_code/batches/index.json', encoding='utf-8'))
stored = {}
for b in batches:
    for it in json.load(open(f"{ROOT}/handoff/checks/r23_code/batches/{b['batch']}.json", encoding='utf-8'))['items']:
        stored[it['id']] = it['stored_fields']
vt = json.load(open(ROOT + '/handoff/checks/r23_work/venue_title_pubyear.json', encoding='utf-8'))
RETRACTED = {'asa': '作者撤稿（arXiv v4 comment：作者對實驗結果的正確性有爭議，決定撤回）', 'x2606.22886': '作者撤稿（arXiv v2 comment：preprint is withdrawn）'}
REJECT_MATCH = {'x2607.00572'}          # user 2026-11-23: near match not adopted
REINSTATED_PAPERS = {'2610.23421'}     # R2: Res-SCBM is included after re-review

# ---------- bibliographic fixes ----------
venue_fix = {f['id']: f['proposed'] for f in vt['venue_fixes'] if f.get('proposed')}
for m in vt['dblp_matches']:
    if m['id'] in REJECT_MATCH or m['id'] in venue_fix or not m.get('matches'):
        continue
    venue_fix[m['id']] = m['matches'][0]['venue']
pubyear = {r['id']: r['formal_pub_year'] for r in vt['pub_year_2023_rows']}
TITLE_KEEP_FORMAL = {'x2606.15821': 'arXiv v2 title: The Truth Stays in the Family: Enhancing Contextual Grounding via Inherited Truthful Heads in Model Lineages'}
title_fix = {}
for t in vt['title_fixes']:
    if t['id'] in TITLE_KEEP_FORMAL:
        continue
    if t.get('proposed'):
        title_fix[t['id']] = (t['proposed'], 'earlier title: ' + re.sub(r'\s*\((v\d title|title in|NeurIPS 2026 title)[^)]*\)\s*$', '', t['current']))
    elif t['id'] == 'x2609.34861':
        title_fix[t['id']] = (t['latest_arxiv_title'], 'row previously ended "Vision-Language Models"; arXiv registered title used')
for p in vt['published_title_differs']:
    title_fix[p['id']] = (p['published_title'], 'arXiv title: ' + p['arxiv_title'])
ANNOT = re.compile(r'\s*\(((?:v\d+ title|title in the[^:]*|NeurIPS 2026 title|retitled)[^)]*)\)\s*$')


def year_of(v):
    m = re.search(r'(20\d\d)', v or '')
    return int(m.group(1)) if m else None


def base_id(rid):
    return re.sub(r'-s\d+$', '', rid)


def biblio(rid, s):
    title, tdet = s.get('title', ''), ''
    m = ANNOT.search(title)
    if m:
        title, tdet = title[:m.start()], m.group(1)
    if base_id(rid) in title_fix:
        title, tdet2 = title_fix[base_id(rid)]
        tdet = '; '.join(x for x in [tdet2, tdet] if x)
    if rid in TITLE_KEEP_FORMAL:
        tdet = TITLE_KEEP_FORMAL[rid]
    base = base_id(rid)
    venue_raw = venue_fix.get(base, s.get('venue', 'arXiv'))
    venue, vdet = V.normalize(venue_raw)
    py = pubyear.get(base)
    if py is None and venue != 'arXiv':
        py = year_of(venue) or s.get('pub_year')
    return dict(title=title, title_detail=tdet, venue=venue, venue_detail=vdet, pub_year=py)


OLD_TEXT = {'M1': 'M1', 'M2': 'M2', 'M3': 'M3', 'R1': 'R1', 'R2': 'R2', 'R3': 'R3', 'pi1': 'pi1', 'pi2': 'pi2', 'pi3': 'period',
            'U1': 'U1', 'U2': 'U2', 'U3': 'U3', 'U4': 'U4', 'U5': 'U5', 'U6': 'U6', 'G1': 'G1', 'V1': 'V1', 'V2': 'V2', 'V3': 'V3',
            'O1': 'obf', 'F1': 'framing', 'N': 'N'}
OLD_ROUTE_NOTE = re.compile(r'[（(]\s*舊\s*(?:路線|route)\s*C\d[^）)]*[）)]')
OLD_ROUTE_WORD = re.compile(r'[，、；;]?\s*舊\s*(?:路線|route)\s*C\d(?:\s*[，、]?\s*(?:非|不是)\s*C\d)?')
OLD_TERMS = [('C4 strict rule', 'B06 efficiency threshold'), ('C4 heuristic importance', 'B06 efficiency threshold'), ('route C4', 'view.04 (compression & efficiency)'), ('heuristic statistic', 'internal statistic')]
CODE_KEYS = list(C.ALL_ENUMS) + list(C.TEXT_CODE_FIELDS) + list(C.LIST_CODE_FIELDS)   # draft5: exclude, exclude_detail, uncertain

coded, audit, batch_version = {}, {}, {}
for f in sorted(glob.glob(OUTDIR + '/b*.json')):
    d = json.load(open(f, encoding='utf-8'))
    for r in d['rows']:
        coded[r['id']] = r
        batch_version[r['id']] = d.get('codebook_version')
        audit[r['id']] = {k: r.get(k) for k in ('read_fulltext', 'evidence', 'uncertain', 'notes', 'detail')}
        audit[r['id']]['batch'] = d.get('batch')

expected = [i for b in batches for i in b['ids']]
missing = [i for i in expected if i not in coded]
# new papers (round 24 and later): coded rows + their own bibliographic fields; appended after the existing order
extra_excluded = []
for xin in _args.extra_in:
    stored.update(json.load(open(os.path.join(xin, 'stored.json'), encoding='utf-8')))
    for f in sorted(glob.glob(os.path.join(xin, 'coded', '*.json'))):
        d = json.load(open(f, encoding='utf-8'))
        for r in d['rows']:
            if r['id'] in coded:
                sys.exit(f'--extra-in row id {r["id"]} already coded')
            coded[r['id']] = r
            batch_version[r['id']] = d.get('codebook_version')
            audit[r['id']] = {k: r.get(k) for k in ('read_fulltext', 'evidence', 'uncertain', 'notes', 'detail')}
            audit[r['id']]['batch'] = d.get('batch')
            expected.append(r['id'])
    xe = os.path.join(xin, 'excluded.json')
    if os.path.exists(xe):
        extra_excluded += json.load(open(xe, encoding='utf-8'))
if missing and not ALLOW_MISSING:
    sys.exit(f'missing coded rows: {len(missing)} e.g. {missing[:5]}')

def arxiv_of(link, rid):
    m = re.search(r'(\d{4}\.\d{4,5})', link or '')
    return m.group(1) if m else rid


out, problems, moved, version_not_current = [], {}, [], collections.defaultdict(list)
for rid, r in coded.items():
    base = base_id(rid)
    s = stored.get(rid) or stored.get(base) or old.get(base, {})
    det = r.get('detail') or {}
    # §6 codebook_version: keep the version the row was coded with (row value, else the batch file's value); never stamp C.VERSION
    ver = r.get('codebook_version') or batch_version.get(rid)
    if ver != C.VERSION:
        version_not_current[str(ver)].append(rid)
    row = {'id': rid, 'name': det.get('name') or s.get('name', ''), 'link': s.get('link', ''), 'year': s.get('year'), 'grade': r.get('grade') or s.get('grade'),
           'codebook_version': ver}
    row.update(biblio(rid, s))
    for k in CODE_KEYS:
        if k in r:
            row[k] = r[k]
    row['grade'] = r.get('grade') or s.get('grade')
    for f, oldk in OLD_TEXT.items():
        row[f + '_detail'] = det.get(f) or (s.get(oldk) if isinstance(s.get(oldk), str) else '') or ''
    for f in ('modality', 'behavior', 'site', 'R5', 'edit_read', 'gen_operator', 'realization', 'static_equivalent', 'remove_target', 'localize_only', 'R1b', 'exclude'):
        if det.get(f):
            row[f + '_detail'] = det[f]
    # top-level <f>_detail keys of the batch row win over detail.<f> (same precedence as derive._detail, which check_batch uses)
    for k, v in r.items():
        if k.endswith('_detail') and isinstance(v, str) and v.strip():
            row[k] = v
    for k in ('E', 'P1', 'P2', 'P3'):
        row[k] = det.get(k) or s.get(k, '')
        for old_term, new_term in OLD_TERMS:
            row[k] = row[k].replace(old_term, new_term)
    for k in list(row):
        if (k.endswith('_detail') or k == 'boundary') and isinstance(row[k], str):
            row[k] = OLD_ROUTE_NOTE.sub('', row[k])
            row[k] = OLD_ROUTE_WORD.sub('', row[k]).replace('（）', '').replace('()', '').strip()
    if purpose := r.get('research_purpose') or s.get('research_purpose'):
        row['research_purpose'] = purpose
    dd = D.derive(row)
    row['derived'] = {k: v for k, v in dd.items() if k != 'problems'}
    if dd['problems']:
        problems[rid] = dd['problems']
    # Historical exclusions need an evidence-backed re-review before promotion.
    ex = row.get('exclude')
    if ex not in (None, '', 'none'):
        moved.append({'id': arxiv_of(row.get('link'), rid), 'category': EXCLUDE_CATEGORY.get(ex, ex),
                      'reason': f"{ex}（loop {rid}）：{row.get('exclude_detail') or ''}".rstrip('：'), 'title': row.get('title', ''), 'former_loop_id': rid})
        continue
    out.append(row)

if _args.review_patches:
    with open(_args.review_patches, encoding='utf-8') as handle:
        review_patches = json.load(handle)
    kept_rows = {row['id']: row for row in out}
    invalid_ids = review_patches.keys() - kept_rows.keys()
    if invalid_ids:
        sys.exit(f'--review-patches contains non-included loop IDs: {sorted(invalid_ids)}')
    review_fields = {'P1', 'P2', 'P3', 'E', 'E_locator', 'condition', 'notes'}
    for loop_id, fields in review_patches.items():
        if not fields or fields.keys() - review_fields or any(
            not isinstance(value, str) or not value.strip() for value in fields.values()
        ):
            sys.exit(f'--review-patches contains invalid review fields for {loop_id}')
        kept_rows[loop_id].update(fields)

order = {i: n for n, i in enumerate(expected)}
out.sort(key=lambda x: (order.get(base_id(x['id']), 10**6), x['id']))
moved.sort(key=lambda m: (order.get(base_id(m['former_loop_id']), 10**6), m['former_loop_id']))

kept_papers = {arxiv_of(x.get('link'), x['id']) for x in out}
# Drop a superseded paper-level exclusion only when the approved reinstatement is in this build.
reinstated = REINSTATED_PAPERS & kept_papers
exc = [e for e in json.load(open(ROOT + '/xai/data/r20_excluded.json', encoding='utf-8'))
       if e['id'] not in reinstated]
have = {e['id'] for e in exc}
for rid, reason in RETRACTED.items():
    arx = re.search(r'(\d{4}\.\d{4,5})', old[rid]['link']).group(1)
    if arx not in have:
        exc.append({'id': arx, 'category': 'withdrawn by authors', 'reason': reason, 'title': old[rid]['title'], 'former_loop_id': rid})
have = {e['id'] for e in exc}
for e in extra_excluded:
    if e['id'] not in have:
        exc.append(e)
have = {e['id'] for e in exc}
have_loops = {e.get('former_loop_id') for e in exc} | {i for e in exc for i in e.get('former_loop_ids', [])}

# moved loops, grouped by paper (arXiv id): a paper with no included loop left → one paper-level entry;
# a paper that still has an included loop → loop-level entries only (the page counts excluded papers, not loops)
by_paper = collections.OrderedDict()
for m in moved:
    by_paper.setdefault(m['id'], []).append(m)
paper_level, loop_level, already = [], [], []
for arx, ms in by_paper.items():
    if arx in kept_papers:
        loop_level += [dict(m, paper_status='paper still has included loops') for m in ms]
        continue
    if arx in have or any(m['former_loop_id'] in have_loops for m in ms):
        already.append(arx)
        continue
    cats = list(dict.fromkeys(m['category'] for m in ms))
    paper_level.append({'id': arx, 'category': cats[0], 'reason': '；'.join(m['reason'] for m in ms), 'title': ms[0]['title'],
                        'former_loop_id': ms[0]['former_loop_id'], 'former_loop_ids': [m['former_loop_id'] for m in ms],
                        **({'categories': cats} if len(cats) > 1 else {})})
exc += paper_level
json.dump(out, open(DEST, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
json.dump(exc, open(EXC_DEST, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
json.dump(loop_level, open(LOOP_EXC_DEST, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
json.dump({'problems': problems, 'audit': audit, 'missing': missing, 'moved_to_excluded': [m['former_loop_id'] for m in moved],
           'excluded_papers_added': [p['id'] for p in paper_level], 'excluded_loops_paper_kept': [m['former_loop_id'] for m in loop_level],
           'moved_paper_already_in_exclusion_list': already,
           'codebook_version_not_current': {k: v for k, v in sorted(version_not_current.items())}},
          open(REPORT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

st = [x for x in out if x['grade'] in ('A', 'B')]
print('rows', len(out), 'A/B', len(st), 'missing', len(missing), 'rows with problems', len(problems), 'moved loops', len(moved),
      '→ excluded papers added', len(paper_level), '/ loop-level (paper kept)', len(loop_level), '/ paper already listed', len(already))
print('codebook_version ≠', C.VERSION, {k: len(v) for k, v in version_not_current.items()})
print('mech', collections.Counter(x['derived']['mech'] for x in st))
print('pi3', collections.Counter(x['derived']['pi3'] for x in st))
print('problem types', collections.Counter(p.split(':')[0] for v in problems.values() for p in v).most_common(15))
