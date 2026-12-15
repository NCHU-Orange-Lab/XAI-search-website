"""Run the Round 24 reading pipeline in independent Codex CLI sessions."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import math
from pathlib import Path
import random
import shutil
import subprocess
import sys
from threading import Event, Thread

import qa_r24 as qa


TOOLS = Path(__file__).resolve().parent
REPO = TOOLS.parents[1]
ROOT = REPO / 'handoff/checks/r24_read'
LOGS = ROOT / 'codex_logs'
CODEX = shutil.which('codex')
GUARD = """
使用者最新指示「全部跑，不用管額度」，本輪正式作業已授權，取代 AGENTS 舊的暫停。
嚴守 brief 的角色隔離。只讀取本批所需資料及通用規則，只寫本角色本批的輸出。
批次記載的 Desktop/XAI 全文路徑以 Desktop/XAI2 的對應快取解析。快取只新增。
所有 Python 指令使用 -X utf8。優先使用全文快取和官方論文集。任何 arXiv 請求（包括 HTML、PDF、API）
只透過 `python -X utf8 handoff/round24_tools/fetch_arxiv_serial.py <HTTPS URL>`，跨代理共用 3 秒間隔。
請勿開啟 arXiv 搜尋結果或另用瀏覽器、curl、requests 直接請求。helper 遇到轉址時回報 HTTP 狀態，
另用 helper 請求允許的 arXiv 目標。遇到人機驗證或 bot 防護則停止或改用允許的一手來源。
不輸出可操作的生物武器、DNA 合成篩檢規避、暴力攻擊、武器、
漏洞利用開發或自主攻擊流程資訊，包括對實驗室目標。遇到這類內容時僅作安全的分類摘要。
用戶信箱不寫入輸出。不得登入、發送訊息、合併資料、建置、發布或啟動其他代理。
"""


def load(path):
    return json.loads(path.read_text(encoding='utf-8'))


def needs_judge(v):
    return (
        bool(v.get('proposed_verdict') or v.get('verdict_debatable') or v.get('rule_questions'))
        or v.get('split_ok') is False
        or any(check.get('severity') == 'error' or check.get('escalate')
               for check in v.get('row_checks', []))
    )


def run_agent(batch, brief, instructions, attempt):
    prompt = f'''
依照 {TOOLS / 'briefs' / (brief + '_V6.md')}（先完整讀取）。
OUT_ROOT = {ROOT}
{f"批次檔 = {ROOT / 'batches' / (batch + '.json')}" if brief != 'AUDIT' else ''}
{instructions}
{GUARD}
'''
    log = LOGS / f'{batch}-{brief.lower()}-{attempt}.log'
    with log.open('wb') as stream:
        result = subprocess.run(
            [CODEX, 'exec', '-c', 'model_reasoning_effort=medium',
             '--skip-git-repo-check', '--ephemeral',
             '--color', 'never', '--sandbox', 'danger-full-access', '-'],
            input=prompt.encode('utf-8'), stdout=stream, stderr=subprocess.STDOUT, cwd=REPO,
        )
    if result.returncode:
        raise RuntimeError(f'{batch} {brief} failed; see {log.name}')


def check_rows(ids, stage, meta, existing):
    problems = {}
    for aid in ids:
        errors, warnings = qa.check_paper(str(ROOT), aid, stage, meta, existing, True)
        if stage == 'final':
            errors += qa.stage_checks(str(ROOT), aid)
        if errors:
            problems[aid] = errors
    return problems


def missing(stage, ids):
    result = []
    for aid in ids:
        path = ROOT / stage / f'{aid}.json'
        try:
            valid = load(path).get('paper') == aid
        except (OSError, ValueError, AttributeError):
            valid = False
        if not valid:
            result.append(aid)
    return result


def run_batch(entry, meta, existing):
    batch, ids = entry['batch'], entry['ids']
    print(f'{batch} started', flush=True)
    errors = check_rows(ids, 'rows', meta, existing)
    if errors:
        run_agent(batch, 'READ', f'寫入 rows/<id>.json 並以 check_batch 和 qa 檢查。需處理：{errors}', 1)
        errors = check_rows(ids, 'rows', meta, existing)
        if errors:
            raise RuntimeError(f'{batch} reader QA: {errors}')
    absent = missing('verify', ids)
    if absent:
        run_agent(batch, 'VERIFY', f'只核對這些論文 {absent}，讀 rows/，寫 verify/<id>.json。', 1)
        if missing('verify', ids):
            raise RuntimeError(f'{batch} incomplete verification')
    disputed = [aid for aid in ids if needs_judge(load(ROOT / 'verify' / f'{aid}.json'))]
    absent = missing('judge', disputed)
    if absent:
        run_agent(batch, 'JUDGE', f'只裁定這些論文 {absent}，讀 rows/ 和 verify/，寫 judge/<id>.json。規則疑義也在受影響資料的 uncertain 與 notes 標記。', 1)
        if missing('judge', disputed):
            raise RuntimeError(f'{batch} incomplete judgment')
    for aid in ids:
        subprocess.run([sys.executable, '-X', 'utf8', str(TOOLS / 'apply_judge_r24.py'),
                        '--root', str(ROOT), '--paper', aid], check=True)
    errors = check_rows(ids, 'final', meta, existing)
    if errors:
        raise RuntimeError(f'{batch} final QA: {errors}')
    print(f'{batch} passed final QA', flush=True)


def remaining_usage():
    requests = [
        {'id': 1, 'method': 'initialize',
         'params': {'clientInfo': {'name': 'xai24_checkpoint', 'version': '1.0'}}},
        {'method': 'initialized'},
        {'id': 2, 'method': 'account/rateLimits/read'},
    ]
    process = subprocess.Popen(
        [CODEX, 'app-server'], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL, text=True, encoding='utf-8', cwd=REPO,
    )
    response = []

    def receive():
        for line in process.stdout:
            try:
                event = json.loads(line)
            except ValueError:
                continue
            if event.get('id') == 2:
                response.append(event.get('result') or {})
                break

    try:
        process.stdin.write(''.join(json.dumps(request) + '\n' for request in requests))
        process.stdin.flush()
        receiver = Thread(target=receive, daemon=True)
        receiver.start()
        receiver.join(timeout=12)
    finally:
        process.terminate()
        process.wait(timeout=5)
    if not response:
        return None
    result = response[0]
    limit = (result.get('rateLimitsByLimitId') or {}).get('codex') or result.get('rateLimits') or {}
    used = [
        record['usedPercent'] for record in (limit.get('primary'), limit.get('secondary'))
        if record and isinstance(record.get('usedPercent'), (int, float))
    ]
    return max(0, 100 - max(used)) if used else None


def monitor_usage(stop, checkpoint):
    while not stop.is_set():
        try:
            remaining = remaining_usage()
            if remaining is not None and remaining <= 5:
                checkpoint(remaining)
        except (OSError, ValueError, subprocess.SubprocessError) as error:
            print(f'Usage checkpoint retry pending: {error}', file=sys.stderr, flush=True)
        stop.wait(45)


def audit_all():
    entries = load(ROOT / 'batches/index.json')
    levels = {aid: entry['level'] for entry in entries for aid in entry['ids']}
    verdicts = {'include': [], 'exclude': []}
    for aid in sorted(levels):
        verdict = load(ROOT / 'final' / f'{aid}.json')['verdict']
        verdicts[verdict].append(aid)
    size = max(40, math.ceil(len(levels) * 0.05))
    rng = random.Random(24)
    sample = []
    for verdict, count in (('include', (size + 1) // 2), ('exclude', size // 2)):
        chosen = []
        for level in ('likely', 'maybe'):
            eligible = [aid for aid in verdicts[verdict] if levels[aid] == level]
            if eligible:
                chosen.append(rng.choice(eligible))
        sample.extend(chosen + rng.sample(
            [aid for aid in verdicts[verdict] if aid not in chosen], count - len(chosen)
        ))
    rng.shuffle(sample)
    audit = ROOT / 'audit'
    audit.mkdir(exist_ok=True)
    (audit / 'sample_codex.json').write_text(
        json.dumps({'seed': 24, 'papers': sample}, indent=2) + '\n', encoding='utf-8',
    )
    for offset in range(0, len(sample), 5):
        ids = sample[offset:offset + 5]
        group = f'audit-{offset // 5:02d}'
        output = audit / f'{group}.json'
        if not output.exists():
            run_agent(group, 'AUDIT',
                      f'依 AUDIT_V6 先獨立判定再讀 final/。論文 {ids}。待評結果是 final/<id>.json。'
                      f'寫入 {output}。', 1)
        if {p['paper'] for p in load(output)['papers']} != set(ids):
            raise RuntimeError(f'{group} incomplete audit output')
    print('Audit sample complete; evaluate §4.8 thresholds before merge.', flush=True)


def main():
    from checkpoint_codex_r24 import write_checkpoint

    parser = argparse.ArgumentParser()
    parser.add_argument('--start', type=int, required=True)
    parser.add_argument('--end', type=int, default=355)
    parser.add_argument('--workers', type=int, choices=(1, 2, 3), default=1)
    args = parser.parse_args()
    if not CODEX:
        parser.error('Codex CLI was not found')
    if not 0 <= args.start <= args.end <= 355:
        parser.error('Expected 0 <= start <= end <= 355')
    subprocess.run([sys.executable, '-X', 'utf8', str(TOOLS / 'build_rulepack.py'), '--check'], check=True)
    LOGS.mkdir(exist_ok=True)
    meta, existing = qa.arxiv_meta(), qa.existing_ids()
    entries = load(ROOT / 'batches/index.json')[args.start:args.end + 1]
    failures = []
    write_checkpoint()
    stop_monitor = Event()
    Thread(target=monitor_usage, args=(stop_monitor, write_checkpoint), daemon=True).start()
    consecutive_failures = 0
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        for offset in range(0, len(entries), args.workers):
            wave = entries[offset:offset + args.workers]
            jobs = [(entry, pool.submit(run_batch, entry, meta, existing)) for entry in wave]
            for entry, future in jobs:
                try:
                    future.result()
                    consecutive_failures = 0
                except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as error:
                    failures.append(entry['batch'])
                    consecutive_failures += 1
                    print(str(error), file=sys.stderr, flush=True)
            write_checkpoint()
            if consecutive_failures >= 3:
                print('Three consecutive batches failed; pausing to investigate.', file=sys.stderr)
                break
    if failures:
        write_checkpoint(remaining_usage())
        stop_monitor.set()
        print('Batches requiring follow-up:', ', '.join(failures), file=sys.stderr)
        return 1
    if args.end == 355:
        subprocess.run([sys.executable, '-X', 'utf8', str(TOOLS / 'apply_judge_r24.py'),
                        '--root', str(ROOT), '--all'], check=True)
        subprocess.run([sys.executable, '-X', 'utf8', str(TOOLS / 'qa_r24.py'),
                        '--root', str(ROOT), '--all', '--stage', 'final'], check=True)
        audit_all()
    write_checkpoint(remaining_usage())
    stop_monitor.set()
    return 0


if __name__ == '__main__':
    sys.exit(main())
