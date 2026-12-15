# 台電公司環保與發電業務資料庫（HTML 查詢版）設計規格

- 建立日期：2026-12-15
- 專案基準：`TPC-EIA`（後續轉為私人儲存庫，產出之 HTML 僅供授權知情者查找）
- 適用範圍：既有 6 項電廠環評計畫結構化入庫，並預留歷年各電廠／機組污染物排放與燃料量持續擴充架構

---

## 一、目標與定位

將現有以靜態 HTML 摘要為主的 `TPC-EIA` 專案，升級為**個人查詢專用的自包含互動式 HTML 資料庫**：

1. **單檔即開即查**：建置時將驗證後的結構化資料內嵌至 `index.html`，無需架設後端伺服器，也無需外部 CDN 套件；本機雙擊開啟（`file://`）或透過私人靜態託管皆可離線運作。
2. **嚴格可追溯與口徑隔離**：延續既有 `TPC-EIA` 紀律，每一筆數值皆須綁定來源文件、頁碼或表號，以及明確的數值性質（環評承諾、總量管制線、文件推估、採購保證值、操作許可、歷史實績），絕不混用。
3. **可持續餵入資料**：採「維度字典 + 長表數據」結構，後續陸續新增電廠、機組、污染物、燃料、年度或月度實績時，僅需更新 `data/*.json` 並重跑建置腳本，無須更動前端查詢程式碼。
4. **聚焦查找、不做匯出**：依使用者需求，介面專注於快速搜尋、多條件篩選、跨廠橫向比對與趨勢視覺化，不實作 CSV／Excel／PDF 匯出功能。

---

## 二、範圍與分期

### 第一期（本次實作）

1. 建立 `TPC-EIA/data/` 結構化資料層與自動化驗證腳本 `scripts/validate_db.py`。
2. 從 `/Users/xieh/Desktop/台電公司/環評` 現有 6 個資料夾（台中一期、台中二期、協和、大林、興達一期、興達二期、通霄二期）擷取經核對的結構化指標入庫，涵蓋：
   - 燃料需求與設計假設（天然氣小時／年需求量、密度、熱值、容量因數）
   - 傳統空氣污染物（PM／TSP、SOx、NOx 濃度限值、年排放量承諾／推估、總量管制線與警戒門檻）
   - 特殊與健康風險相關污染物（氨氣／溢氨 `NH3`、甲醛 `HCHO` 等，明確區分環說書載明、採購合約廠商保證值、擬採上限或文件未列）
   - 溫室氣體（CO₂e 推估與係數口徑）、用水與溫排水關鍵指標
3. 擴充 `TPC-EIA/index.html` 為 4 大主工作區，同時完整保留既有 5 廠環評詳細摘要並補納**興達二期**（共 6 廠／計畫），另補建 `hsingta2/index.html` 獨立頁。
4. 完成歷年排放與歷年燃料兩大工作區的圖表與明細表介面（含空狀態與資料載入即自動渲染機制），準備承接後續餵入的歷年各電廠與機組數據。

### 後續擴充（日常餵資料）

使用者陸續提供歷年各電廠／機組之排放量、濃度、排放強度、燃料量檔案後，依標準作業流程解析驗證寫入 `data/historical_emissions.json`、`data/historical_fuels.json` 與 `data/catalog.json`，重跑建置與測試即可同步更新 `index.html`。

---

## 三、整體架構與資料流

```text
/Users/xieh/Desktop/台電公司/環評/
├── 台中燃氣計劃 / 協和 / 大林 / 興達 / 興達二期 / 通霄   ← 原始 PDF、逐頁 MD、各廠摘要 HTML
└── TPC-EIA/
    ├── data/
    │   ├── catalog.json                ← 電廠、機組、污染物(含別名)、燃料、來源字典
    │   ├── eia_records.json            ← 6 廠環評結構化指標（燃料、空污、甲醛、氨氣、水資源、GHG）
    │   ├── historical_emissions.json   ← 歷年各電廠／機組污染物排放量、濃度、排放強度
    │   └── historical_fuels.json       ← 歷年各電廠／機組燃料用量（預留發電量欄位）
    ├── scripts/
    │   ├── validate_db.py              ← 資料表 Schema、外鍵參照與口徑防呆檢查
    │   ├── render_db_ui.py             ← 資料庫 3 大工作區 HTML/CSS/JS 與內嵌資料渲染器
    │   ├── build_site.py               ← 總建置腳本（驗證 data → 組裝 4 大工作區 + 6 廠摘要）
    │   ├── verify_eia_sources.py       ← PDF／Markdown 頁碼與 SHA-256 來源鏈驗證
    │   └── audit_pdf_quality.py        ← PDF 原生文字品質稽核
    ├── tests/
    │   ├── test_database_schema.py     ← 新增：驗證 JSON 結構、參照完整性與數值性質規則
    │   ├── test_database_ui.py         ← 新增：驗證內嵌資料、4 工作區綁定、興達二期與無漸層/無匯出規範
    │   └── （既有 5 支測試腳本同步擴充支援 6 廠）
    ├── index.html                      ← 建置產物（自包含主入口）
    ├── hsingta/index.html              ← 建置產物（興達一期獨立頁）
    ├── hsingta2/index.html             ← 建置產物（興達二期獨立頁）
    └── tunghsiao/index.html            ← 建置產物（通霄獨立頁）
```

