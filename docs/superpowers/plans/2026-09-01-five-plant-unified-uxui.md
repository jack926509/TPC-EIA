# Five-Plant Unified UX/UI Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 將台中、協和、大林、興達、通霄五廠整合網站改為共用同一套環評技術資料 UI，僅保留各廠主題色差異。

**Architecture:** 保留 `各廠摘要 HTML → ../_build_eia.py → index.html` 的既有資料流，由本機產生器加入共用頁首、工具列及樣式覆寫。產生後的 `index.html` 與測試納入 Git；各廠來源 HTML、環評數值與 PDF 頁碼不修改。

**Tech Stack:** Python 3 標準函式庫、靜態 HTML、CSS、原生 JavaScript、`unittest`、Codex Browser。

**Spec:** `docs/superpowers/specs/2026-09-01-five-plant-unified-uxui-design.md`

## Global Constraints

- 五廠只以主題色區分，資訊層級、元件、間距、表格、提示框、側欄及行動版操作一致。
- 不重排各廠環評章節，不修改任何環評限制、來源頁碼或數值性質。
- 不使用漸層、光暈或新增裝飾性動畫。
- 互動回饋最長 180ms，行動版操作目標至少 44px。
- 880px 以下使用抽屜目錄與單列橫向捲動電廠切換。
- 1280px、768px、390px 均不得有整頁水平溢位。
- `_build_eia.py` 位於 Git 專案上一層，必須修改產生器後重建，不得只手改 `index.html`。
- 不修改 Google Drive、PDF、Markdown，不 push、不部署。

---

### Task 1: 建立統一介面的回歸測試

**Files:**
- Create: `tests/test_unified_uxui.py`
- Modify: `tests/test_five_plant_site.py`

**Interfaces:**
- Consumes: 目前產生後的 `index.html`。
- Produces: `panel_html(slug: str) -> str` 測試輔助函式，以及五廠頁首、共用樣式、行動導覽與資料保留契約。

- [ ] **Step 1: 新增五廠共用頁首的失敗測試**

```python
from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]
INDEX = (ROOT / "index.html").read_text(encoding="utf-8")
PLANTS = ("taichung", "hsiehho", "dalin", "hsingta", "tunghsiao")


def panel_html(slug: str) -> str:
    match = re.search(
        rf'<section class="plant-panel" id="plant-{slug}".*?>(.*?)'
        rf'(?=<section class="plant-panel"|</main>)',
        INDEX,
        re.S,
    )
    if not match:
        raise AssertionError(f"找不到 {slug} 面板")
    return match.group(1)


class UnifiedUxUiTests(unittest.TestCase):
    def test_every_plant_has_one_shared_hero_and_four_stats(self):
        self.assertEqual(INDEX.count('class="plant-hero"'), 5)
        for slug in PLANTS:
            panel = panel_html(slug)
            self.assertEqual(panel.count('class="plant-hero"'), 1)
            self.assertEqual(panel.count('class="hero-stat"'), 4)
```

- [ ] **Step 2: 新增共用工具列、卡片與主題 token 測試**

```python
    def test_shared_toolbar_and_component_contract(self):
        self.assertIn('class="site-toolbar"', INDEX)
        self.assertIn('.plant-hero{', INDEX)
        self.assertIn('.hero-stats{', INDEX)
        self.assertIn('.phase-panel>section', INDEX)
        self.assertIn('.plant-panel>section', INDEX)
        for slug in PLANTS:
            self.assertIn(f'body[data-theme="{slug}"]', INDEX)

    def test_visual_system_contains_no_gradients(self):
        self.assertNotIn("linear-gradient", INDEX)
        self.assertNotIn("radial-gradient", INDEX)
```

- [ ] **Step 3: 新增行動版與核心資料保留測試**

```python
    def test_mobile_tabs_are_single_row_scroll_and_touch_safe(self):
        mobile = re.search(r'@media\(max-width:880px\)\{(.*?)\n  \}', INDEX, re.S)
        self.assertIsNotNone(mobile)
        self.assertIn("overflow-x:auto", INDEX)
        self.assertRegex(INDEX, r"\.plant-tabs button\{[^}]*min-height:44px")
        self.assertIn("safe-area-inset-top", INDEX)

    def test_verified_eia_values_remain_present(self):
        for value in ("1,935.2", "872.2", "2,501", "1,735", "1,061", "1,326"):
            self.assertIn(value, INDEX)
```

- [ ] **Step 4: 將既有手機頁籤測試改成新契約**

將 `tests/test_five_plant_site.py` 的 `test_mobile_tabs_use_two_column_wrapping_grid` 改名為 `test_mobile_tabs_use_single_row_horizontal_scroll`，驗證 880px media query 內含 `display:flex`、`overflow-x:auto`、`flex-wrap:nowrap`，並移除兩欄 grid 的預期。

