"""Self-check for a coded batch file: python -X utf8 check_batch.py <batch_output.json>
Prints errors (must fix) and consistency warnings (explain in notes). Codebook v6.0-draft5.
ERROR = invalid or missing code (derive.validate: every coded field of CODE_V6〈每一列要填的欄位〉 and codebook_version; exclude
  when codebook_version is the current version; exclude ≠ none rows only need U1, M2, exclude (M2 may be [] when exclude = criterion-2); uncertain must be a list of
  field codes) or a mechanical draft5 rule (derive.strict_checks): behavior other without behavior_detail; behavior none together
  with other values; exclude ≠ none without exclude_detail; U6_override without U6_override_reason; split rows (-s2, -s3, …)
  without N_parent = original id (N = inner: the outer row's id of the same paper) or with N = single.
warn  = consistency rules of design §7 and other mechanically checkable draft5 rules (derive.checks), plus batch-only checks:
  codebook_version ≠ codebook.VERSION; exclude not filled on a row coded with an earlier version; boundary 'assumed' without uncertain fields."""
import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import codebook as C
import derive as D


def batch_warnings(r):
    w = []
    if r.get('codebook_version') and r.get('codebook_version') != C.VERSION:
        w.append(f"codebook_version {r.get('codebook_version')} ≠ {C.VERSION}")
    if 'exclude' not in r and r.get('codebook_version') not in (None, '', C.VERSION):   # current-version rows: ERROR in validate
        w.append('exclude 未填（draft5 新欄位；收錄填 none，依 1 節不收填 criterion-n 並寫 detail.exclude）')
    if 'assumed' in (r.get('boundary') or '') and not r.get('uncertain'):
        w.append('boundary 記 assumed ⇒ uncertain 列出相關欄位（缺資訊的預設）')
    return w


d = json.load(open(sys.argv[1], encoding='utf-8'))
rows = d['rows'] if isinstance(d, dict) else d
err = warn = 0
for r in rows:
    dd = D.derive(r)
    errors = D.validate(r) + D.strict_checks(r, dd)
    other = [p for p in dd['problems'] if p not in errors] + batch_warnings(r)
    if errors:
        err += 1
        print(f"[ERROR] {r.get('id')}: " + '; '.join(errors))
    if other:
        warn += 1
        print(f"[warn]  {r.get('id')}: " + '; '.join(other))
    print(f"        {r.get('id')}: mech={dd['mech']} {dd['mech2']} | U6={dd['U6']} {dd['U6_rule']} | pi3={dd['pi3']} {dd['pi3_rule']}"
          f"{' (manual)' if dd['pi3_manual'] else ''} | views={','.join(dd['views'])}{' | ⚠' if dd['warn'] else ''}{' | B06 未達標' if dd['B06'] else ''}")
print(f'rows={len(rows)} with_errors={err} with_warnings={warn}')
sys.exit(1 if err else 0)
