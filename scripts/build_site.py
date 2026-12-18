# -*- coding: utf-8 -*-
"""建置台電環保業務查詢（環評資料與歷年資料獨立分流）單頁自包含 HTML。"""
import os
from pathlib import Path
import re
import sys

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from render_db_ui import DB_CSS, DB_SCRIPT, render_db_panels  # noqa: E402
from render_transitions_ui import (  # noqa: E402
    TRANSITIONS_CSS,
    TRANSITIONS_SCRIPT,
    TRANSITIONS_TOC_HTML,
    render_transitions_panel,
)
from validate_db import load_and_validate_db  # noqa: E402

BASE = os.environ.get("TPC_EIA_SOURCE_DIR", str(SCRIPT_DIR.parents[1]))
AUX_OUT_DIR = os.environ.get("TPC_EIA_AUX_OUT_DIR", BASE)
DATA_DIR = Path(os.environ.get("TPC_EIA_DATA_DIR", str(SCRIPT_DIR.parent / "data")))

TC = os.path.join(BASE, "台中燃氣計劃/台中電廠燃氣計畫_一二期環說書重點摘要.html")
HH = os.path.join(BASE, "協和/協和電廠環評_5-7-8-9章重點摘要.html")
DL = os.path.join(BASE, "大林/大林電廠環說書_5-7-8-10章重點摘要.html")
XD = os.path.join(BASE, "興達/興達電廠環評_5-7-8章重點摘要.html")
XD2 = os.path.join(BASE, "興達二期/興達電廠第二期更新改建計畫_環評及專審重點摘要.html")
TN = os.path.join(BASE, "通霄/通霄電廠環評_5-7章重點摘要.html")

XD_OUT = os.path.join(AUX_OUT_DIR, "興達/index.html")
XD2_OUT = os.path.join(AUX_OUT_DIR, "興達二期/index.html")
TN_OUT = os.path.join(AUX_OUT_DIR, "通霄/index.html")

OUT_DIR = os.environ.get("TPC_EIA_OUT_DIR", os.path.join(BASE, "TPC-EIA"))
OUT = os.path.join(OUT_DIR, "index.html")
XD_DEPLOY_OUT = os.path.join(OUT_DIR, "hsingta/index.html")
XD2_DEPLOY_OUT = os.path.join(OUT_DIR, "hsingta2/index.html")
TN_DEPLOY_OUT = os.path.join(OUT_DIR, "tunghsiao/index.html")

PLANT_UI = {
    "taichung": {
        "kicker": "環境影響評估重點摘要",
        "title": "台中電廠燃氣計畫",
        "subtitle": "一期、二期與機組更替整合摘要",
        "disclaimer": "<b>資料提醒：</b>數值取自環評文件，正式引用請依各列 PDF 頁碼回查原文。",
        "stats": (
            ("6 部", "一、二期新建燃氣機組"),
            ("2 期", "一期與二期計畫"),
            ("5 ppm", "NOx 小時排放濃度"),
            ("4 ppm", "二期 NOx 年平均目標"),
        ),
    },
    "hsiehho": {
        "kicker": "環境影響評估重點摘要",
        "title": "協和發電廠更新改建計畫",
        "subtitle": "燃氣機組更新改建環評摘要",
        "disclaimer": "<b>資料提醒：</b>數值取自環評文件，正式引用請依各列 PDF 頁碼回查原文。",
        "stats": (
            ("2 部", "新建燃氣複循環機組"),
            ("≤260 萬瓩", "總裝置容量"),
            ("5 ppm", "NOx 小時排放濃度"),
            ("14.5 公頃", "最終填海面積"),
        ),
    },
    "dalin": {
        "kicker": "環境影響評估重點摘要",
        "title": "大林發電廠燃氣機組更新改建計畫",
        "subtitle": "營運期間環境限制摘要",
        "disclaimer": "<b>資料提醒：</b>數值取自環評文件，正式引用請依各列 PDF 頁碼回查原文。",
        "stats": (
            ("2 部", "新建燃氣複循環機組"),
            ("≤140 萬瓩", "總裝置容量"),
            ("5 ppm", "NOx 小時排放濃度"),
            ("140.5 CMS", "全廠溫排水量"),
        ),
    },
    "hsingta": {
        "kicker": "環境影響評估重點摘要",
        "title": "興達電廠燃氣機組更新改建計畫",
        "subtitle": "環評限制與逐年排放摘要",
        "disclaimer": "<b>資料提醒：</b>數值取自環評文件，正式引用請依各列 PDF 頁碼回查原文。",
        "stats": (
            ("3 部", "新建燃氣複循環機組"),
            ("≤390 萬瓩", "總裝置容量"),
            ("5 ppm", "NOx 小時排放濃度"),
            ("1,735 公噸／年", "NOx 承諾排放量"),
        ),
    },
    "hsingta2": {
        "kicker": "環境影響評估及專審重點摘要 · 審查中",
        "title": "興達電廠第二期更新改建計畫",
        "subtitle": "環說書送審章節與專案小組初審資料摘要（與一期分屬不同環評案）",
        "disclaimer": "<b>審查中提醒：</b>本案尚在環評專案小組審查階段；送審文件中之規劃、對策與答覆，不等同已核定之環評結論或操作許可。",
        "stats": (
            ("2 部", "新燃氣 #4～#5 複循環機組"),
            ("≤280 萬瓩", "總裝置容量"),
            ("5.0 ppm", "NOx 小時設定限值"),
            ("998.0 公噸／年", "NOx 文件推估量"),
        ),
    },
    "tunghsiao": {
        "kicker": "環境影響評估重點摘要",
        "title": "通霄電廠第二期更新改建計畫",
        "subtitle": "環評限制與文件推估摘要",
        "disclaimer": "<b>資料提醒：</b>數值取自環評文件，正式引用請依各列 PDF 頁碼回查原文。",
        "stats": (
            ("5 部", "新建燃氣複循環機組"),
            ("≤330 萬瓩", "總裝置容量"),
            ("5 ppm", "NOx 小時排放濃度"),
            ("4 ppm", "NOx 年平均目標"),
        ),
    },
}


