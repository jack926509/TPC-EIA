# 台電環保與發電業務資料庫（HTML 查詢版）

本專案以原有五廠環評網站為基礎，整合台中（一、二期）、協和、大林、興達（一、二期）、通霄二期共 7 項環評計畫之結構化指標（燃料需求、傳統空污、甲醛、氨氣／溢氨、溫室氣體、用水與溫排水），並預留各電廠與機組歷年污染物排放與燃料量資料表，建置為單一自包含互動式 HTML 查詢資料庫。

## 資料處理原則

- 結構化資料源分兩大獨立領域維護於 `data/`：
  - **環評資料**：`catalog.json`、`eia_records.json`、`unit_transitions.json`（涵蓋台中一二期、協和、大林、興達一二期、通霄二期）。
  - **歷年資料**：`history_catalog.json`、`historical_emissions.json`、`historical_fuels.json`（與環評完全獨立，可持續納管全台各電廠及個別機組）。
- PDF 與 Markdown 必須成對保存，Markdown 記錄來源網址、原始檔名、頁數、SHA-256、擷取方式及 `<!-- PDF_PAGE: N -->` 頁碼標記。
- 污染物數值須分清楚「環評承諾」、「總量管制線」、「採購保證值」、「送審擬採」、「文件推估」與「操作許可證數值」，不得互相替代；未列或不適用之欄位須為 `null`，不可誤填 `0`。
- 環評書推估年度序列存放於 `eia_records.json`，不與 `historical_emissions.json` 歷年實際運轉數據混放。
- `index.html` 及各電廠子頁（`hsingta/`、`hsingta2/`、`tunghsiao/`）是建置產物，不直接手工修改；正式來源為 `data/*.json`、`scripts/build_site.py`、`scripts/render_db_ui.py` 與各廠摘要 HTML。

## 建立環境

```bash
cd /Users/xieh/Desktop/台電公司/環評/TPC-EIA
python3 -m pip install -r requirements.txt
```

若要重新執行 PDF 轉 Markdown，另需安裝 Poppler 的 `pdftoppm` 與 Tesseract，並具備 `chi_tra`、`eng` 語言資料；轉檔規則依 `eia-pdf-to-md` skill。只有執行既有資料驗證與網站建置時，不會重新進行 OCR。

## 建置與驗收

依序執行，避免多個程序同時改寫建置成品：

```bash
python3 scripts/validate_db.py
python3 scripts/build_site.py
python3 scripts/verify_eia_sources.py
python3 scripts/audit_pdf_quality.py
python3 -m unittest discover -s tests -v
```

各指令用途：

- `validate_db.py`：驗證 `data/*.json` 的 Schema、外鍵參照與數值性質防呆規則。
- `build_site.py`：驗證資料庫並由 `data/*.json` 與各廠摘要 HTML 重建整合資料庫站及各廠子頁。
- `verify_eia_sources.py`：核對 15 組 PDF／Markdown 的頁數、頁碼序列、來源欄位及 SHA-256。
- `audit_pdf_quality.py`：統計原生文字頁、OCR 候選頁、原始空白頁與 Markdown 低文字量頁。
- 單元測試：驗證資料庫 Schema、內嵌 JSON、4 大工作區與 6 廠 UI 結構、來源鏈及建置可重現性。

品質稽核的 OCR 候選頁是依原始 PDF 的文字量與異常字元比例推定，用於找出必須視覺抽查的頁面；它不代表本次重新執行 OCR。章名頁、地圖與流程圖即使文字少，也可在人工視覺確認後判定為正常。

## 本機預覽

```bash
python3 -m http.server 8000
```

瀏覽 `http://localhost:8000/`，桌面與手機尺寸都要確認：五廠頁籤、雜湊路由、目錄開關、表格橫向捲動、整頁無水平溢位、瀏覽器無 console error。

## 外部同步界線

Google Drive 上傳及 GitHub push／Pages 發布會改變外部狀態，執行前要再次確認精確檔名、目的資料夾與「不刪除、不覆蓋、不改共用權限」條件。公開網站只有在 push 後完成實際瀏覽器驗收，才能宣告已更新。
