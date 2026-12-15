# Chrome 搜尋與章節導覽修正

[正式網站第 04 章](https://nchu-orange-lab.github.io/XAI-search-website/#ch=explorer) · [第 03 章](https://nchu-orange-lab.github.io/XAI-search-website/#ch=candidates) · [最終部署](https://github.com/NCHU-Orange-Lab/XAI-search-website/actions/runs/49163017284) · [正式建置](../kb/results/chrome_stream_1214/production/) · [發布回執](../kb/results/chrome_stream_1214/pages_receipt.json)

臺灣時間 2026-12-14 05:01:51 GitHub Pages 完成部署，提交為 `880a5be90314579217b41afd91c7ca68dd07554c`。最終樹含 22,359 個檔案，含兩個沿用檔案。線上比對 103 項資產全部一致，包含 64 個分檔。AI 搜尋 published 已指向這版的 11 個來源，N017 查詢命中 2405.14917。

原本出現問題的 Chrome 分頁已重新整理，下載期間可在第 03、04 章切換。第 04 章搜尋 ReDiverse 得到 1 篇、2 個 loop，第 03 章在候選範圍搜尋 steering 得到 376 篇。首頁 Enter 搜尋 2405.14917 得到 1 篇、1 個 loop。清空後回到正式 4,520 篇、7,579 個 loop 及候選 4,264 篇。未觀察到 Chrome console error。原分頁已留在第 04 章，無測試字詞。

初次在此 Chrome 併行載入兩章需要數分鐘，下載完成前僅能先輸入搜尋詞。快取可用時，在新 Chrome 分頁切換至第 04 章到顯示全部筆數約 4.4 秒，接著重新搜尋 ReDiverse 約 0.9 秒。這是單次測量，其他連線的速度可能不同。

本次只更新網站互動及發布檢查，論文裁定與原始資料沿用[判決實施紀錄](JUDGMENT_2026-12-14.md)。[第一版](https://github.com/NCHU-Orange-Lab/XAI-search-website/commit/f48d9b3ec0300e2e1d2271144ac5bb17c6843f68)相較於 ef64bc01 只修改 index.html 和 candidates.html，另加 64 個公開分檔。[第二版](https://github.com/NCHU-Orange-Lab/XAI-search-website/commit/880a5be90314579217b41afd91c7ca68dd07554c)修改這兩份 HTML 內的下載程式。八份 JSON 與 kb/manifest.json 的 SHA-256 均相同。

## 重現與原因

Chrome 網址顯示第 04 章，畫面仍在第 00 章。點第 03 章後網址跟著變動，畫面未切換，首頁輸入 ReDiverse 送出也沒有作用。Chrome 已完成五個小檔，仍在讀取 41,121,715 bytes 的 loops.json。舊版等六檔完成才綁定導覽與首頁搜尋。長時間等待後才有反應，若任一必需檔案讀取失敗，導覽也會失效。未據此判定 Chrome 下載延遲的網路原因。

## 變動

- [章節與論文搜尋](../xai/v6/papers_v6.js)先接上導覽、鍵盤快捷鍵及首頁搜尋。第 00 章與直接進入第 03 章不會先下載正式論文。第 04 章保留載入中輸入的關鍵字。第 05、06 章依最近一次篩選繪圖，矩陣展開才加入剩餘連結，第 08 章參考文獻只渲染目前顯示的筆數。
- [候選搜尋](../xai/v6/candidate_search.html)和第 04 章使用[共用載入程式](../xai/v6/json_loader.js)。第一版的 20 秒總時限在 Chrome 實測遇到逾時。第二版改為各章共用三個請求名額，排隊不計時，每次收到資料都重新計算 90 秒閒置時間，已載入且檔名相同的分檔優先使用快取。單段失敗自動再試一次，仍失敗時提供重試按鈕。三種資料分別為正式 loop 28 段、候選紀錄 30 段、繁中摘要 6 段。
- [分檔建置](../xai/v6/json_parts.py)依內容 SHA-256 前 16 碼命名，單檔上限 1,500,000 bytes。[發布程式](../kb/publish_pages.py)重算所有分檔及 HTML 引用順序，阻擋遺漏、竄改或額外檔案。更換資料時用新的輸出目錄，避免與既有建置混用。AI 搜尋與知識庫繼續讀八份原始 JSON，避免重複計數。

## 檢查紀錄

- [建置](../kb/results/chrome_stream_1214/build.log)及[發布前檢查](../kb/results/chrome_stream_1214/qa.log)通過。建置中 3,394 列提示為第 22 輪歷史閱讀紀錄涵蓋數。分檔重組驗證可執行 `node kb/results/chrome_stream_1214/check_parts.cjs`。測試包含分段次序、失敗重試、共用並行上限、跨區塊 UTF-8 解碼、持續傳輸與連線閒置。
- Chrome 本機測試涵蓋九章切換、第 00 章送出、第 03 章候選搜尋、獨立候選頁、第 04 章清空搜尋還原 4,520 篇與 7,579 個 loop、第 05 章矩陣展開 45 筆、第 08 章書目 30 → 60 筆及識別碼查詢。桌面及 375 px 的第 03、04 章無水平溢出，深淺模式可切換。
- [本機測試伺服器](../kb/results/chrome_1214/preview.py)在 8791 提供正常建置、8792 對各組第一個分檔模擬兩次 HTTP 503。兩個搜尋頁重試後保留查詢，結果為 ReDiverse 1 篇 2 個 loop、候選範圍 steering 376 篇。
- [第二版預覽](../kb/results/chrome_stream_1214/preview.py)在 8793 使用本機 HTML 搭配 GitHub Pages 正式資料檔，8794 使用本機完整建置。Chrome 實測 8793 收到全部 64 個正式分檔，兩章搜尋數量相同。
