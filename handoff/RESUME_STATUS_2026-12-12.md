# 2026-12-13 全量補審完成

> 後續已於 2026-12-14 套用[爭議判決書並完成合併](JUDGMENT_2026-12-14.md)。下列數字反映前一版，試辦兩題與 153 篇待補證均已有處置。

截至臺灣時間 02:19，b001–b217 共 **217 批、8,650 篇**皆完成 QA，已按順序發布並驗證 [GitHub Pages](https://nchu-orange-lab.github.io/XAI-search-website/)。[最後一筆提交](https://github.com/NCHU-Orange-Lab/XAI-search-website/commit/c5dd7a06c3d70fff19db59c57bf3234c474cefc2) · [線上回執](../kb/results/backfill/b217/release/pages_receipt.json) · [逐筆比對](../kb/results/resume_20261212/final_verification.json)

- 已核對全部 217 份回執及鎖定的輸入檔案。此次 141 批修訂、29 批新審依序產生 170 個 commit，順序與交接紀錄相符。39 個線上檔案通過最後一次發布驗證，另比對線上資料的 4,230 個正式 loop 與 6,522 篇非正式判定，差異為 0。
- 全量共 2,128 篇正式、4,088 篇候選、2,069 篇排除、167 篇參考、153 篇待補證、45 篇撤稿。全站連同其他批次合計 4,516 篇正式論文、7,574 個 loop。
- 本次從 b189 新審 1,130 篇。412 篇正式（715 個 loop）、696 篇候選、14 篇參考、6 篇待補證、2 篇排除。[證據缺口與 QA](BACKFILL_QA_2026-12-12.md) · [逐題裁定對照](../kb/results/resume_20261212/ruling_audit.json)
- [1,473 個任務](../kb/results/resume_20261212/effort_audit.json)均為 medium，同時最多 12 位，每篇一位審查者，未做獨立核對。額度剩 29%，未觸及 3% 暫停線。派工、預檢與發布程序已結束，沒有未發布批次或待續的發布鎖定項目。請勿重新啟動舊 runner。
- [全量規則歧義](../kb/results/backfill/RULE_ISSUES_ALL.md)共 0 項。試辦 15 篇中另有兩項 rule_pending，已依[合併提問清單](KB_RULE_QUESTIONS.md)一次詢問。未收到裁定前保留原狀。
- 最後一批的 MAT-STEER 原判定已引第 62 行，但 year 欄缺值。依[ACL Anthology](https://aclanthology.org/2025.acl-long.1007/)與原文補入 2025，封存原未發布版本，重跑 b217 後確認 10 篇只變更這一欄。4 個 loop 零錯誤、零警告。
- 建置日誌的 merge_report.json 涵蓋率警告來自第 22 輪的歷史標註統計。當輪分母保持原始紀錄；本次補審的結果、引文與完成數均另依各批檢查點核對。

[本次工作方法與原始檔位置](HANDOFF_CODEX_2026-12-12.md) · [逐批紀錄](HANDOFF_KB_2026-12-05.md)