def read(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def prefix(html, p):
    html = re.sub(r'id="([^"]+)"', lambda m: f'id="{p}-{m.group(1)}"', html)
    html = re.sub(r'href="#([^"]+)"', lambda m: f'href="#{p}-{m.group(1)}"', html)
    return html


def inner_div(fragment):
    """取一個 <div ...>...</div> 的內層 HTML。"""
    start = fragment.index(">") + 1
    end = fragment.rindex("</div>")
    return fragment[start:end]


def inner_tag(html, opentag_re, closetag="</nav>"):
    m = re.search(opentag_re, html)
    s = html.index(">", m.start()) + 1
    e = html.index(closetag, s)
    return html[s:e]


def render_plant_hero(slug):
    item = PLANT_UI[slug]
    stats = "".join(
        f'<div class="hero-stat"><div class="value">{value}</div><div class="label">{label}</div></div>'
        for value, label in item["stats"]
    )
    return f'''<header class="plant-hero">
      <div class="hero-kicker">{item["kicker"]}</div>
      <h1>{item["title"]}</h1>
      <p class="hero-subtitle">{item["subtitle"]}</p>
      <p class="hero-disclaimer">{item["disclaimer"]}</p>
      <div class="hero-stats">{stats}</div>
    </header>'''


def strip_source_hero(html):
    match = re.search(r'<header class="hero">.*?</header>', html, re.S)
    if not match:
        return html
    disc = re.search(r'<div class="disc".*?</div>', match.group(0), re.S)
    preserved = disc.group(0) if disc else ""
    return html[:match.start()] + preserved + html[match.end():]


def main():
    db_bundle = load_and_validate_db(DATA_DIR)
    tc, hh, dl, xd, xd2, tn = map(read, (TC, HH, DL, XD, XD2, TN))

    # ---------- 台中：保留原始一期／二期／機組更替內容，不修改原文 ----------
    p1s = tc.index('<div id="panel1"')
    p2s = tc.index('<div id="panel2"')
    p3s = tc.index('<div id="panel3"')
    mend = tc.index("</main>")
    tc_p1 = prefix(inner_div(tc[p1s:p2s]), "tc")
    tc_p2 = prefix(inner_div(tc[p2s:p3s]), "tc")
    tc_p3 = prefix(inner_div(tc[p3s:mend]), "tc")
    tc_p1, tc_p2, tc_p3 = map(strip_source_hero, (tc_p1, tc_p2, tc_p3))
    for n in ("1", "2", "3"):
        tc_p3 = tc_p3.replace(f'href="#tc-p{n}"', f'href="#taichung/p{n}"')
        tc_p1 = tc_p1.replace(f'href="#tc-p{n}"', f'href="#taichung/p{n}"')
        tc_p2 = tc_p2.replace(f'href="#tc-p{n}"', f'href="#taichung/p{n}"')

    tc_nav1 = prefix(inner_tag(tc, r'<nav id="toc1"'), "tc")
    tc_nav2 = prefix(inner_tag(tc, r'<nav id="toc"'), "tc")
    tc_nav3 = prefix(inner_tag(tc, r'<nav id="toc3"'), "tc")

    # ---------- 協和 / 大林 / 興達一期 / 興達二期 / 通霄（原文保留不改） ----------
    hh_main = strip_source_hero(prefix(inner_tag(hh, r'<main id="mainContent"', "</main>"), "hh"))
    hh_nav = prefix(inner_tag(hh, r'<nav id="toc"'), "hh")

    dl_main = strip_source_hero(prefix(inner_tag(dl, r'<main id="mainContent"', "</main>"), "dl"))
    dl_nav = prefix(inner_tag(dl, r'<nav id="toc"'), "dl")

    xd_main = prefix(inner_tag(xd, r'<main id="mainContent"', "</main>"), "xd")
    xd_nav = prefix(inner_tag(xd, r'<nav id="toc"'), "xd")

    xd2_main = prefix(inner_tag(xd2, r'<main id="mainContent"', "</main>"), "xd2")
    xd2_nav = prefix(inner_tag(xd2, r'<nav id="toc"'), "xd2")

    tn_main = prefix(inner_tag(tn, r'<main id="mainContent"', "</main>"), "tn")
    tn_nav = prefix(inner_tag(tn, r'<nav id="toc"'), "tn")

    # ---------- head ----------
    head = tc[: tc.index("</head>")]
    head = head.replace(
        "<title>台中電廠燃氣計畫環說書 重點摘要（一期／二期／機組更替）</title>",
        "<title>台電環保業務查詢｜環評資料・歷年資料</title>",
    )
    head = head.replace("#toTop:hover{background:#0c655b}", "#toTop:hover{background:var(--gas-dark)}")
    head = head.replace("background:linear-gradient(90deg,var(--steel),#5a7d97)", "background:var(--steel)")
    head = head.replace("background:linear-gradient(90deg,var(--gas),var(--flame))", "background:var(--gas)")

    MERGE_CSS = f"""
<style id="merge">
  /* ===== 各廠主題色（data-theme 切換；沿用 --gas token） ===== */
  :root{{ --coral:#c44a6a; --gas-dark:#0c655b }}
  body[data-theme="taichung"]{{ --gas:#0f7a6e; --gas-soft:#e6f2ef; --gas-dark:#0c655b; --ring:#0f7a6e }}
  body[data-theme="hsiehho"]{{ --gas:#0a6e8a; --gas-soft:#e4f1f5; --gas-dark:#085a72; --ring:#0a6e8a }}
  body[data-theme="dalin"]{{ --gas:#0f6e54; --gas-soft:#e8f2ee; --gas-dark:#0b5642; --ring:#0f6e54 }}
  body[data-theme="hsingta"]{{ --gas:#80691c; --gas-soft:#f7f1dd; --gas-dark:#5f4d13; --ring:#80691c }}
  body[data-theme="tunghsiao"]{{ --gas:#6f4f86; --gas-soft:#f3ecf8; --gas-dark:#503762; --ring:#6f4f86 }}
  .wrap{{grid-template-columns:268px minmax(0,1fr)}}
  main,.plant-panel,.phase-panel{{min-width:0}}
  #plant-hsingta code,#plant-tunghsiao code{{overflow-wrap:anywhere;word-break:break-all}}
  #plant-tunghsiao table{{min-width:760px}}

  .plant-panel[hidden]{{display:none}}
  @keyframes plantIn{{from{{opacity:0; transform:translateY(4px)}} to{{opacity:1; transform:none}}}}
  .plant-panel:not([hidden]){{animation:plantIn .18s ease-out both}}

  /* ===== coral / flame 提示框、校正、合規標記 ===== */
  .kpi .v.coral{{color:var(--coral)}}
  .note.coral{{background:#f7e7eb; border-left-color:var(--coral)}} .note.coral b{{color:var(--coral)}}
  .note.flame{{background:#fdf0e8; border-left-color:var(--flame)}} .note.flame b{{color:var(--flame)}}
  .fix{{font-size:11.5px; color:var(--flame); font-weight:600}}
  .ok{{color:var(--gas); font-weight:700}} .bad{{color:var(--flame); font-weight:700}}

  /* ===== 協和：填海縮減 shrink ===== */
  .shrink{{display:flex; align-items:stretch; gap:10px; margin:16px 0; flex-wrap:wrap}}
  .shrink .st{{flex:1; min-width:150px; background:var(--panel); border:1px solid var(--line); border-radius:10px;
    padding:14px; box-shadow:var(--shadow); position:relative}}
  .shrink .st.final{{border-color:var(--gas); background:var(--gas-soft)}}
  .shrink .st .ph{{font-size:11.5px; color:var(--ink-soft); font-weight:600}}
  .shrink .st .ar{{font-size:24px; font-weight:800; color:var(--steel); font-variant-numeric:tabular-nums; margin:4px 0}}
  .shrink .st.final .ar{{color:var(--gas)}}
  .shrink .st .sub{{font-size:11.5px; color:var(--ink-soft)}}

  /* ===== 協和/大林：削減對照長條 cut-chart ===== */
  .cut-chart{{background:var(--panel); border:1px solid var(--line); border-radius:12px;
    padding:18px 20px 14px; margin:14px 0; box-shadow:var(--shadow)}}
  .cut-row{{display:grid; grid-template-columns:120px 1fr 120px; align-items:center; gap:12px; margin:9px 0}}
  .cut-row .cl{{font-size:12.5px; font-weight:600; color:var(--ink)}}
  .cut-row .cbar{{position:relative; height:24px; background:#eef3f5; border-radius:6px; overflow:hidden}}
  .cut-row .cbar .old{{position:absolute; left:0; top:0; height:100%; background:var(--flame); border-radius:6px}}
  .cut-row .cbar .new{{position:absolute; left:0; top:0; height:100%; background:var(--gas); border-radius:6px}}
  .cut-row .cv{{font-size:12.5px; font-variant-numeric:tabular-nums; text-align:right; line-height:1.35}}
  .cut-row .cv .o{{color:var(--flame); text-decoration:line-through; opacity:.8}}
  .cut-row .cv .arr{{color:#9aa6b2; margin:0 3px}}
  .cut-row .cv .ne{{color:var(--gas); font-weight:700}}
  .cut-leg{{font-size:11.5px; color:var(--ink-soft); margin-top:8px; display:flex; gap:16px; flex-wrap:wrap}}
  .cut-leg i{{display:inline-block; width:11px; height:11px; border-radius:3px; margin-right:5px; vertical-align:middle}}
  .cut-leg .lo{{background:var(--flame)}} .cut-leg .ln{{background:var(--gas)}}
  #plant-dalin .cut-row{{grid-template-columns:120px 1fr 150px}}

  /* ===== 統一環評頁面元件 ===== */
  .site-toolbar #navToggle{{flex:0 0 auto}}
  .plant-panel p,.plant-panel li{{text-wrap:pretty}}

  .plant-hero{{margin:0 0 20px;padding:24px 28px;background:var(--panel);border:1px solid var(--line);
    border-left:4px solid var(--gas);border-radius:var(--radius);box-shadow:var(--shadow)}}
  .hero-kicker{{font-size:12px;line-height:1.4;letter-spacing:.08em;color:var(--gas);font-weight:800}}
  .plant-hero h1{{margin:6px 0 6px;font-size:clamp(24px,2.8vw,34px);line-height:1.24;text-wrap:balance}}
  .hero-subtitle{{margin:0;color:var(--ink-soft);font-size:15px}}
  .hero-disclaimer{{margin:14px 0 0;padding:10px 12px;color:var(--ink-soft);font-size:12.5px;
    background:#faf7ef;border:1px solid #eadfc8;border-radius:8px}}
  .hero-disclaimer b{{color:var(--flame)}}
  .hero-stats{{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px;margin-top:16px}}
  .hero-stat{{min-width:0;padding:13px 14px;background:var(--gas-soft);border:1px solid var(--line);border-radius:10px}}
  .hero-stat .value{{font-size:clamp(18px,1.9vw,24px);line-height:1.15;color:var(--gas);font-weight:800;
    font-variant-numeric:tabular-nums;overflow-wrap:anywhere}}
  .hero-stat .label{{margin-top:4px;color:var(--ink-soft);font-size:11.5px;line-height:1.4}}

  .phase-tabs{{margin:0 0 18px;padding:5px;background:#e9eeec;border-radius:11px;border:1px solid var(--line)}}
  .phase-tabs button{{min-height:46px;border-color:transparent;box-shadow:none;border-radius:8px}}
  .phase-panel>section,.plant-panel>section{{margin:0 0 18px;padding:24px 26px;background:var(--panel);
    border:1px solid var(--line);border-radius:var(--radius);box-shadow:var(--shadow);scroll-margin-top:118px}}
  .phase-panel>section h2,.plant-panel>section h2{{font-size:21px;line-height:1.35;text-wrap:balance}}
  .kpis{{gap:10px}}
  .kpi{{border-radius:10px;box-shadow:none}}
  .kpi .v{{font-size:22px}}
  table,.tbl-scroll{{border-radius:9px}}
  .note{{border-radius:0 9px 9px 0}}
  .src{{background:#f6f8f7}}

  @media(max-width:880px){{
    .site-toolbar #navToggle{{display:inline-flex;align-items:center;justify-content:center;gap:6px;position:static;
      min-height:38px;padding:6px 10px;border-radius:8px;z-index:auto;box-shadow:none;font-size:13px}}
    #navClose{{display:flex;align-items:center;justify-content:center;min-height:44px;
      margin:0 0 18px auto;border-radius:10px}}
    .plant-tabs{{display:flex;flex-wrap:nowrap;overflow-x:auto;gap:4px}}
    .plant-tabs button{{flex:0 0 auto;min-height:44px;font-size:13.5px;padding:8px 11px}}
    .wrap{{grid-template-columns:minmax(0,1fr)}}
    aside{{top:0;height:100dvh;padding-top:calc(24px + env(safe-area-inset-top));transition:transform .18s ease-out}}
    .plant-hero{{padding:18px 16px;margin-bottom:16px}}
    .hero-stats{{grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}}
    .phase-panel>section,.plant-panel>section{{padding:18px 16px;margin-bottom:14px;scroll-margin-top:106px}}
    .phase-tabs{{overflow-x:auto;flex-wrap:nowrap}}
    .phase-tabs button{{flex:0 0 min(176px,58vw);min-height:44px}}
    .cut-row,#plant-dalin .cut-row{{grid-template-columns:1fr; gap:4px; margin:14px 0}}
    .cut-row .cv{{text-align:left}}
  }}
  @media(max-width:460px){{
    .hero-stats{{grid-template-columns:1fr}}
    .plant-hero h1{{font-size:24px}}
  }}
  @media (prefers-reduced-motion: reduce){{ .plant-panel:not([hidden]){{animation:none}} }}
{DB_CSS}
{TRANSITIONS_CSS}
</style>
</head>"""

    head = head + MERGE_CSS

    NAVBLOCKS = f"""  <div id="sidebarNav">
    <div class="nav-block on" data-nav="taichung:p1"><nav aria-label="台中一期章節">{tc_nav1}</nav></div>
    <div class="nav-block" data-nav="taichung:p2"><nav aria-label="台中二期章節">{tc_nav2}</nav></div>
    <div class="nav-block" data-nav="taichung:p3"><nav aria-label="台中機組更替章節">{tc_nav3}</nav></div>
    <div class="nav-block" data-nav="taichung:p4"><nav aria-label="台中全廠排放與用煤推估章節">{TRANSITIONS_TOC_HTML}</nav></div>
    <div class="nav-block" data-nav="hsiehho"><nav aria-label="協和章節">{hh_nav}</nav></div>
    <div class="nav-block" data-nav="dalin"><nav aria-label="大林章節">{dl_nav}</nav></div>
    <div class="nav-block" data-nav="hsingta"><nav aria-label="興達一期章節">{xd_nav}</nav></div>
    <div class="nav-block" data-nav="hsingta2"><nav aria-label="興達二期章節">{xd2_nav}</nav></div>
    <div class="nav-block" data-nav="tunghsiao"><nav aria-label="通霄章節">{tn_nav}</nav></div>
  </div>"""

    TC_PANEL = f"""<section class="plant-panel" id="plant-taichung" role="tabpanel" aria-labelledby="ptab-taichung">
  {render_plant_hero("taichung")}
  <div class="phase-tabs" role="tablist" aria-label="台中計畫分頁">
    <button id="tab-p1" class="on" role="tab" aria-selected="true" tabindex="0" onclick="showSubPhase('p1')">一期<small>2 部燃氣 · 109 年</small></button>
    <button id="tab-p2" role="tab" aria-selected="false" tabindex="-1" onclick="showSubPhase('p2')">二期<small>4 部燃氣 · 114 年</small></button>
    <button id="tab-p3" role="tab" aria-selected="false" tabindex="-1" onclick="showSubPhase('p3')">機組更替<small>全程整合 · 一期→二期</small></button>
    <button id="tab-p4" role="tab" aria-selected="false" tabindex="-1" onclick="showSubPhase('p4')">全廠排放與用煤推估<small>C07 表 7.1.2-10～14</small></button>
  </div>
  <div id="panel-p1" class="phase-panel on" role="tabpanel" aria-labelledby="tab-p1">{tc_p1}</div>
  <div id="panel-p2" class="phase-panel" role="tabpanel" aria-labelledby="tab-p2">{tc_p2}</div>
  <div id="panel-p3" class="phase-panel" role="tabpanel" aria-labelledby="tab-p3">{tc_p3}</div>
  <div id="panel-p4" class="phase-panel" role="tabpanel" aria-labelledby="tab-p4">{render_transitions_panel()}</div>
</section>"""

    HH_PANEL = f'<section class="plant-panel" id="plant-hsiehho" role="tabpanel" aria-labelledby="ptab-hsiehho" hidden>{render_plant_hero("hsiehho")}{hh_main}</section>'
    DL_PANEL = f'<section class="plant-panel" id="plant-dalin" role="tabpanel" aria-labelledby="ptab-dalin" hidden>{render_plant_hero("dalin")}{dl_main}</section>'
    XD_PANEL = f'<section class="plant-panel" id="plant-hsingta" role="tabpanel" aria-labelledby="ptab-hsingta" hidden>{render_plant_hero("hsingta")}{xd_main}</section>'
    XD2_PANEL = f'<section class="plant-panel" id="plant-hsingta2" role="tabpanel" aria-labelledby="ptab-hsingta2" hidden>{render_plant_hero("hsingta2")}{xd2_main}</section>'
    TN_PANEL = f'<section class="plant-panel" id="plant-tunghsiao" role="tabpanel" aria-labelledby="ptab-tunghsiao" hidden>{render_plant_hero("tunghsiao")}{tn_main}</section>'

    DB_PANELS = render_db_panels(db_bundle)

    SCRIPT = f"""
<script>
  const root=document.documentElement, body=document.body;
  const PLANTS=['taichung','hsiehho','dalin','hsingta','hsingta2','tunghsiao'];
  const BRAND={{
    taichung:['台中電廠燃氣計畫 · 環說書摘要','一期（2 部）╱二期（4 部）'],
    hsiehho:['協和電廠燃氣計畫 · 環說書摘要','燃氣機組更新改建計畫'],
    dalin:['大林電廠燃氣計畫 · 環說書摘要','燃氣機組更新改建計畫'],
    hsingta:['興達電廠燃氣計畫 · 環說書摘要','一期更新改建計畫'],
    hsingta2:['興達電廠第二期 · 環評及專審摘要','審查中 · 新燃氣 #4～#5（2 部）'],
    tunghsiao:['通霄電廠燃氣計畫 · 環說書摘要','第二期更新改建計畫']
  }};
  let curDomain='eia', curEiaView='overview', curHistView='emissions', curPlant='taichung', curSub='p1';

  function updateBrand(p){{
    document.getElementById('brand').innerHTML=BRAND[p][0];
    document.getElementById('brandSub').innerHTML=BRAND[p][1];
  }}
  function navKey(){{ return curPlant==='taichung' ? 'taichung:'+curSub : curPlant; }}
  function syncNav(){{
    document.querySelectorAll('#sidebarNav .nav-block').forEach(b=>b.classList.toggle('on', b.dataset.nav===navKey()));
    body.classList.remove('nav-open');
    document.getElementById('navToggle').setAttribute('aria-expanded','false');
  }}
  function keepPlantTabVisible(){{
    if(!window.matchMedia('(max-width:880px)').matches) return;
    if(curDomain==='eia'){{
      const id = curEiaView==='overview' ? 'ptab-overview' : ('ptab-'+curPlant);
      const active=document.getElementById(id);
      if(active) requestAnimationFrame(()=>active.scrollIntoView({{behavior:'auto',block:'nearest',inline:'center'}}));
    }} else {{
      const active=document.getElementById('htab-'+curHistView);
      if(active) requestAnimationFrame(()=>active.scrollIntoView({{behavior:'auto',block:'nearest',inline:'center'}}));
    }}
  }}

  /* ---- 閱讀進度條 + 回到頂端 ---- */
  const prog=document.getElementById('progress'), toTop=document.getElementById('toTop');
  function onScroll(){{
    const st=window.scrollY||root.scrollTop, max=root.scrollHeight-window.innerHeight;
    prog.style.width=(max>0?st/max*100:0)+'%';
    toTop.classList.toggle('show',st>400);
  }}

  /* ---- scroll-spy：僅於單廠環評摘要模式啟用 ---- */
  let spyObs=null;
  function currentContainer(){{
    return curPlant==='taichung' ? document.getElementById('panel-'+curSub)
                                 : document.getElementById('plant-'+curPlant);
  }}
  function refreshSpy(){{
    if(spyObs) spyObs.disconnect();
    if(curDomain!=='eia' || curEiaView==='overview') return;
    const cont=currentContainer();
    const navBlock=document.querySelector('#sidebarNav .nav-block.on');
    if(!cont||!navBlock) return;
    const map=new Map();
    navBlock.querySelectorAll('a[href^="#"]').forEach(a=>map.set(a.getAttribute('href').slice(1),a));
    spyObs=new IntersectionObserver(es=>{{
      es.forEach(e=>{{ if(e.isIntersecting){{
        navBlock.querySelectorAll('a').forEach(l=>l.classList.remove('active'));
        const a=map.get(e.target.id); if(a) a.classList.add('active');
      }}}});
    }},{{rootMargin:'-10% 0px -75% 0px',threshold:0}});
    cont.querySelectorAll('section[id]').forEach(s=>spyObs.observe(s));
  }}

  function hideAllMainPanels(){{
    document.getElementById('ws-eia-overview').hidden=true;
    document.getElementById('ws-eia-plants').hidden=true;
    document.getElementById('ws-history-emissions').hidden=true;
    document.getElementById('ws-history-fuels').hidden=true;
    document.getElementById('ws-history-plants').hidden=true;
    document.getElementById('ws-history-newunits').hidden=true;
  }}

  /* ---- 第一層領域切換：環評資料 ↔ 歷年資料（完全獨立） ---- */
  function selectDomain(domain,opts){{
    opts=opts||{{}};
    curDomain=(domain==='history')?'history':'eia';
    const isHist=(curDomain==='history');
    document.getElementById('dtab-eia').classList.toggle('on',!isHist);
    document.getElementById('dtab-eia').setAttribute('aria-selected',!isHist?'true':'false');
    document.getElementById('dtab-history').classList.toggle('on',isHist);
    document.getElementById('dtab-history').setAttribute('aria-selected',isHist?'true':'false');
    document.getElementById('eiaSubnavRow').hidden=isHist;
    document.getElementById('historySubnavRow').hidden=!isHist;
    document.getElementById('toolbarScopeNote').textContent = isHist
      ? '全公司各電廠歷年實績（獨立於環評）'
      : '六廠七案環評文件對照與原文摘要';

    if(isHist){{
      selectHistoryView(curHistView,opts);
    }} else if(curEiaView==='overview'){{
      selectEiaOverview(opts);
    }} else {{
      selectPlant(curPlant,opts);
    }}
  }}

  function selectEiaOverview(opts){{
    opts=opts||{{}};
    curDomain='eia'; curEiaView='overview';
    document.getElementById('dtab-eia').classList.add('on');
    document.getElementById('dtab-eia').setAttribute('aria-selected','true');
    document.getElementById('dtab-history').classList.remove('on');
    document.getElementById('dtab-history').setAttribute('aria-selected','false');
    document.getElementById('eiaSubnavRow').hidden=false;
    document.getElementById('historySubnavRow').hidden=true;
    document.getElementById('toolbarScopeNote').textContent='六廠七案環評文件對照與原文摘要';

    body.dataset.layout='wide';
    body.dataset.theme='db';
    hideAllMainPanels();
    document.getElementById('ws-eia-overview').hidden=false;
    if(spyObs) spyObs.disconnect();

    const ovTab=document.getElementById('ptab-overview');
    ovTab.classList.add('on'); ovTab.setAttribute('aria-selected','true'); ovTab.tabIndex=0;
    PLANTS.forEach(p=>{{
      const t=document.getElementById('ptab-'+p);
      t.classList.remove('on'); t.setAttribute('aria-selected','false'); t.tabIndex=-1;
    }});
    keepPlantTabVisible();
    if(!opts.noHash){{ try{{history.replaceState(null,'','#eia-overview')}}catch(e){{}} }}
    if(opts.scrollTop!==false) window.scrollTo({{top:0,behavior:'auto'}});
    onScroll();
  }}

  function selectHistoryView(view,opts){{
    opts=opts||{{}};
    if(!['emissions','fuels','newunits','plants'].includes(view)) view='emissions';
    curDomain='history'; curHistView=view;
    document.getElementById('dtab-eia').classList.remove('on');
    document.getElementById('dtab-eia').setAttribute('aria-selected','false');
    document.getElementById('dtab-history').classList.add('on');
    document.getElementById('dtab-history').setAttribute('aria-selected','true');
    document.getElementById('eiaSubnavRow').hidden=true;
    document.getElementById('historySubnavRow').hidden=false;
    document.getElementById('toolbarScopeNote').textContent='全公司各電廠歷年實績（獨立於環評）';

    body.dataset.layout='wide';
    body.dataset.theme='history';
    hideAllMainPanels();
    if(spyObs) spyObs.disconnect();

    ['emissions','fuels','newunits','plants'].forEach(v=>{{
      const btn=document.getElementById('htab-'+v);
      const panel=document.getElementById('ws-history-'+v);
      const on=(v===view);
      btn.classList.toggle('on',on);
      btn.setAttribute('aria-selected',on?'true':'false');
      btn.tabIndex=on?0:-1;
      panel.hidden=!on;
    }});
    keepPlantTabVisible();
    if(!opts.noHash){{ try{{history.replaceState(null,'','#history/'+view)}}catch(e){{}} }}
    if(opts.scrollTop!==false) window.scrollTo({{top:0,behavior:'auto'}});
    onScroll();
  }}

  /* ---- 環評資料：各廠摘要切換 ---- */
  function selectPlant(plant,opts){{
    opts=opts||{{}};
    if(!PLANTS.includes(plant)) plant='taichung';
    curDomain='eia'; curEiaView='plant'; curPlant=plant;
    document.getElementById('dtab-eia').classList.add('on');
    document.getElementById('dtab-eia').setAttribute('aria-selected','true');
    document.getElementById('dtab-history').classList.remove('on');
    document.getElementById('dtab-history').setAttribute('aria-selected','false');
    document.getElementById('eiaSubnavRow').hidden=false;
    document.getElementById('historySubnavRow').hidden=true;
    document.getElementById('toolbarScopeNote').textContent='六廠七案環評文件對照與原文摘要';

    body.dataset.layout='sidebar';
    body.dataset.theme=plant; body.dataset.plant=plant;
    hideAllMainPanels();
    document.getElementById('ws-eia-plants').hidden=false;

    const ovTab=document.getElementById('ptab-overview');
    ovTab.classList.remove('on'); ovTab.setAttribute('aria-selected','false'); ovTab.tabIndex=-1;
    PLANTS.forEach(p=>{{
      const t=document.getElementById('ptab-'+p);
      t.classList.toggle('on',p===plant);
      t.setAttribute('aria-selected',p===plant?'true':'false');
      t.tabIndex=p===plant?0:-1;
      document.getElementById('plant-'+p).hidden=(p!==plant);
    }});
    keepPlantTabVisible();
    updateBrand(plant);
    if(plant==='taichung'){{ showSubPhase(curSub,{{fromPlant:true}}); }}
    else {{ syncNav(); refreshSpy(); }}
    if(!opts.noHash) writeHash();
    if(opts.scrollTop!==false) window.scrollTo({{top:0,behavior:'auto'}});
    onScroll();
  }}
  function showSubPhase(sub,opts){{
    opts=opts||{{}};
    if(!/^p[1234]$/.test(sub)) sub='p1';
    curSub=sub;
    ['p1','p2','p3','p4'].forEach(s=>{{
      const t=document.getElementById('tab-'+s);
      t.classList.toggle('on',s===sub);
      t.setAttribute('aria-selected',s===sub?'true':'false');
      t.tabIndex=s===sub?0:-1;
      document.getElementById('panel-'+s).classList.toggle('on',s===sub);
    }});
    syncNav(); refreshSpy();
    if(!opts.fromPlant){{
      if(!opts.noHash) writeHash();
      if(opts.scrollTop!==false) window.scrollTo({{top:0,behavior:'auto'}});
      onScroll();
    }}
  }}
  window.selectDomain=selectDomain;
  window.selectEiaOverview=selectEiaOverview;
  window.selectHistoryView=selectHistoryView;
  window.selectPlant=selectPlant;
  window.showSubPhase=showSubPhase;

  /* ---- hash 路由 ---- */
  function writeHash(section){{
    let h='#'+curPlant;
    if(curPlant==='taichung') h+='/'+curSub;
    if(section) h+='/'+section;
    try{{history.replaceState(null,'',h)}}catch(e){{}}
  }}
  function applyHash(){{
    const parts=decodeURIComponent(location.hash.slice(1)).split('/').filter(Boolean);
    if(!parts.length){{ selectEiaOverview({{noHash:true,scrollTop:false}}); return; }}
    const head=parts[0];
    if(head==='eia-overview'||head==='db'){{
      selectEiaOverview({{noHash:true,scrollTop:false}});
      if(parts[1]) selectDbTab(parts[1]);
      return;
    }}
    if(head==='history'){{
      selectHistoryView(['fuels','newunits','plants'].includes(parts[1])?parts[1]:'emissions',{{noHash:true,scrollTop:false}});
      return;
    }}
    if(head==='emissions'||head==='fuels'){{
      selectHistoryView(head,{{noHash:true,scrollTop:false}});
      return;
    }}
    if(head==='transitions'){{
      curSub='p4';
      selectPlant('taichung',{{noHash:true,scrollTop:false}});
      showSubPhase('p4',{{noHash:true,scrollTop:false,fromPlant:true}});
      return;
    }}
    if(head==='eia'){{
      selectPlant(curPlant,{{noHash:true,scrollTop:false}});
      return;
    }}
    let plant=PLANTS.includes(head)?head:'taichung';
    let sub='p1', sec=null;
    if(plant==='taichung'){{
      if(/^p[1234]$/.test(parts[1]||'')){{ sub=parts[1]; sec=parts[2]||null; }}
      else if(parts[1]){{ sec=parts[1]; const c=sec.slice(3,4);
        sub = c==='a'?'p1' : c==='s'?'p2' : c==='m'?'p3' : c==='t'?'p4' : 'p1'; }}
      curSub=sub;
      selectPlant('taichung',{{noHash:true,scrollTop:false}});
      showSubPhase(sub,{{noHash:true,scrollTop:false,fromPlant:true}});
    }} else {{
      sec=parts[1]||null;
      selectPlant(plant,{{noHash:true,scrollTop:false}});
    }}
    if(sec){{ const el=document.getElementById(sec); if(el) requestAnimationFrame(()=>el.scrollIntoView({{block:'start'}})); }}
  }}
  window.addEventListener('hashchange',applyHash);

  /* ---- 側欄連結：捲動並記錄章節 ---- */
  document.querySelectorAll('#sidebarNav a[href^="#"]').forEach(a=>{{
    a.addEventListener('click',e=>{{
      const id=a.getAttribute('href').slice(1), el=document.getElementById(id);
      if(!el) return;
      e.preventDefault();
      el.scrollIntoView({{behavior:'smooth',block:'start'}});
      writeHash(id);
      body.classList.remove('nav-open');
      document.getElementById('navToggle').setAttribute('aria-expanded','false');
    }});
  }});

  /* ---- 既有環評表格加上橫向捲動容器 ---- */
  document.querySelectorAll('#ws-eia-plants table').forEach(t=>{{
    if(t.closest('.tbl-scroll')) return;
    const w=document.createElement('div'); w.className='tbl-scroll';
    t.parentNode.insertBefore(w,t); w.appendChild(t);
  }});

  /* ---- 台中子分頁鍵盤操作 ---- */
  const subtabs=['p1','p2','p3','p4'].map(s=>document.getElementById('tab-'+s));
  document.querySelector('#plant-taichung .phase-tabs').addEventListener('keydown',e=>{{
    const cur=subtabs.indexOf(document.activeElement); if(cur<0) return;
    let n=cur;
    if(e.key==='ArrowRight'||e.key==='ArrowDown') n=(cur+1)%4;
    else if(e.key==='ArrowLeft'||e.key==='ArrowUp') n=(cur+3)%4;
    else if(e.key==='Home') n=0; else if(e.key==='End') n=3; else return;
    e.preventDefault(); showSubPhase(['p1','p2','p3','p4'][n]); subtabs[n].focus();
  }});

  /* ---- 環評次導覽分頁鍵盤操作（總覽 + 6 廠） ---- */
  const eiaAllTabs=['overview',...PLANTS].map(k=>document.getElementById('ptab-'+k));
  document.querySelector('.plant-tabs').addEventListener('keydown',e=>{{
    const cur=eiaAllTabs.indexOf(document.activeElement); if(cur<0) return;
    let n=cur;
    if(e.key==='ArrowRight'||e.key==='ArrowDown') n=(cur+1)%eiaAllTabs.length;
    else if(e.key==='ArrowLeft'||e.key==='ArrowUp') n=(cur+eiaAllTabs.length-1)%eiaAllTabs.length;
    else if(e.key==='Home') n=0; else if(e.key==='End') n=eiaAllTabs.length-1; else return;
    e.preventDefault();
    if(n===0) selectEiaOverview({{scrollTop:false}});
    else selectPlant(PLANTS[n-1],{{scrollTop:false}});
    eiaAllTabs[n].focus();
  }});

  /* ---- 時序圖：依燃氣圓點自動標註累計部數 N/6 ---- */
  document.querySelectorAll('.tl-gas').forEach(g=>{{
    if(g.querySelector('.gn')) return;
    const total=g.querySelectorAll('.dot').length, on=g.querySelectorAll('.dot.on').length;
    const s=document.createElement('span'); s.className='gn';
    s.innerHTML=on+'<i>/'+total+'</i>'; g.insertBefore(s,g.firstChild);
  }});

  /* ---- 手機目錄抽屜 ---- */
  const navToggle=document.getElementById('navToggle');
  const navClose=document.getElementById('navClose');
  function setNavOpen(open,restoreFocus=true){{
    body.classList.toggle('nav-open',open);
    navToggle.setAttribute('aria-expanded',open?'true':'false');
    if(open) navClose.focus();
    else if(restoreFocus) navToggle.focus();
  }}
  navToggle.onclick=()=>setNavOpen(!body.classList.contains('nav-open'));
  navClose.onclick=()=>setNavOpen(false);
  document.addEventListener('click',e=>{{
    if(body.classList.contains('nav-open') && !e.target.closest('aside') && !e.target.closest('#navToggle')){{
      setNavOpen(false,false);
    }}
  }});
  document.addEventListener('keydown',e=>{{
    if(e.key==='Escape' && body.classList.contains('nav-open')) setNavOpen(false);
  }});

  window.addEventListener('scroll',onScroll,{{passive:true}});
  window.addEventListener('resize',onScroll,{{passive:true}});
  window.addEventListener('resize',keepPlantTabVisible,{{passive:true}});
  toTop.onclick=()=>window.scrollTo({{top:0,behavior:'smooth'}});

{DB_SCRIPT}
{TRANSITIONS_SCRIPT}

  /* ---- 初始化 ---- */
  applyHash(); onScroll();
</script>
</body>
</html>"""

    BODY = f"""<body data-layout="wide" data-plant="taichung" data-theme="db">
<a class="skip" href="#mainContent">跳至內容</a>
<div id="progress"></div>
<div class="site-toolbar">
  <div class="toolbar-top">
    <div class="toolbar-brand">
      <div class="site-title">台電環保業務查詢</div>
      <div class="domain-switch" role="tablist" aria-label="資料領域切換">
        <button id="dtab-eia" class="on" role="tab" aria-selected="true" data-domain="eia" onclick="selectDomain('eia')">環評資料</button>
        <button id="dtab-history" role="tab" aria-selected="false" data-domain="history" onclick="selectDomain('history')">歷年資料</button>
      </div>
    </div>
    <div class="toolbar-scope-note" id="toolbarScopeNote">六廠七案環評文件對照與原文摘要</div>
  </div>
  <div class="toolbar-sub" id="eiaSubnavRow">
    <div class="toolbar-sub-inner">
      <button id="navToggle" class="ctrl-btn" aria-expanded="false" aria-controls="chapterDrawer">☰ 目錄</button>
      <div class="plant-tabs" role="tablist" aria-label="環評電廠與總覽分頁">
        <button id="ptab-overview" class="on" role="tab" aria-selected="true" tabindex="0" onclick="selectEiaOverview()">總覽對照<small>7 案</small></button>
        <span class="sub-divider" aria-hidden="true"></span>
        <button id="ptab-taichung" role="tab" aria-selected="false" tabindex="-1" onclick="selectPlant('taichung')">台中<small>一二期</small></button>
        <button id="ptab-hsiehho" role="tab" aria-selected="false" tabindex="-1" onclick="selectPlant('hsiehho')">協和</button>
        <button id="ptab-dalin" role="tab" aria-selected="false" tabindex="-1" onclick="selectPlant('dalin')">大林</button>
        <button id="ptab-hsingta" role="tab" aria-selected="false" tabindex="-1" onclick="selectPlant('hsingta')">興達一期</button>
        <button id="ptab-hsingta2" role="tab" aria-selected="false" tabindex="-1" onclick="selectPlant('hsingta2')">興達二期<span class="tag-review-mini">審查中</span></button>
        <button id="ptab-tunghsiao" role="tab" aria-selected="false" tabindex="-1" onclick="selectPlant('tunghsiao')">通霄<small>二期</small></button>
      </div>
    </div>
  </div>
  <div class="toolbar-sub" id="historySubnavRow" hidden>
    <div class="toolbar-sub-inner">
      <div class="history-tabs" role="tablist" aria-label="歷年資料項目分頁">
        <button id="htab-emissions" class="on" role="tab" aria-selected="true" tabindex="0" onclick="selectHistoryView('emissions')">歷年空氣污染物<small>排放量・濃度・強度</small></button>
        <button id="htab-fuels" role="tab" aria-selected="false" tabindex="-1" onclick="selectHistoryView('fuels')">歷年燃料使用量<small>各電廠及機組</small></button>
        <button id="htab-newunits" role="tab" aria-selected="false" tabindex="-1" onclick="selectHistoryView('newunits')">新複循環機組<small>申報與係數估算</small></button>
        <button id="htab-plants" role="tab" aria-selected="false" tabindex="-1" onclick="selectHistoryView('plants')">收錄電廠與機組<small>範圍・年度・注意事項</small></button>
      </div>
    </div>
  </div>
  <button id="toTop" title="回到頂端" aria-label="回到頂端">↑</button>
</div>
<div id="drawerScrim" aria-hidden="true"></div>
<div class="wrap">
<aside id="chapterDrawer" aria-label="章節導覽">
  <button id="navClose" class="ctrl-btn" aria-label="關閉章節導覽">× 關閉</button>
  <div class="brand" id="brand">台中電廠燃氣計畫 · 環說書摘要</div>
  <div class="brand-sub" id="brandSub">一期（2 部）╱二期（4 部）</div>
{NAVBLOCKS}
</aside>
<main id="mainContent" tabindex="-1">
{DB_PANELS}
<section class="ws-panel" id="ws-eia-plants" hidden>
{TC_PANEL}
{HH_PANEL}
{DL_PANEL}
{XD_PANEL}
{XD2_PANEL}
{TN_PANEL}
</section>
</main>
</div>{SCRIPT}"""

    os.makedirs(OUT_DIR, exist_ok=True)
    rendered_index = head + "\n" + BODY
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(rendered_index)

    for target_path, content in (
        (XD_OUT, xd),
        (XD_DEPLOY_OUT, xd),
        (XD2_OUT, xd2),
        (XD2_DEPLOY_OUT, xd2),
        (TN_OUT, tn),
        (TN_DEPLOY_OUT, tn),
    ):
        os.makedirs(os.path.dirname(target_path), exist_ok=True)
        with open(target_path, "w", encoding="utf-8") as f:
            f.write(content)
        print("WROTE", target_path, os.path.getsize(target_path), "bytes")

    # 同步白名單靜態產物至 .cf-dist/ 供 Cloudflare Workers 部署（不含 .env、data/、scripts/）
    cf_dist = os.path.join(OUT_DIR, ".cf-dist")
    for rel_path, content in (
        ("index.html", rendered_index),
        ("hsingta/index.html", xd),
        ("hsingta2/index.html", xd2),
        ("tunghsiao/index.html", tn),
    ):
        cf_target = os.path.join(cf_dist, rel_path)
        os.makedirs(os.path.dirname(cf_target), exist_ok=True)
        with open(cf_target, "w", encoding="utf-8") as f:
            f.write(content)

    print("WROTE", OUT, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    main()
