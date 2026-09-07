# 台電五廠環評限制整合網站

整合台中、協和、大林、興達、通霄環評摘要的靜態網站，附 PDF／Markdown 來源與品質驗證工具。

## 資料與網站來源

- `sources/site/` 是隨專案提供、可編輯的網站摘要與版面片段；`scripts/build_site.py` 負責組裝。
- `index.html`、`hsingta/index.html`、`tunghsiao/index.html` 是建置產物，不直接手工修改。
- 本次來源片段從既有網站版本 `4b64d4ca4151a9615f4c18c1bf3915c1029a0c3a` 拆出，重建輸出逐位元組一致。它們不是重新從 PDF 擷取或核實的資料。
- 原始 15 組 PDF／Markdown **未包含在儲存庫中**。網站建置成功不代表完成原始資料驗證。
- 污染物數值須區分環評承諾、管制線、文件推估與操作許可證數值，保留年度、適用條件、單位及來源頁碼。

## 建立環境

Python 3.10 以上；以下為 macOS／Linux 指令：

```bash
git clone https://github.com/jack926509/TPC-EIA.git
cd TPC-EIA
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Windows 可使用 `py -m venv .venv`，並以 `.venv\Scripts\Activate.ps1` 啟用。
網站建置只使用 Python 標準函式庫；執行 PDF 驗證與完整單元測試才需要 requirements 中的套件。
這個儲存庫不含 PDF 轉 Markdown／OCR 程式；需要重新轉檔時，須另備轉檔流程、Poppler、Tesseract 與 `chi_tra`、`eng` 語言資料。

## 建置與一般測試

```bash
python scripts/build_site.py
python -m unittest discover -s tests -v
python -m http.server 8000
```

瀏覽 `http://localhost:8000/`。預設從 `sources/site/` 建置至專案根目錄，不需要既有輸出或外部摘要。
測試包括無輸出檔的新目錄重建、輸出一致性、缺檔保護、來源驗證與 HTML 靜態結構。
鍵盤與手機相關單元測試是結構檢查，不取代實際瀏覽器操作。

| 環境變數 | 用途／預設 |
|---|---|
| `TPC_EIA_OUT_DIR` | 網站輸出目錄，預設為本專案根目錄 |
| `TPC_EIA_SOURCE_DIR` | 選用：指定舊式五廠完整摘要 HTML 的上層目錄；一旦指定，不會悄悄改用內附片段 |
| `TPC_EIA_AUX_OUT_DIR` | 選用：額外輸出 `興達/index.html`、`通霄/index.html`；未指定就不額外寫出 |
| `TPC_EIA_DATA_DIR` | PDF／Markdown 根目錄，預設為專案的 `source-data/`，與網站摘要目錄分開 |
| `TPC_EIA_REQUIRE_SOURCES=1` | 正式驗收時禁止因來源目錄缺少而略過兩項整合測試 |

舊式摘要模式要求以下檔案全部存在，缺少時會一次列出並停止，寫出前不修改成品：

```text
台中燃氣計劃/台中電廠燃氣計畫_一二期環說書重點摘要.html
協和/協和電廠環評_5-7-8-9章重點摘要.html
大林/大林電廠環說書_5-7-8-10章重點摘要.html
興達/興達電廠環評_5-7-8章重點摘要.html
通霄/通霄電廠環評_5-7章重點摘要.html
```

## 原始資料配置與正式驗收

請向資料保管者取得同版本 PDF／Markdown 成對檔案，放在 `source-data/` 或自行指定的資料根目錄。
目前無完整且已驗證的 15 組下載清單，不能用網站 HTML 代替原始 PDF，也不能由摘要臆造逐頁 Markdown。
網站上的興達、通霄 Drive 連結可供回查，但本次未確認下載權限或完整性。

以下路徑相對於資料根目錄：