- [ ] **Step 5: 執行測試確認為 RED**

Run: `python3 -m unittest discover -s tests -v`

Expected: 新增測試因缺少 `.plant-hero`、`.site-toolbar` 及單列手機導覽而失敗；既有路由與通霄資料測試仍通過。

---

### Task 2: 由產生器建立五廠共用頁首

**Files:**
- Modify: `../_build_eia.py`
- Modify: `index.html`（由產生器重建）
- Test: `tests/test_unified_uxui.py`
- Test: `tests/test_five_plant_site.py`

**Interfaces:**
- Consumes: 五廠既有摘要 HTML 與 `prefix()` 後的面板內容。
- Produces: `PLANT_UI: dict[str, dict]`、`render_plant_hero(slug: str) -> str`、`strip_source_hero(html: str) -> str`。

- [ ] **Step 1: 在產生器加入已驗證的頁首 metadata**

```python
PLANT_UI = {
    "taichung": {
        "title": "台中電廠燃氣計畫",
        "subtitle": "一期、二期與機組更替整合摘要",
        "stats": (("6 部", "一、二期新建燃氣機組"), ("≤810 萬瓩", "兩期合計裝置容量"),
                  ("5 ppm", "NOx 小時排放濃度"), ("4 ppm", "二期 NOx 年平均目標")),
    },
    "hsiehho": {
        "title": "協和發電廠更新改建計畫",
        "subtitle": "燃氣機組更新改建環評摘要",
        "stats": (("2 部", "新建燃氣複循環機組"), ("≤260 萬瓩", "總裝置容量"),
                  ("5 ppm", "NOx 小時排放濃度"), ("14.5 公頃", "最終填海面積")),
    },
    "dalin": {
        "title": "大林發電廠燃氣機組更新改建計畫",
        "subtitle": "營運期間環境限制摘要",
        "stats": (("2 部", "新建燃氣複循環機組"), ("≤140 萬瓩", "總裝置容量"),
                  ("5 ppm", "NOx 小時排放濃度"), ("140.5 CMS", "全廠溫排水量")),
    },
    "hsingta": {
        "title": "興達電廠燃氣機組更新改建計畫",
        "subtitle": "環評限制與逐年排放摘要",
        "stats": (("3 部", "新建燃氣複循環機組"), ("≤390 萬瓩", "總裝置容量"),
                  ("5 ppm", "NOx 小時排放濃度"), ("1,735 公噸／年", "NOx 承諾排放量")),
    },
    "tunghsiao": {
        "title": "通霄電廠第二期更新改建計畫",
        "subtitle": "環評限制與文件推估摘要",
        "stats": (("5 部", "新建燃氣複循環機組"), ("≤330 萬瓩", "總裝置容量"),
                  ("5 ppm", "NOx 小時排放濃度"), ("4 ppm", "NOx 年平均目標")),
    },
}
```

- [ ] **Step 2: 加入共同頁首產生函式**

```python
def render_plant_hero(slug):
    item = PLANT_UI[slug]
    stats = "".join(
        f'<div class="hero-stat"><div class="value">{value}</div><div class="label">{label}</div></div>'
        for value, label in item["stats"]
    )
    return f'''<header class="plant-hero">
      <div class="hero-kicker">環境影響評估重點摘要</div>
      <h1>{item["title"]}</h1>
      <p class="hero-subtitle">{item["subtitle"]}</p>
      <p class="hero-disclaimer"><b>資料提醒：</b>數值取自環評文件，正式引用請依各列 PDF 頁碼回查原文。</p>
      <div class="hero-stats">{stats}</div>
    </header>'''
```

- [ ] **Step 3: 移除來源頁首但保留專案特有提醒**

```python
def strip_source_hero(html):
    match = re.search(r'<header class="hero">.*?</header>', html, re.S)
    if not match:
        return html
    disc = re.search(r'<div class="disc".*?</div>', match.group(0), re.S)
    preserved = disc.group(0) if disc else ""
    return html[:match.start()] + preserved + html[match.end():]
```

在台中三個 phase、協和與大林內容完成 `prefix()` 後呼叫 `strip_source_hero()`；興達與通霄原本沒有來源頁首，不需移除。

- [ ] **Step 4: 將共同頁首加入五個 plant panel**

台中將 `{render_plant_hero("taichung")}` 放在 `.phase-tabs` 前；其餘四廠放在面板內容前。每個面板只能有一個 `.plant-hero`。

- [ ] **Step 5: 重建並確認頁首測試轉為 GREEN**

Run: `TPC_EIA_OUT_DIR="$PWD" python3 ../_build_eia.py`

