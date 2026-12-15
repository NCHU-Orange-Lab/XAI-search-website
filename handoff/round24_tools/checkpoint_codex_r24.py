"""Write an atomic handoff from the batch index and on-disk Round 24 outputs."""

import argparse
from datetime import datetime, timezone, timedelta
import json
import os
from threading import get_ident

from run_codex_r24 import ROOT, check_rows, load, missing, needs_judge, qa


HANDOFF = ROOT / 'HANDOFF_R24_CODEX.md'


def write_checkpoint(remaining=None):
    entries = load(ROOT / 'batches/index.json')
    meta, existing = qa.arxiv_meta(), qa.existing_ids()
    completed, pending, questions = [], [], []
    for entry in entries:
        batch, ids = entry['batch'], entry['ids']
        rows = check_rows(ids, 'rows', meta, existing)
        verified = [aid for aid in ids if aid not in missing('verify', ids)]
        disputed = [aid for aid in verified if needs_judge(load(ROOT / 'verify' / f'{aid}.json'))]
        stages = {
            'Reader / 初稿 QA': list(rows),
            'Verifier': [aid for aid in ids if aid not in verified],
            'Judge': missing('judge', disputed),
            '裁決套用 / 最終 QA': list(check_rows(ids, 'final', meta, existing)),
        }
        if any(stages.values()):
            pending.append(f"- `{batch}` · " + '；'.join(
                f"{stage} {', '.join(papers)}" for stage, papers in stages.items() if papers
            ))
        else:
            completed.append(batch)
        for aid in verified:
            for question in load(ROOT / 'verify' / f'{aid}.json').get('rule_questions') or []:
                questions.append(f"- `{aid}` · {json.dumps(question, ensure_ascii=False)}")
    now = datetime.now(timezone(timedelta(hours=8))).isoformat(timespec='minutes')
    remaining_text = f'Codex 額度最少的時間窗剩 {remaining}%。' if remaining is not None else '此快照依磁碟狀態產生。'
    lines = [
        '# 第 24 輪 Codex 接續交接', '', f'快照時間 {now}。{remaining_text}', '',
        '使用者已授權跑完整第 24 輪，不需逐批核准額度。另要求剩 5% 時寫交接。',
        '使用者要求從 r000 以 medium 重跑。進度只計入目前活動目錄的成果。前一輪產出與日誌保存在 handoff/archive/backups/r24_read/archive_before_medium 資料夾。',
        'ASMR 表 1／表 2、先前分類疑點、2024–2025 獨立系統性檢索三項仍暫停。',
        '先讀 RUNLOG.md、RUNBOOK_R24.md 和各角色 brief，再核對是否有背景 runner 正在寫入。',
        '使用 XAI2 全文快取，保留角色隔離。規則疑義標記 uncertain 並交使用者裁定。',
        '', f'## 已通過最終 QA · {len(completed)}／{len(entries)} 批', '',
        '、'.join(completed) or '無', '',
        '## 未完成批次及論文', '', *(pending or ['無']), '',
        '## 待使用者裁定的規則疑義', '', *(questions or ['無']), '',
        '## 尚待完成的全輪步驟', '',
        '- 依上表補齊各批缺少的階段。runner 的逐階段日誌位於 r24_read/codex_logs/。',
        '- 檢查全輪 QA 報表、W7–W9 原文與書目警告、W3 notes，處理任何 ERROR。',
        '- 依手冊 §4.8 固定種子抽查 5%，由獨立 Auditor 評分。未達門檻依原因補做並重驗。',
        '- 整理規則問題交使用者決定。若規則修改，重產規則包並重做受影響的標註。',
        '- 確認先前 pre_decided 撤稿資料，依 §4.9 轉成合併輸入，先暫存試合併並查 merge_report。',
        '- 正式合併、依專案規程重建並檢查網頁。用同一份已驗證的建置更新 Cloudflare Pages 與原 ChatGPT Site，核對兩站 HTML 和四份 JSON。',
        '- 完成 RUNLOG 的欄位修正統計、代理數、稽核結果和發布驗證，再更新最新專案交接。',
        '',
    ]
    temporary = HANDOFF.with_suffix(f'.{os.getpid()}.{get_ident()}.tmp')
    temporary.write_text('\n'.join(lines), encoding='utf-8')
    temporary.replace(HANDOFF)
    if remaining is not None and remaining <= 5:
        threshold = HANDOFF.with_stem(HANDOFF.stem + '_5_PERCENT')
        temporary.write_text('\n'.join(lines), encoding='utf-8')
        temporary.replace(threshold)
    print(f'{HANDOFF}: {len(completed)} of {len(entries)} batches complete', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--remaining', type=int)
    write_checkpoint(parser.parse_args().remaining)