### 模組邊界

- `scripts/validate_db.py`：純讀取與驗證 `data/*.json`，不碰 HTML，回傳結構化錯誤清單；可獨立 CLI 執行，並由 `build_site.py` 在建置前強制呼叫，驗證未通過即中止建置。
- `scripts/render_db_ui.py`：僅接收驗證通過後的資料物件，輸出資料庫工作區的 CSS、DOM 骨架、內嵌 JSON（轉義 `</script>` 避免腳本注入截斷）與純原生 JS 互動邏輯。
- `scripts/build_site.py`：協調驗證、組裝 6 廠摘要 HTML 與資料庫工作區，確保連續兩次建置產出逐位元一致（deterministic build）。

---

## 四、資料模型規格（`TPC-EIA/data/`）

### 4.1 `catalog.json`（維度主檔與別名字典）

```json
{
  "schema_version": "1.0",
  "plants": [
    {
      "id": "taichung",
      "name": "台中發電廠",
      "short_name": "台中",
      "region": "中部",
      "theme_color": "#0f7a6e",
      "eia_tab_slug": "taichung"
    }
  ],
  "projects": [
    {
      "id": "taichung-p1",
      "plant_id": "taichung",
      "name": "台中一期",
      "full_name": "台中發電廠新建燃氣機組計畫（一期）",
      "eia_tab_slug": "taichung",
      "review_status": "approved"
    },
    {
      "id": "taichung-p2",
      "plant_id": "taichung",
      "name": "台中二期",
      "full_name": "台中電廠第二期新建燃氣機組計畫",
      "eia_tab_slug": "taichung",
      "review_status": "approved"
    }
  ],
  "units": [
    {
      "id": "taichung-p2-ccgt",
      "plant_id": "taichung",
      "phase": "二期",
      "name": "二期新建燃氣 #3～#6",
      "scope_level": "phase",
      "fuel_type": "lng",
      "capacity_mw": 5500,
      "status": "planned"
    }
  ],
  "pollutants": [
    {
      "id": "nh3",
      "name": "氨氣（溢氨）",
      "formula": "NH₃",
      "group": "air_special",
      "aliases": ["氨", "氨氣", "溢氨", "逸散氨", "NH3", "Ammonia", "Ammonia slip"]
    },
    {
      "id": "hcho",
      "name": "甲醛",
      "formula": "HCHO",
      "group": "air_special",
      "aliases": ["甲醛", "Formaldehyde", "HCHO"]
    }
  ],
  "fuels": [
    {
      "id": "lng",
      "name": "天然氣（LNG）",
      "aliases": ["天然氣", "LNG", "燃氣", "液化天然氣"]
    },
    {
      "id": "coal",
      "name": "燃煤",
      "aliases": ["煤", "燃煤", "煤炭", "用煤"]
    }
  ],
  "sources": [
    {
      "id": "tc2-c07",
      "plant_id": "taichung",
      "title": "台中電廠第二期新建燃氣機組計畫環說書 第七章",
      "doc_type": "eia_chapter",
      "file_name": "台中二期_C07.pdf",
      "sha256": "c5a77af77d98b2b76797f9ba47f6dbd2dc1eaab884945fc4fddbabb84a153b70",
      "url": ""
    }
  ]
}
```

### 4.2 `eia_records.json`（環評結構化指標表）

每筆資料代表一項可獨立追溯的環評指標：