Run: `python3 -m unittest tests.test_unified_uxui.UnifiedUxUiTests.test_every_plant_has_one_shared_hero_and_four_stats -v`

Expected: PASS。

- [ ] **Step 6: 提交共同頁首與測試**

```bash
git add index.html tests/test_unified_uxui.py tests/test_five_plant_site.py
git commit -m "feat: 統一五廠環評資訊頁首"
```

---

### Task 3: 統一工具列、章節元件與行動版

**Files:**
- Modify: `../_build_eia.py`
- Modify: `index.html`（由產生器重建）
- Test: `tests/test_unified_uxui.py`
- Test: `tests/test_five_plant_site.py`

**Interfaces:**
- Consumes: Task 2 的 `.plant-hero`、`.hero-stats`、`.hero-stat` 與既有 `data-theme`。
- Produces: `.site-toolbar`、共用 design tokens、章節卡片規則及 880px 單列手機導覽。

- [ ] **Step 1: 將目錄按鈕與五廠頁籤包進工具列**

將 `BODY` 改為：

```html
<div class="site-toolbar">
  <button id="navToggle" class="ctrl-btn" aria-expanded="false" aria-controls="sidebarNav">☰ 目錄</button>
  <div class="plant-tabs" role="tablist" aria-label="電廠選擇">…五個既有按鈕…</div>
</div>
```

桌面隱藏 `#navToggle`；手機顯示為工具列內的靜態按鈕，不再固定覆蓋內容。

- [ ] **Step 2: 在 `MERGE_CSS` 加入共用視覺 token 與頁首元件**

```css
:root{
  --page:#f4f5f2;--panel:#fff;--ink:#1f2933;--ink-soft:#5c6874;
  --line:#dfe3df;--rule:#cbd3d2;--steel:#385269;
  --radius-lg:18px;--radius-md:12px;--shadow:0 8px 24px rgba(31,41,51,.07);
  --z-float:20;--z-toolbar:30;--z-overlay:40;--z-drawer:50;--z-progress:60;--z-skip:70;
}
.site-toolbar{position:sticky;top:0;z-index:var(--z-toolbar);background:rgba(244,245,242,.98);border-bottom:1px solid var(--line)}
.plant-hero{margin:0 0 24px;padding:28px 30px;background:var(--panel);border:1px solid var(--line);border-top:4px solid var(--gas);border-radius:var(--radius-lg);box-shadow:var(--shadow)}
.hero-kicker{font-size:12px;font-weight:800;color:var(--gas)}
.plant-hero h1{margin:6px 0 4px;font-size:clamp(28px,3vw,38px);line-height:1.28;text-wrap:balance}
.hero-subtitle,.hero-disclaimer{color:var(--ink-soft);text-wrap:pretty}
.plant-panel p,.plant-panel li{text-wrap:pretty}
.hero-stats{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px;margin-top:20px}
.hero-stat{min-width:0;padding:14px;background:var(--gas-soft);border:1px solid color-mix(in srgb,var(--gas) 20%,var(--line));border-radius:var(--radius-md)}
.hero-stat .value{font-size:22px;font-weight:800;color:var(--gas-dark);font-variant-numeric:tabular-nums}
.hero-stat .label{margin-top:4px;font-size:12px;color:var(--ink-soft)}
```

- [ ] **Step 3: 統一章節卡片、KPI、表格、來源與提示框**

加入直接子層選擇器，避免誤套到巢狀語意區塊：

```css
.phase-panel>section,.plant-panel>section{margin:0 0 20px;padding:28px 30px;background:var(--panel);border:1px solid var(--line);border-radius:var(--radius-lg);box-shadow:var(--shadow)}
.phase-panel>section h2,.plant-panel>section h2{padding-bottom:12px;border-bottom:1px solid var(--line)}
.kpi{border-radius:var(--radius-md);box-shadow:none}.kpi .v{font-variant-numeric:tabular-nums}
.tbl-scroll{max-width:100%;border:1px solid var(--line);border-radius:var(--radius-md)}
.tbl-scroll table{margin:0;border:0;border-radius:0}.src code,.plant-panel code{overflow-wrap:anywhere;word-break:break-word}
```

表頭保留全站共用深鋼藍；一般 `.note` 使用 `--gas-soft`，`.note.warn`／`.note.flame` 保留橙色，`.note.coral` 保留珊瑚色。

- [ ] **Step 4: 移除漸層並將既有動態縮短至 180ms**

在產生器處理 `head` 時精確取代：

