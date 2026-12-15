# 知識庫分批重核的規則疑義

> 2026-12-14 已依[判決書](XAI2_爭議與裁定判決書_2026-12-13.md)結案。P01 選 A、P02 選 B，兩篇均已列候選。下列提問為歷史紀錄，請勿重複派審。[實施與驗證](JUDGMENT_2026-12-14.md)

## 2026-12-13 全量補審彙整

補審 b001–b217 的 8,650 篇判定中，逐筆統計 issues 共 0 項。[396 題套用紀錄](../kb/results/resume_20261212/ruling_audit.json)與[補審 QA 結果](BACKFILL_QA_2026-12-12.md)已留存。待補證另計，未把缺少證據當成規則歧義。下列正式資格試辦的兩篇不在 8,650 篇內，仍保留原來的 rule_pending，最後合併一次提問。

| 試辦論文 | 這次回到原文確認的範圍 | 尚待裁定的界線 |
|---|---|---|
| [2502.00127](https://arxiv.org/abs/2502.00127v1) | [本機原文](fulltext_cache/papers/2502.00127.txt)第 133、148、271–286、308 行。語言實驗見 Table III，音樂實驗見 Table IV。 | G10 排除只量內部相似度的設定。若 speaker embedding 本身即交付物，外部參考中心的相對相似度能否算輸出控制？ |
| [2502.18816 v1](https://arxiv.org/abs/2502.18816v1) 與 [v3](https://arxiv.org/abs/2502.18816v3) | [v1](fulltext_cache/papers/2502.18816v1.txt)第 753、795、906、910 行有 §VI 和 Table VII 的 fine-tuning 主實驗。[v3](fulltext_cache/papers/2502.18816.txt)第 55 行仍提這項應用，第 937 行的 Table VII 是另一項評測，第 1079 行已是結論。[期刊作者稿](https://scholars.cityu.edu.hk/ws/portalfiles/portal/516160362/509197638.pdf)這次傳回 HTTP 403，未另行取得。 | R78 說明讀數跨版本衝突時的優先順序。較早版本獨有的完整設定能否單獨收錄？ |

每項記批次、論文與設定 ID、原文定位、衝突條文、可選解讀與受影響紀錄。最後彙整請使用者一次裁定。

歷史全量開始後，各批由 runner 更新[歷史全量批次的累積疑義](../kb/results/backfill/RULE_ISSUES.md)。全量完成後與本檔合併去重，再一次提問。

## 正式資格首批

# 15 篇正式複審待裁定事項

## 2502.00127 的 speaker embedding

§V-C 對重建 embedding 的 SAE 語言與音樂特徵做 steering。Figure 5、Figure 6 與 Table III 比較介入前後到兩個參考中心的相對相似度。原文沒有評估下游 speaker identification 的決策。若模型本身的交付物是 embedding，這種外部定義的相對中心距離是否足以成立「可觀察的輸出控制」？

建議保留候選，等檢索、辨識、音訊或其他可驗證的任務行為證據。另一選項為將明確作為交付物的 embedding 及其獨立評估距離列為合格輸出，另標證據層級。

## 2502.18816 的版本歸屬

Grad-ECLIP 的 arXiv v1 §VI／Table VII 報告以歸因建立 region–phrase pairs 並作 fine-tuning 的主要比較。arXiv v3 與 IEEE TPAMI 作者稿在引言提及此應用，但均未列出這個設定的主要比較。現行條文指定同一方法不同版本的讀數優先採正式版，尚未直接規定「較早公開版本獨有的完整實驗」能否獨立入庫。

建議允許依 v1 原文獨立收錄、明記此設定只出現在該版本，並依同一論文識別碼去重。另一選項是僅以正式版判定收錄資格，將 v1 的完整設定保留在可檢索的候選與版本歷史。兩版各自的引文、定位及檔案雜湊見 final.jsonl。