| 欄位 | 型別 | 必填 | 說明與規則 |
|---|---|---|---|
| `id` | string | 是 | 全站唯一鍵（如 `tc2-hcho-conc-hr`） |
| `plant_id` | string | 是 | 必須存在於 `catalog.plants` |
| `project_id` | string | 是 | 必須存在於 `catalog.projects`（供跨廠 7 案矩陣對齊，區分一期／二期） |
| `unit_id` | string | 是 | 對應 `catalog.units` 或 `ALL`（全廠） |
| `scope_level` | enum | 是 | `plant` / `phase` / `unit_group` / `unit` |
| `category` | enum | 是 | `fuel`（燃料）/ `air_criteria`（傳統空污）/ `air_special`（甲醛・氨氣等特殊空污）/ `ghg`（溫室氣體）/ `cap_control`（總量與警戒）/ `water`（用水與溫排水） |
| `item_id` | string | 是 | 對應 `pollutants`、`fuels` 或標準環境指標代碼（如 `water_intake`, `thermal_discharge`, `capacity`） |
| `item_label` | string | 是 | 中文顯示名稱（如 `甲醛小時排放濃度上限`） |
| `metric` | enum | 是 | `concentration` / `annual_emission` / `emission_rate` / `emission_intensity` / `fuel_consumption` / `fuel_rate` / `cap_limit` / `water_volume` / `temperature` / `other` |
| `value_numeric` | number \| null | 是 | 純數值（利於比較與繪圖參考線）；無單一確值時為 `null` |
| `value_display` | string | 是 | 頁面呈現文字（如 `0.091 ppm`、`≤ 2 ppm`、`2.56～2.84°C`、`文件未列`） |
| `unit` | string | 是 | 原始單位（如 `ppm`、`公噸/年`、`m³/年`、`公噸/小時`、`g/s`、`mg/Nm³`） |
| `value_status` | enum | 是 | `exact` / `approx` / `range` / `lt_dl` / `not_listed` / `not_applicable`；**嚴禁將 `not_listed` 或 `not_applicable` 填入 `value_numeric = 0`** |
| `value_nature` | enum | 是 | `eia_commitment`（環評承諾）/ `cap_limit`（總量管制線）/ `eia_estimate`（文件推估）/ `contract_guarantee`（採購合約保證值）/ `proposed_limit`（送審擬採上限）/ `permit_limit`（操作許可）/ `alert_trigger`（警戒條件）/ `design_assumption`（計算假設） |
| `conditions` | string | 否 | 適用條件（如 `乾基、15% O₂、負載 >70%、小時值`） |
| `source_id` | string | 是 | 必須存在於 `catalog.sources` |
| `source_ref` | string | 是 | 具體頁碼或圖表編號（如 `第七章 PDF 第 16 頁`）；若 `value_status` 為 `not_listed`，填寫已檢索範圍（如 `已檢索第 5、7 章全文未列`） |
| `review_status` | enum | 是 | `approved`（已核定／既有環說書）或 `under_review`（審查中，如興達二期） |
| `notes` | string | 否 | 判讀注意事項 |

### 4.3 `historical_emissions.json`（歷年污染物實績表）

專供實際運轉監測／申報歷史資料使用；**環評書中的未來年份推估序列不可寫入本表**，維持「實際歷史」與「環評推估」嚴格分離。

| 欄位 | 型別 | 必填 | 說明與規則 |
|---|---|---|---|
| `id` | string | 是 | 唯一鍵（如 `em-2024-taichung-all-nox-ton`） |
| `year_ad` | integer | 是 | 西元年（如 `2024`），前端自動並列顯示民國年（`113 年`） |
| `period_type` | enum | 是 | `year` / `quarter` / `month` |
| `period_value` | integer \| null | 否 | `period_type=year` 時為 `null`；月為 `1..12`、季為 `1..4` |
| `plant_id` | string | 是 | 必須存在於 `catalog.plants` |
| `unit_id` | string | 是 | `ALL`（全廠）或 `catalog.units` 中之機組／機組群 ID |
| `scope_level` | enum | 是 | `plant` / `unit_group` / `unit` |
| `pollutant_id` | string | 是 | 必須存在於 `catalog.pollutants` |
| `metric` | enum | 是 | `emission_ton`（排放量）/ `concentration`（濃度）/ `intensity`（排放強度） |
| `value_numeric` | number \| null | 是 | 數值；缺值或未偵測為 `null` |
| `value_display` | string | 是 | 呈現文字（如 `4,450`、`ND`、`—`） |
| `unit` | string | 是 | 原始單位（如 `公噸/年`、`ppm`、`mg/Nm³`、`g/kWh`） |
| `value_status` | enum | 是 | `exact` / `approx` / `lt_dl` / `missing` / `not_applicable` |
| `basis` | enum | 是 | `cems` / `stack_test` / `fee_declaration` / `sustainability_report` / `eia_baseline` / `internal_report` |
| `conditions` | string | 否 | 含氧率或統計條件（如 `乾基 15% O₂ 年平均`） |
| `source_id` | string | 是 | 必須存在於 `catalog.sources` |
| `source_ref` | string | 否 | 報表頁碼、工作表名或說明 |
| `notes` | string | 否 | 備註 |