```python
head = head.replace("background:linear-gradient(90deg,var(--steel),#5a7d97)", "background:var(--steel)")
head = head.replace("background:linear-gradient(90deg,var(--gas),var(--flame))", "background:var(--gas)")
head = head.replace("background:linear-gradient(90deg,var(--flame),#d98a5e)", "background:var(--flame)")
head = head.replace("animation:panelIn .22s", "animation:panelIn .18s")
head = head.replace("transition:transform .25s ease", "transition:transform .18s ease")
head = head.replace("transition:.2s", "transition:.18s")
```

Task 3 新增的 plant panel 進場若保留，必須為 `animation:plantIn .18s ease-out both`，並在 `prefers-reduced-motion` 關閉。

- [ ] **Step 5: 實作手機單列導覽及安全區域**

```css
.plant-tabs button{min-height:44px}
@media(max-width:880px){
  .site-toolbar{display:flex;align-items:center;gap:8px;padding:calc(8px + env(safe-area-inset-top)) 10px 8px}
  .site-toolbar #navToggle{display:inline-flex;position:static;flex:0 0 auto;min-height:44px;z-index:auto}
  .plant-tabs{display:flex;flex-wrap:nowrap;overflow-x:auto;scrollbar-width:thin;padding:0;margin:0;gap:6px}
  .plant-tabs button{flex:0 0 auto;min-width:104px;min-height:44px}
  .hero-stats{grid-template-columns:repeat(2,minmax(0,1fr))}
  .phase-panel>section,.plant-panel>section,.plant-hero{padding:20px 18px}
  aside{height:100dvh;z-index:var(--z-drawer)}
  body.nav-open::after{z-index:var(--z-overlay)}
}
@media(max-width:460px){.hero-stats{grid-template-columns:1fr}}
```

- [ ] **Step 6: 重建並執行完整測試**

Run: `TPC_EIA_OUT_DIR="$PWD" python3 ../_build_eia.py`

Run: `python3 -m unittest discover -s tests -v`

Expected: 全部 PASS，`index.html` 不含 `linear-gradient` 或 `radial-gradient`。

- [ ] **Step 7: 提交共用設計系統**

```bash
git add index.html tests/test_unified_uxui.py tests/test_five_plant_site.py
git commit -m "feat: 統一五廠環評 UXUI 設計"
```

---

### Task 4: 重建一致性與實際瀏覽器驗收

**Files:**
- Verify: `../_build_eia.py`
- Verify: `index.html`
- Verify: `tests/test_unified_uxui.py`
- Verify: `tests/test_five_plant_site.py`

**Interfaces:**
- Consumes: Task 3 的完整產生器及整合頁。
- Produces: 可重現建置雜湊、桌面／平板／手機驗收證據與乾淨 Git 狀態。

- [ ] **Step 1: 驗證產生器可重現輸出**

先記錄 `openssl dgst -sha256 index.html`，執行 `TPC_EIA_OUT_DIR="$PWD" python3 ../_build_eia.py`，再記錄一次；兩次 SHA-256 必須完全相同。

- [ ] **Step 2: 執行完成前檢查**

Run: `python3 -m unittest discover -s tests -v`

Run: `git diff --check`

Run: `rg -n '(AIza[0-9A-Za-z_-]{20,}|sk-[0-9A-Za-z_-]{16,}|ghp_[0-9A-Za-z]{20,}|BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY|API[_-]?KEY[[:space:]]*=|TOKEN[[:space:]]*=)' index.html tests`

Expected: 測試 0 失敗、diff 無空白錯誤、敏感資訊掃描無結果。

- [ ] **Step 3: 桌面版 1280px 驗收**

以本機 HTTP server 開啟 `index.html`，逐一點擊五廠頁籤並確認：

- 每個面板只有一個共同頁首及四項摘要。
- 每個頁籤的 `aria-selected`、面板 `hidden` 與 hash 路由一致。
- 共用頁首、章節卡片、KPI、表格及提示框尺寸一致。
- 各廠主題色不同，警告色不隨主題變化。
- `document.body.scrollWidth === window.innerWidth`，瀏覽器錯誤為 0。

- [ ] **Step 4: 平板 768px 與手機 390px 驗收**

使用可確認的 `{width, height}` viewport 設定並讀回 `innerWidth`／`innerHeight`。確認：

- 電廠切換維持單列，容器可橫向捲動。
- 所有電廠按鈕高度至少 44px。
- 手機目錄可開啟、關閉，ARIA 狀態正確。
- KPI 為兩欄或一欄，表格只在自己的容器內橫向捲動。
- 頁面無水平溢位，工具列不遮住標題。

- [ ] **Step 5: 確認提交與本機分支狀態**

Run: `git status --short --branch`

Run: `git log --oneline -4`

Expected: 工作目錄乾淨；功能分支包含規格及兩個原子實作提交。依使用者要求完成本機工作，但不 push、不部署。
