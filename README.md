# 台電環保業務查詢｜環評資料與歷年資料

將台電各電廠**環境影響評估文件**與**全公司歷年實際排放／燃料使用量**分流建檔，編譯為單一自包含 HTML 查詢網頁——無需後端伺服器或外部套件，本機直接開啟即可離線查閱，亦支援靜態託管於電腦與手機瀏覽。

> [!IMPORTANT]
> **兩大核心設計原則**
> 1. **環評與歷年資料完全切割**：環評資料（六廠七案）與歷年資料（涵蓋北、中、南、離島各電廠及個別機組）採各自獨立之主檔與導覽，互不耦合。
> 2. **環評原文一字不改**：既有各廠環評摘要（台中一期／二期／機組更替、協和、大林、興達一期、興達二期、通霄）均依環評文件原文整理，所有數值皆標註來源 PDF 頁碼與文件性質。

---

## 一、系統架構與資料分流

```mermaid
flowchart LR
    subgraph EIA["環評資料（六廠七案）"]
        E1["data/catalog.json<br/>電廠・計畫・別名・來源"]
        E2["data/eia_records.json<br/>84 筆可追溯環評條件"]
        E3["data/unit_transitions.json<br/>台中 C07 機組與排量推估"]
        E4["各廠環評原文摘要 HTML"]
    end

    subgraph HIST["歷年資料（全公司多電廠）"]
        H1["data/history_catalog.json<br/>全台電廠與機組主檔"]
        H2["data/historical_emissions.json<br/>歷年排放量・濃度・強度"]
        H3["data/historical_fuels.json<br/>歷年各類燃料使用量"]
    end

    V["scripts/validate_db.py<br/>雙主檔 Schema 與加總驗證"]
    B["scripts/build_site.py<br/>自包含 HTML 確定性建置"]
    OUT["index.html + 各廠獨立頁<br/>離線即開・零外部 CDN"]

    EIA --> V
    HIST --> V
    V --> B
    E4 --> B
    B --> OUT
```

---

## 二、介面與分頁架構（UX/UI）

全站採**雙層輕量頂部導覽＋預設收合浮動目錄**設計，將完整閱讀寬度留給表格與圖表：

| 層級 | 分區 | 子分頁與路由 | 設計重點 |
|---|---|---|---|
| **第一層：領域切換** | **環評資料** | `總覽對照`（`#eia-overview`）<br/>`台中` / `協和` / `大林` / `興達一期` / `興達二期` / `通霄` | 各廠以專屬主題色底線區隔；台中保留原有 `一期`、`二期`、`機組更替` 原文，並另設第四子分頁 `全廠排放與用煤推估`（`#taichung/p4`）。 |
| **第一層：領域切換** | **歷年資料** | `歷年空氣污染物`（`#history/emissions`）<br/>`歷年燃料使用量`（`#history/fuels`） | 獨立深海軍藍主題，支援區域（北／中／南／離島）、電廠、統計層級（全廠合計／個別機組）、污染物／燃料與統計方式篩選。 |
| **章節目錄抽屜** | **按需展開** | 單廠環評頁左上 `☰ 目錄` | 預設完全收合（釋放最大 `1,240px` 置中閱讀寬度）；點選後以浮動抽屜覆蓋展開，不擠壓內文，按 `Esc` 或點擊空白處即收合。 |

---

## 三、環評資料收錄範圍（5 座電廠、7 項環評案）

| 電廠／計畫 | 審查狀態 | 網頁路由 | 收錄重點（皆附 PDF 頁碼） |
|---|---|---|---|
| **台中一期** | 已核定 | `#taichung/p1` | 2 部燃氣（≤260 萬瓩）、天然氣需求、NOx／PM／SOx、溫室氣體、用水與溫排水 |
| **台中二期** | 已核定 | `#taichung/p2` | 4 部燃氣（≤550 萬瓩）、溢氨 2 ppm 保證值、甲醛 0.091 ppm 上限、全廠減煤與 CO₂e |
| **台中全廠推估** | 環說書推估 | `#taichung/p4` | 107～114 年逐年（表 7.1.2-13 最劣／表 7.1.2-14 常態）銜接二期 5 階段（表 7.1.2-10～11、圖 7.1.2-5） |
| **協和** | 已核定 | `#hsiehho` | 2 部燃氣（≤260 萬瓩）、填海縮減、溢氨 2 ppm 與甲醛 0.091 ppm 模擬、海水冷卻 70 CMS |
| **大林** | 已核定 | `#dalin` | 2 部燃氣（≤140 萬瓩）、NOx 568 噸/年抵換（775 噸額度）、溢氨 2 ppm 保證值、溫排水 140.5 CMS |
| **興達一期** | 已核定 | `#hsingta` | 3 部燃氣（≤390 萬瓩）、NOx 1,735 噸/年、Ammonia slip 257.4 噸/年、80%／90% 總量警戒 |
| **興達二期** | **審查中** | `#hsingta2` | 2 部燃氣（≤280 萬瓩）、送審章節與專一審簡報整理（溢氨 2 ppm、甲醛 0.091 ppm 專審條件另列） |
| **通霄二期** | 已核定 | `#tunghsiao` | 5 部燃氣（≤330 萬瓩）、NOx 承諾量（1,061）與模式推估（1,326）分欄呈現、海淡與溫排水 |

---

## 四、專案結構

