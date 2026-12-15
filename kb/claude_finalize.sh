#!/usr/bin/env bash
# usage: bash kb/claude_finalize.sh bNNN   (QA -> labels -> ordered release -> handoff line)
set -u; b=$1; cd "$(dirname "$0")/.."; T=${TEMP:-/tmp}
prev=$(printf b%03d $((10#${b:1}-1)))
[ -f kb/results/backfill/$prev/release/pages_receipt.json ] || { echo "WAIT $b: $prev not published"; exit 3; }
if [ ! -f kb/results/backfill/$b/release/pages_receipt.json ]; then
  if [ ! -f kb/results/backfill/$b/decisions.jsonl ]; then
    python -X utf8 -B kb/run_backfill.py --batch $b --local-only --reuse-reader-checkpoints $b --codex NONE --out kb/results/backfill_parallel/$b >/dev/null 2>&1
    python -X utf8 -c "import json,sys;d=json.load(open('kb/results/backfill_parallel/$b/$b/progress.json',encoding='utf8'));print('QA',d['batch'],d['complete'],d['counts'],d['error'][:600]);sys.exit(0 if d['complete'] else 1)" || exit 1
  fi
  python -X utf8 -B kb/claude_register_labels.py
  powershell -NoProfile -ExecutionPolicy Bypass -File "$T/xai-backfill-release-$b.ps1" > "$T/xai-$b-release-claude.log" 2>&1
  [ -f kb/results/backfill/$b/release/pages_receipt.json ] || { echo "RELEASE FAILED $b"; grep -E "Error|failed" "$T/xai-$b-release-claude.log" | tail -4; exit 2; }
fi
grep -q "^第 ${b:1} 批 GitHub Pages 已驗證（Claude" handoff/HANDOFF_KB_2026-12-05.md && { echo "already logged $b"; exit 0; }
python -X utf8 - "$b" <<'P'
import json,sys,glob,collections
b=sys.argv[1]; r=json.load(open(f'kb/results/backfill/{b}/release/pages_receipt.json',encoding='utf8'))
c=collections.Counter(json.loads(l)['status'] for l in open(f'kb/results/backfill/{b}/decisions.jsonl',encoding='utf8') if l.strip())
n=len(glob.glob('kb/results/backfill/b*/release/pages_receipt.json'))*40
line=f"\n第 {b[1:]} 批 GitHub Pages 已驗證（Claude 單人審查），提交 {r['commit']}，判定統計 {json.dumps(dict(c),ensure_ascii=False)}，累計 {n:,}/8,650 篇已發布。\n"
open('handoff/HANDOFF_KB_2026-12-05.md','a',encoding='utf8').write(line); print(line.strip())
P