### 4.4 `historical_fuels.json`（歷年燃料量表）

| 欄位 | 型別 | 必填 | 說明與規則 |
|---|---|---|---|
| `id` | string | 是 | 唯一鍵（如 `fuel-2024-taichung-coal-ton`） |
| `year_ad` | integer | 是 | 西元年 |
| `period_type` | enum | 是 | `year` / `quarter` / `month` |
| `period_value` | integer \| null | 否 | 年為 `null`，月 `1..12`，季 `1..4` |
| `plant_id` | string | 是 | 必須存在於 `catalog.plants` |
| `unit_id` | string | 是 | `ALL`（全廠）或機組／機組群 ID |
| `scope_level` | enum | 是 | `plant` / `unit_group` / `unit` |
| `fuel_id` | string | 是 | 必須存在於 `catalog.fuels` |
| `value_numeric` | number \| null | 是 | 數值 |
| `value_display` | string | 是 | 呈現文字 |
| `unit` | string | 是 | 保留原始單位（如 `萬公噸`、`公噸`、`千立方公尺`、`公秉`、`GJ`） |
| `value_status` | enum | 是 | `exact` / `approx` / `missing` / `not_applicable` |
| `generation_mwh` | number \| null | 否 | 選填：同期發電量（MWh），供後續連動檢視排放強度 |
| `capacity_factor_pct` | number \| null | 否 | 選填：同期容量因數（%） |
| `basis` | enum | 是 | `sustainability_report` / `energy_admin` / `internal_report` / `eia_baseline` |
| `source_id` | string | 是 | 必須存在於 `catalog.sources` |
| `source_ref` | string | 否 | 報表頁碼或工作表名 |
| `notes` | string | 否 | 備註 |

---

## 五、HTML 介面與互動設計

### 5.1 視覺原則（延續既有規範）

- 沿用 `TPC-EIA`「技術資料儀表板」美學：中性灰白背景（`#f4f6f7`）、白底卡片、清楚的繁體中文排版、**全面禁止 CSS 漸層（`linear-gradient` / `radial-gradient`）**、數值採等寬數字（`tabular-nums`）。
- 資料庫 3 大工作區使用深鋼藍（`#2f4858`）為主色；「環評摘要」工作區維持各廠主題色，並為**興達二期**指定赤陶棕主題（`--gas: #9b5426`、`--gas-dark: #733c18`、`--gas-soft: #f9ede6`），與興達一期赭金（`#80691c`）明確區分。
- 響應式與無障礙：1280px、768px、390px 均不得出現整頁水平溢位；按鈕至少 44px 高；表格皆置於 `.tbl-scroll` 內獨立橫向捲動；保留鍵盤方向鍵切換與 `prefers-reduced-motion` 支援。

### 5.2 頂部導覽與路由

固定頂部工具列 `.site-toolbar` 包含主工作區切換列：

| 主工作區 | Hash 路由 | 說明 |
|---|---|---|
| **全站快查** | `#db`（預設首頁） | 跨廠搜尋、多條件篩選、跨廠比較矩陣 |
| **歷年排放** | `#emissions` | 電廠／機組歷年排放量、濃度、排放強度趨勢與明細 |
| **歷年燃料** | `#fuels` | 電廠／機組歷年各類燃料耗用量趨勢與環評對照 |
| **環評摘要** | `#eia`（及各廠路由） | 6 廠詳細環評摘要，顯示第二列電廠頁籤與左側章節目錄 |

**向下相容路由規則**：
- 直接訪問 `#taichung`、`#taichung/p1`、`#taichung/p2`、`#taichung/p3`、`#hsiehho`、`#dalin`、`#hsingta`、`#tunghsiao`、`#hsingta2` 時，自動切換至「環評摘要」工作區並定位對應電廠與章節。
- 切換至 `#db`、`#emissions`、`#fuels` 時，隱藏左側電廠目錄並讓主內容使用完整內容寬度（最大 1,440px），提升篩選表與趨勢圖閱讀空間。

### 5.3 四大工作區功能細則