```text
TPC-EIA/
├── data/
│   ├── catalog.json                # 環評主檔（電廠、7 環評案、污染物別名、17 份 SHA-256 來源）
│   ├── eia_records.json            # 84 筆環評條件項目（燃料、空污、甲醛、氨氣、CO₂e、水資源）
│   ├── unit_transitions.json       # 台中一期逐年與二期商轉階段機組配置／排放／用煤推估
│   ├── history_catalog.json        # 歷年資料獨立主檔（預建北／中／南／離島 10 座電廠，可自由擴充）
│   ├── historical_emissions.json   # 歷年各電廠與機組空氣污染物排放量、濃度、排放強度
│   └── historical_fuels.json       # 歷年各電廠與機組燃料使用量（預留發電量欄位）
├── scripts/
│   ├── validate_db.py              # 驗證環評與歷年雙主檔 Schema、外鍵及加總規則
│   ├── import_history.py           # 歷年排放／燃料 Excel 萃取（NOx 採未乘 0.69 版本，並與發電處總表交叉核對）
│   ├── render_db_ui.py             # 環評總覽與歷年查詢介面渲染模組
│   ├── render_transitions_ui.py    # 台中 C07 機組運轉配置與長條／折線推估圖模組
│   ├── build_site.py               # 總建置腳本（驗證資料 → 產出 index.html 與各廠子頁）
│   ├── verify_eia_sources.py       # 核對 15 組 PDF／Markdown 頁數、連續頁碼與 SHA-256
│   └── audit_pdf_quality.py        # 統計原生文字頁與 OCR 候選頁
├── tests/                          # 自動化測試（Schema、UI、五廠／六廠結構、來源鏈、可重現建置）
├── docs/superpowers/               # 設計規格與實作計畫文件
├── index.html                      # 建置產物（請勿手動修改）
├── hsingta/index.html              # 興達一期獨立頁（建置產物）
├── hsingta2/index.html             # 興達二期獨立頁（建置產物）
└── tunghsiao/index.html            # 通霄二期獨立頁（建置產物）
```

---

## 五、資料治理與驗證原則

> [!NOTE]
> 所有網頁產物（`index.html`、`hsingta/`、`hsingta2/`、`tunghsiao/`）均由腳本自動產生，請勿直接手工編輯產物檔。

- **數值性質嚴格區分**：「環評承諾」、「總量管制線」、「採購保證值」、「送審擬採」、「文件推估」與「操作許可證數值」均以欄位與色標區隔，絕不混稱。
- **缺值不可填零**：原文件未列（`not_listed`）、不適用（`not_applicable`）或資料缺漏（`missing`）時，`value_numeric` 必須為 `null`，保留原文「—／-」呈現，避免誤判為 `0`。
- **來源可追溯**：PDF 與逐頁 Markdown 成對保存，保留來源網址、檔名、總頁數、SHA-256 與連續 `<!-- PDF_PAGE: N -->` 頁碼標記。
- **視覺一致性**：全站不使用 CSS 漸層，數值一律採等寬數字（`tabular-nums`），無外部 CDN 依賴，且不提供資料匯出功能。

---

## 六、常用指令（建置、驗證與本機預覽）

```bash
# 1. 驗證環評與歷年資料 JSON 結構、外鍵與加總規則
python3 scripts/validate_db.py

# 1-1. 匯入歷年資料（排放年報表、用煤量、天然氣用量 Excel 置於同一資料夾；會覆寫 data/history_catalog.json 與 historical_*.json）
python3 scripts/import_history.py --source-dir <歷年 Excel 資料夾> --report 歷年萃取報告.md

# 2. 重建自包含 index.html 與各廠獨立頁
python3 scripts/build_site.py

# 3. 核對 15 組 PDF／Markdown 來源鏈與文字品質
python3 scripts/verify_eia_sources.py
python3 scripts/audit_pdf_quality.py

# 4. 執行全套自動化測試
python3 -m unittest discover -s tests -v

# 5. 本機預覽（或直接雙擊 index.html 離線開啟）
python3 -m http.server 8000

# 6. 本機手動部署至 Cloudflare Workers（正式網址：https://tpc.xiehnet.com）
python3 scripts/stage_cf_dist.py && npx wrangler deploy
```

> [!TIP]
> **Cloudflare Workers Builds 自動部署設定**（Cloudflare 後台 → `Workers & Pages` → `tpc-eia` → `Settings` → `Build` 連接 `jack926509/TPC-EIA` 的 `main` 分支）：
> - **Build command**：`python3 scripts/stage_cf_dist.py`（自動驗證 `data/*.json` 並僅複製 4 份白名單 HTML 至 `.cf-dist/`，不暴露 `.env*`、`data/`、`scripts/` 或 `tests/`）
> - **Deploy command**：`npx wrangler deploy`（讀取 `wrangler.jsonc`，自動部署至 **`https://tpc.xiehnet.com`**）

<details>
<summary>環境安裝與 PDF 轉檔備註（點此展開）</summary>

```bash
cd /Users/xieh/Desktop/台電公司/環評/TPC-EIA
python3 -m pip install -r requirements.txt
```

- 僅執行資料驗證與網站建置時，**不會**重新進行 OCR。
- 若需重新將 PDF 轉為逐頁 Markdown，請安裝 Poppler（`pdftoppm`）與 Tesseract（含 `chi_tra`、`eng` 語言包）。
- `audit_pdf_quality.py` 標記之 OCR 候選頁係依字元數與異常字元比例推定，供人工視覺抽查確認；章名頁、地圖與流程圖經人工確認清晰即為正常。

</details>

---

## 七、外部同步界線

- 本專案後續轉為私人儲存庫，產出之 HTML 僅供授權知情者使用。
- 執行 Google Drive 上傳或 `git push` 前，均須確認目的路徑、檔案清單及不覆蓋／不變更共用權限原則；更新公開或私人靜態頁後須完成桌面與手機瀏覽器驗收。