| 電廠／章節 | PDF | Markdown |
|---|---|---|
| 台中／一期第五章 | `台中燃氣計劃/台中一期_C05.pdf` | `台中燃氣計劃/台中發電廠新建燃氣機組計畫_第5章.md` |
| 台中／一期第七章 | `台中燃氣計劃/台中一期_C07.pdf` | `台中燃氣計劃/台中發電廠新建燃氣機組計畫_第7章.md` |
| 台中／二期第五章 | `台中燃氣計劃/台中二期_C05.pdf` | `台中燃氣計劃/台中電廠第二期新建燃氣機組計畫_第5章.md` |
| 台中／二期第七章 | `台中燃氣計劃/台中二期_C07.pdf` | `台中燃氣計劃/台中電廠第二期新建燃氣機組計畫_第7章.md` |
| 協和／第五章 | `協和/C05.pdf` | `協和/協和發電廠更新改建計畫_第5章.md` |
| 協和／第七章 | `協和/C07.pdf` | `協和/協和發電廠更新改建計畫_第7章.md` |
| 大林／第五章 | `大林/C05.pdf` | `大林/大林發電廠燃氣機組更新改建計畫_第5章.md` |
| 大林／第七章 | `大林/C07.pdf` | `大林/大林發電廠燃氣機組更新改建計畫_第7章.md` |
| 大林／第八章 | `大林/C08.pdf` | `大林/大林發電廠燃氣機組更新改建計畫_第8章.md` |
| 大林／第十章 | `大林/C10.pdf` | `大林/大林發電廠燃氣機組更新改建計畫_第10章.md` |
| 興達／第五章 | `興達/C05.pdf` | `興達/興達電廠燃氣機組更新改建計畫_第5章.md` |
| 興達／第七章 | `興達/C07.pdf` | `興達/興達電廠燃氣機組更新改建計畫_第7章.md` |
| 興達／第八章 | `興達/C08.pdf` | `興達/興達電廠燃氣機組更新改建計畫_第8章.md` |
| 通霄／第五章 | `通霄/C05.pdf` | `通霄/通霄電廠第二期更新改建計畫_第5章.md` |
| 通霄／第七章 | `通霄/C07.pdf` | `通霄/通霄電廠第二期更新改建計畫_第7章.md` |

每份 Markdown 須有文件標題、開發單位、原始公開連結、原始 PDF 檔名、PDF 頁數、單一 SHA-256 欄位、擷取方式、台北時間轉換日期，以及從 1 開始連續的 `<!-- PDF_PAGE: N -->` 標記。
SHA-256 可使用純文字或一對反引號包住 64 位十六進位字元，必須與 PDF 實際值一致。

```bash
export TPC_EIA_DATA_DIR="/absolute/path/to/source-data"
python scripts/verify_eia_sources.py
python scripts/audit_pdf_quality.py
TPC_EIA_REQUIRE_SOURCES=1 python -m unittest discover -s tests -v
```

兩支稽核 CLI 都支援 `--source-root /absolute/path` 覆寫資料根目錄，以及 `--json` 輸出完整報告。
各步驟都須成功才算正式驗收；CLI 遇到缺少來源會失敗，不會略過。
一般測試在沒有來源目錄時會明示略過兩項資料整合測試；不可將其描述為 15 組來源驗證通過。

## 低文字量頁的人工確認

PDF 原生文字不足或異常字元偏多時會列為 OCR 候選頁，此判斷不是 OCR 已完成的證據。
Markdown 的低文字量／異常頁會阻擋品質稽核通過。先修復遺漏文字；若是地圖、章名頁等合理例外，應由人工回查 PDF 後記錄。

人工紀錄放在 Markdown 旁，檔名為 `<原 Markdown 檔名>.review.json`，例如 `chapter.md.review.json`：

```json
{
  "pdf_sha256": "填入實際 PDF 的 SHA-256",
  "markdown_sha256": "填入實際 Markdown 的 SHA-256",
  "reviewed_by": "實際確認人",
  "reviewed_at": "2026-09-07",
  "pages": {
    "3": "人工確認為地圖頁；記錄實際確認內容及保留位置"
  }
}
```

這是格式範例，不能直接作為已確認紀錄。頁碼從 1 開始，日期使用 `YYYY-MM-DD`。
兩個雜湊都核對實際檔案位元組，PDF 或 Markdown 有變動就必須重新確認；缺少原因、確認人、有效日期或合法頁碼也會失敗。
有效例外會出現在 JSON 報告的 `reviewed_markdown_pages`，未解決頁列於 `unresolved_markdown_pages`。
人工紀錄不能略過頁碼、來源中繼資料與 PDF 雜湊檢查。

## 瀏覽器驗收

桌面與手機尺寸都需實際確認：五廠頁籤、台中期別、網址雜湊定位、目錄開關、鍵盤操作、表格橫向捲動、整頁無水平溢位、瀏覽器無 console error。
本次修正以建置成品逐位元組不變確認網站內容保留，尚未補做實際瀏覽器驗收。

## 外部同步界線

Google Drive 上傳及 GitHub push／Pages 發布會改變外部狀態，執行前要再次確認精確檔名、目的資料夾與「不刪除、不覆蓋、不改共用權限」條件。公開網站只有在 push 後完成實際瀏覽器驗收，才能宣告已更新。