1. **全站快查 & 跨廠對照（`#db`）**
   - **即時搜尋欄**：輸入任意關鍵字或別名（如「甲醛」「溢氨」「NH3」「天然氣」「5 ppm」「興達二期」），即時比對 `item_label`、字典 `aliases`、電廠／期別名稱、條件、備註與來源，顯示命中筆數。
   - **篩選膠囊／下拉列**：電廠（全部／各廠）、主題分類（燃料／傳統空污／甲醛與氨氣等特殊空污／總量與警戒／溫室氣體／水資源）、數值性質（承諾／管制線／推估／採購保證值／擬採上限／假設）、審查狀態（已核定／審查中）。
   - **雙檢視切換**：
     - **明細表檢視**：每列顯示電廠／期別、項目、數值與單位、性質標籤（色標＋文字）、適用條件、來源頁碼。
     - **跨廠矩陣檢視**：橫軸為 7 個環評案（台中一期、台中二期、協和、大林、興達一期、興達二期、通霄二期），縱軸為核心指標（裝置容量、天然氣年需求量、NOx 小時／年均限值、NOx 年排放量、PM 年排放量、SOx 年排放量、氨氣／溢氨、甲醛、溫排水／用水），一眼完成橫向比對。
2. **歷年排放（`#emissions`）**
   - 控制列：電廠、粒度切換（全廠 / 單一機組）、污染物、指標別（排放量 / 平均濃度 / 排放強度）、年度範圍。
   - 視覺呈現：純原生 SVG 折線／長條圖（不依賴外部函式庫），若該電廠在 `eia_records.json` 存在對應的承諾上限或總量管制線，自動於圖表上繪製虛線水平參考線與數值標註；下方並列逐年明細表（同時顯示西元年／民國年與統計口徑）。
   - 空狀態：尚無符合條件之歷年實績時，顯示清楚的提示訊息與可匯入資料粒度說明，不呈現空白破圖。
3. **歷年燃料量（`#fuels`）**
   - 控制列：電廠、粒度切換（全廠 / 單一機組）、燃料別（全部 / 燃煤 / 天然氣 / 重油 / 輕油…）。
   - 視覺呈現：純原生 SVG 趨勢圖 + 年度明細表（保留原始單位，並於有發電量時並列顯示），另在上方卡片呈現該電廠環評設計燃料需求量供參照。
4. **各廠環評詳細摘要（`#eia`）**
   - 完整保留既有台中（含三期切換）、協和、大林、興達一期、通霄 5 廠摘要與所有經核對之數值及 Drive PDF 連結。
   - 新增**興達二期**分頁與獨立頁 `hsingta2/index.html`，保留「審查中」徽章與「一期與二期不可混用」提醒，不更動原始摘要數值。

---

## 六、驗證與測試策略

1. **資料層驗證（`scripts/validate_db.py` + `tests/test_database_schema.py`）**
   - 所有 JSON 通過必要欄位、型別與枚舉值檢查。
   - 所有 `plant_id`、`project_id`、`unit_id`、`pollutant_id`、`fuel_id`、`source_id` 皆存在於 `catalog.json`（`unit_id="ALL"` 除外）。
   - 防呆紅線：`value_status` 為 `not_listed`、`not_applicable`、`missing` 時，`value_numeric` 必須為 `null`（防誤填 `0`）；所有 `eia_records` 皆須具備非空 `source_ref` 與合法 `value_nature`。
   - 第一期資料涵蓋度檢查：7 個環評案皆已入庫，且包含燃料、傳統空污、氨氣與甲醛（已列者附頁碼與性質，未列者明確標註 `not_listed`）。
2. **UI 與建置測試（`tests/test_database_ui.py` + 更新既有 5 支測試）**
   - 驗證 `index.html` 內嵌 JSON 可被完整解析且與 `data/*.json` 一致。
   - 驗證 4 大工作區與 6 廠頁籤 ARIA 屬性完整、既有五廠路由與已核對關鍵數值（`1,935.2`、`872.2`、`2,501`、`1,735`、`1,061`、`1,326`）完整保留。
   - 驗證無 `linear-gradient`/`radial-gradient`、無外部 CDN `<script src="http...">`、無匯出按鈕。
   - 驗證 `scripts/build_site.py` 在暫存目錄重建後與提交產物（`index.html`、`hsingta/index.html`、`hsingta2/index.html`、`tunghsiao/index.html`）逐位元一致。
3. **瀏覽器實測驗收**
   - 於本機實測 1280×900 與 390×844 視窗：搜尋「甲醛」「溢氨」「NH3」「天然氣」、切換跨廠矩陣、切換歷年排放／燃料、切換 6 廠環評摘要與舊 hash 路由，確認零 console error 與零水平溢位。

---

## 七、非目標與操作界線

- 不實作資料匯出功能（CSV／Excel／PDF）。
- 不建立後端 API 或外部雲端資料庫連線。
- 不修改各廠原始 PDF、逐頁 Markdown 或既有摘要數值內容。
- 本設計階段不執行 `git push` 或對外發布；待使用者將 GitHub 儲存庫切換為私人後再依指示同步。
