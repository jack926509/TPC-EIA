# -*- coding: utf-8 -*-
"""合併台中／協和／大林／興達／通霄五廠環評摘要為單一多分頁 index.html。"""
import os
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
# Explicit legacy source directory; otherwise use the versioned site fragments.
BASE = os.environ.get("TPC_EIA_SOURCE_DIR")
BUNDLED_SOURCE_DIR = ROOT / "sources" / "site"
AUX_OUT_DIR = os.environ.get("TPC_EIA_AUX_OUT_DIR")
TC = os.path.join(BASE, "台中燃氣計劃/台中電廠燃氣計畫_一二期環說書重點摘要.html") if BASE else None
HH = os.path.join(BASE, "協和/協和電廠環評_5-7-8-9章重點摘要.html") if BASE else None
DL = os.path.join(BASE, "大林/大林電廠環說書_5-7-8-10章重點摘要.html") if BASE else None
XD = os.path.join(BASE, "興達/興達電廠環評_5-7-8章重點摘要.html") if BASE else None
XD_OUT = os.path.join(AUX_OUT_DIR, "興達/index.html") if AUX_OUT_DIR else None
TN = os.path.join(BASE, "通霄/通霄電廠環評_5-7章重點摘要.html") if BASE else None
TN_OUT = os.path.join(AUX_OUT_DIR, "通霄/index.html") if AUX_OUT_DIR else None
OUT_DIR = os.environ.get("TPC_EIA_OUT_DIR", str(ROOT))
OUT = os.path.join(OUT_DIR, "index.html")
XD_DEPLOY_OUT = os.path.join(OUT_DIR, "hsingta/index.html")
TN_DEPLOY_OUT = os.path.join(OUT_DIR, "tunghsiao/index.html")

PLANT_UI = {
    "taichung": {
        "title": "台中電廠燃氣計畫",
        "subtitle": "一期、二期與機組更替整合摘要",
        "stats": (
            ("6 部", "一、二期新建燃氣機組"),
            ("2 期", "一期與二期計畫"),
            ("5 ppm", "NOx 小時排放濃度"),
            ("4 ppm", "二期 NOx 年平均目標"),
        ),
    },
    "hsiehho": {
        "title": "協和發電廠更新改建計畫",
        "subtitle": "燃氣機組更新改建環評摘要",
        "stats": (
            ("2 部", "新建燃氣複循環機組"),
            ("≤260 萬瓩", "總裝置容量"),
            ("5 ppm", "NOx 小時排放濃度"),
            ("14.5 公頃", "最終填海面積"),
        ),
    },
    "dalin": {
        "title": "大林發電廠燃氣機組更新改建計畫",
        "subtitle": "營運期間環境限制摘要",
        "stats": (
            ("2 部", "新建燃氣複循環機組"),
            ("≤140 萬瓩", "總裝置容量"),
            ("5 ppm", "NOx 小時排放濃度"),
            ("140.5 CMS", "全廠溫排水量"),
        ),
    },
    "hsingta": {
        "title": "興達電廠燃氣機組更新改建計畫",
        "subtitle": "環評限制與逐年排放摘要",
        "stats": (
            ("3 部", "新建燃氣複循環機組"),
            ("≤390 萬瓩", "總裝置容量"),
            ("5 ppm", "NOx 小時排放濃度"),
            ("1,735 公噸／年", "NOx 承諾排放量"),
        ),
    },
    "tunghsiao": {
        "title": "通霄電廠第二期更新改建計畫",
        "subtitle": "環評限制與文件推估摘要",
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

def require_files(paths):
    missing = [str(path) for path in paths if not Path(path).is_file()]
    if missing:
        raise SystemExit("建置來源不完整，缺少以下檔案：\n" + "\n".join(missing))


if BASE:
    require_files((TC, HH, DL, XD, TN))
    tc, hh, dl, xd, tn = read(TC), read(HH), read(DL), read(XD), read(TN)
else:
    names = ("head", "tc_p1", "tc_p2", "tc_p3", "tc_nav1", "tc_nav2", "tc_nav3",
             "hh_main", "hh_nav", "dl_main", "dl_nav", "hsingta", "tunghsiao")
    require_files(BUNDLED_SOURCE_DIR / (name + ".html") for name in names)
    fragments = {name: read(BUNDLED_SOURCE_DIR / (name + ".html")) for name in names}
    xd, tn = fragments["hsingta"], fragments["tunghsiao"]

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
      <div class="hero-kicker">環境影響評估重點摘要</div>
      <h1>{item["title"]}</h1>
      <p class="hero-subtitle">{item["subtitle"]}</p>
      <p class="hero-disclaimer"><b>資料提醒：</b>數值取自環評文件，正式引用請依各列 PDF 頁碼回查原文。</p>
      <div class="hero-stats">{stats}</div>
    </header>'''

def strip_source_hero(html):
    match = re.search(r'<header class="hero">.*?</header>', html, re.S)
    if not match:
        return html
    disc = re.search(r'<div class="disc".*?</div>', match.group(0), re.S)
    preserved = disc.group(0) if disc else ""
    return html[:match.start()] + preserved + html[match.end():]

if BASE:
    # ---------- 台中：三個 panel 內容 ----------
    p1s = tc.index('<div id="panel1"')
    p2s = tc.index('<div id="panel2"')
    p3s = tc.index('<div id="panel3"')
    mend = tc.index('</main>')
    tc_p1 = prefix(inner_div(tc[p1s:p2s]), "tc")
    tc_p2 = prefix(inner_div(tc[p2s:p3s]), "tc")
    tc_p3 = prefix(inner_div(tc[p3s:mend]), "tc")
    tc_p1, tc_p2, tc_p3 = map(strip_source_hero, (tc_p1, tc_p2, tc_p3))
    # 修正台中內文跨分頁連結 #tc-pN -> #taichung/pN
    for n in ("1", "2", "3"):
        tc_p3 = tc_p3.replace(f'href="#tc-p{n}"', f'href="#taichung/p{n}"')
        tc_p1 = tc_p1.replace(f'href="#tc-p{n}"', f'href="#taichung/p{n}"')
        tc_p2 = tc_p2.replace(f'href="#tc-p{n}"', f'href="#taichung/p{n}"')

    # ---------- 台中：三套側欄 nav 內容 ----------
    tc_nav1 = prefix(inner_tag(tc, r'<nav id="toc1"'), "tc")
    tc_nav2 = prefix(inner_tag(tc, r'<nav id="toc"'), "tc")
    tc_nav3 = prefix(inner_tag(tc, r'<nav id="toc3"'), "tc")

    # ---------- 協和 ----------
    hh_main = prefix(inner_tag(hh, r'<main id="mainContent"', "</main>"), "hh")
    hh_main = strip_source_hero(hh_main)
    hh_nav = prefix(inner_tag(hh, r'<nav id="toc"'), "hh")

    # ---------- 大林 ----------
    dl_main = prefix(inner_tag(dl, r'<main id="mainContent"', "</main>"), "dl")
    dl_main = strip_source_hero(dl_main)
    dl_nav = prefix(inner_tag(dl, r'<nav id="toc"'), "dl")

else:
    tc_p1, tc_p2, tc_p3 = (fragments[f"tc_p{n}"] for n in (1, 2, 3))
    tc_nav1, tc_nav2, tc_nav3 = (fragments[f"tc_nav{n}"] for n in (1, 2, 3))
    hh_main, hh_nav = fragments["hh_main"], fragments["hh_nav"]
    dl_main, dl_nav = fragments["dl_main"], fragments["dl_nav"]

# ---------- 興達 ----------
xd_main = prefix(inner_tag(xd, r'<main id="mainContent"', "</main>"), "xd")
xd_nav = prefix(inner_tag(xd, r'<nav id="toc"'), "xd")

# ---------- 通霄 ----------
tn_main = prefix(inner_tag(tn, r'<main id="mainContent"', "</main>"), "tn")
tn_nav = prefix(inner_tag(tn, r'<nav id="toc"'), "tn")

# ---------- 取台中 head（含三段 style），加客製 ----------
head = tc[: tc.index("</head>")] if BASE else fragments["head"]
head = head.replace(
    "<title>台中電廠燃氣計畫環說書 重點摘要（一期／二期／機組更替）</title>",
    "<title>台電五廠燃氣計畫環評摘要｜台中・協和・大林・興達・通霄</title>",
)
# toTop hover 改用主題深色變數
head = head.replace("#toTop:hover{background:#0c655b}", "#toTop:hover{background:var(--gas-dark)}")
# 統一改用單色視覺，避免與技術資料的層級競爭。
head = head.replace("background:linear-gradient(90deg,var(--steel),#5a7d97)", "background:var(--steel)")
head = head.replace("background:linear-gradient(90deg,var(--gas),var(--flame))", "background:var(--gas)")

MERGE_CSS = """
<style id="merge">
  /* ===== 各廠主題色（data-theme 切換；沿用 --gas token） ===== */
  :root{ --coral:#c44a6a; --gas-dark:#0c655b }
  body[data-theme="taichung"]{ --gas:#0f7a6e; --gas-soft:#e3f1ee; --gas-dark:#0c655b; --ring:#0f7a6e }
  body[data-theme="hsiehho"]{ --gas:#0a6e8a; --gas-soft:#e0eff3; --gas-dark:#085a72; --ring:#0a6e8a }
  body[data-theme="dalin"]{ --gas:#0f6e54; --gas-soft:#e6f1ec; --gas-dark:#0b5642; --ring:#0f6e54 }
  body[data-theme="hsingta"]{ --gas:#80691c; --gas-soft:#f6f0d8; --gas-dark:#5f4d13; --ring:#80691c }
  body[data-theme="tunghsiao"]{ --gas:#6f4f86; --gas-soft:#f2eaf7; --gas-dark:#503762; --ring:#6f4f86 }
  .wrap{grid-template-columns:268px minmax(0,1fr)}
  main,.plant-panel,.phase-panel{min-width:0}
  #plant-hsingta code{overflow-wrap:anywhere;word-break:break-all}
  #plant-tunghsiao code{overflow-wrap:anywhere;word-break:break-all}
  #plant-tunghsiao table{min-width:760px}

  /* ===== 頂層電廠分頁 ===== */
  .plant-tabs{display:flex; gap:8px; max-width:1240px; margin:0 auto; padding:16px 22px 2px}
  .plant-tabs button{flex:1; font:inherit; font-size:15px; font-weight:800; cursor:pointer;
    padding:12px 8px; border-radius:11px; border:1px solid var(--line); background:#fff; color:var(--ink-soft);
    line-height:1.3; transition:background var(--t),color var(--t),border-color var(--t)}
  .plant-tabs button small{display:block; font-weight:500; font-size:11px; color:#9aa6b2; margin-top:3px}
  .plant-tabs button.on{background:var(--gas); color:#fff; border-color:var(--gas); box-shadow:var(--shadow)}
  .plant-tabs button.on small{color:rgba(255,255,255,.85)}
  @media (hover:hover){ .plant-tabs button:hover{border-color:var(--gas); color:var(--gas)}
    .plant-tabs button.on:hover{color:#fff} }
  .plant-panel[hidden]{display:none}
  @keyframes plantIn{from{opacity:0; transform:translateY(6px)} to{opacity:1; transform:none}}
  .plant-panel:not([hidden]){animation:plantIn .24s ease both}

  /* ===== coral / flame 提示框、校正、合規標記 ===== */
  .kpi .v.coral{color:var(--coral)}
  .note.coral{background:#f7e7eb; border-left-color:var(--coral)} .note.coral b{color:var(--coral)}
  .note.flame{background:#fdf0e8; border-left-color:var(--flame)} .note.flame b{color:var(--flame)}
  .fix{font-size:11.5px; color:var(--flame); font-weight:600}
  .ok{color:var(--gas); font-weight:700} .bad{color:var(--flame); font-weight:700}

  /* ===== 協和：填海縮減 shrink ===== */
  .shrink{display:flex; align-items:stretch; gap:10px; margin:16px 0; flex-wrap:wrap}
  .shrink .st{flex:1; min-width:150px; background:var(--panel); border:1px solid var(--line); border-radius:10px;
    padding:14px; box-shadow:var(--shadow); position:relative}
  .shrink .st.final{border-color:var(--gas); background:var(--gas-soft)}
  .shrink .st .ph{font-size:11.5px; color:var(--ink-soft); font-weight:600}
  .shrink .st .ar{font-size:24px; font-weight:800; color:var(--steel); font-variant-numeric:tabular-nums; margin:4px 0}
  .shrink .st.final .ar{color:var(--gas)}
  .shrink .st .sub{font-size:11.5px; color:var(--ink-soft)}

  /* ===== 協和/大林：削減對照長條 cut-chart ===== */
  .cut-chart{background:var(--panel); border:1px solid var(--line); border-radius:12px;
    padding:18px 20px 14px; margin:14px 0; box-shadow:var(--shadow)}
  .cut-row{display:grid; grid-template-columns:120px 1fr 120px; align-items:center; gap:12px; margin:9px 0}
  .cut-row .cl{font-size:12.5px; font-weight:600; color:var(--ink)}
  .cut-row .cbar{position:relative; height:24px; background:#eef3f5; border-radius:6px; overflow:hidden}
  .cut-row .cbar .old{position:absolute; left:0; top:0; height:100%; background:var(--flame); border-radius:6px}
  .cut-row .cbar .new{position:absolute; left:0; top:0; height:100%; background:var(--gas); border-radius:6px}
  .cut-row .cv{font-size:12.5px; font-variant-numeric:tabular-nums; text-align:right; line-height:1.35}
  .cut-row .cv .o{color:var(--flame); text-decoration:line-through; opacity:.8}
  .cut-row .cv .arr{color:#9aa6b2; margin:0 3px}
  .cut-row .cv .ne{color:var(--gas); font-weight:700}
  .cut-leg{font-size:11.5px; color:var(--ink-soft); margin-top:8px; display:flex; gap:16px; flex-wrap:wrap}
  .cut-leg i{display:inline-block; width:11px; height:11px; border-radius:3px; margin-right:5px; vertical-align:middle}
  .cut-leg .lo{background:var(--flame)} .cut-leg .ln{background:var(--gas)}
  #plant-dalin .cut-row{grid-template-columns:120px 1fr 150px}
  @media (hover:hover){ .shrink .st{transition:transform var(--t),box-shadow var(--t),border-color var(--t)}
    .shrink .st:hover{transform:translateY(-2px); box-shadow:var(--shadow-hover); border-color:var(--gas)} }

  /* ===== 手機 ===== */
  @media(max-width:880px){
    .wrap{grid-template-columns:minmax(0,1fr)}
    .plant-tabs{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));padding:52px 16px 2px;gap:6px}
    .plant-tabs button{font-size:13.5px; padding:9px 6px}
    .plant-tabs button small{font-size:10px}
    main{padding-top:26px}
    .cut-row{grid-template-columns:1fr; gap:4px; margin:14px 0}
    .cut-row .cv{text-align:left}
    #plant-dalin .cut-row{grid-template-columns:1fr}
  }
  /* ===== 統一技術資料儀表板 ===== */
  :root{
    --paper:#f4f6f5; --panel:#fff; --ink:#17232d; --ink-soft:#536270;
    --line:#dce2e0; --rule:#cbd4d2; --radius:14px;
    --shadow:0 1px 2px rgba(20,40,50,.05),0 8px 24px rgba(20,40,50,.06);
    --shadow-hover:0 2px 5px rgba(20,40,50,.08),0 12px 28px rgba(20,40,50,.08);
  }
  body{background:var(--paper);color:var(--ink)}
  .site-toolbar{position:sticky;top:0;z-index:920;display:flex;align-items:center;min-height:72px;
    padding:10px 22px;background:rgba(244,246,245,.97);border-bottom:1px solid var(--line)}
  .site-toolbar #navToggle{flex:0 0 auto}
  #navClose{display:none}
  .wrap{grid-template-columns:280px minmax(0,1fr);max-width:1440px}
  aside{top:72px;height:calc(100vh - 72px);padding:30px 24px 60px;border-right:1px solid var(--line)}
  main{width:100%;max-width:1120px;padding:38px 52px 120px}
  main,.plant-panel,.phase-panel{min-width:0}
  .plant-panel p,.plant-panel li{text-wrap:pretty}

  .plant-tabs{display:flex;gap:8px;width:min(100%,1160px);margin:0 auto;padding:0}
  .plant-tabs button{flex:1;min-height:50px;padding:8px 10px;border-radius:11px;line-height:1.25;
    transition:background var(--t) ease-out,color var(--t) ease-out,border-color var(--t) ease-out}
  .plant-panel:not([hidden]){animation-duration:.18s;animation-timing-function:ease-out}

  .plant-hero{margin:0 0 22px;padding:28px 30px;background:var(--panel);border:1px solid var(--line);
    border-top:5px solid var(--gas);border-radius:var(--radius);box-shadow:var(--shadow)}
  .hero-kicker{font-size:12px;line-height:1.4;letter-spacing:.12em;color:var(--gas);font-weight:800}
  .plant-hero h1{margin:8px 0 6px;font-size:clamp(26px,3vw,38px);line-height:1.22;text-wrap:balance}
  .hero-subtitle{margin:0;color:var(--ink-soft);font-size:16px}
  .hero-disclaimer{margin:16px 0 0;padding:10px 12px;color:var(--ink-soft);font-size:12.5px;
    background:#faf7ef;border:1px solid #eadfc8;border-radius:8px}
  .hero-disclaimer b{color:var(--flame)}
  .hero-stats{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px;margin-top:18px}
  .hero-stat{min-width:0;padding:13px 14px;background:var(--gas-soft);border:1px solid var(--line);border-radius:10px}
  .hero-stat .value{font-size:clamp(19px,2vw,25px);line-height:1.15;color:var(--gas);font-weight:800;
    font-variant-numeric:tabular-nums;overflow-wrap:anywhere}
  .hero-stat .label{margin-top:5px;color:var(--ink-soft);font-size:11.5px;line-height:1.45}

  .phase-tabs{margin:0 0 18px;padding:5px;background:#e9eeec;border-radius:12px}
  .phase-tabs button{min-height:46px;border-color:transparent;box-shadow:none}
  .phase-panel>section,.plant-panel>section{margin:0 0 18px;padding:26px 28px;background:var(--panel);
    border:1px solid var(--line);border-radius:var(--radius);box-shadow:0 1px 2px rgba(20,40,50,.04);scroll-margin-top:94px}
  .phase-panel>section h2,.plant-panel>section h2{font-size:22px;line-height:1.35;text-wrap:balance}
  .kpis{gap:10px}
  .kpi{border-radius:10px;box-shadow:none}
  .kpi .v{font-size:23px}
  table,.tbl-scroll{border-radius:9px}
  .note{border-radius:0 9px 9px 0}
  .src{background:#f6f8f7}
  #plant-hsingta code,#plant-tunghsiao code{overflow-wrap:anywhere;word-break:break-all}

  @media(max-width:880px){
    .site-toolbar{min-height:0;gap:8px;padding:calc(8px + env(safe-area-inset-top)) 12px 8px}
    .site-toolbar #navToggle{display:inline-flex;align-items:center;justify-content:center;gap:6px;position:static;
      min-height:44px;padding:8px 12px;border-radius:10px;z-index:auto;box-shadow:none}
    #navClose{display:flex;align-items:center;justify-content:center;min-height:44px;
      margin:0 0 18px auto;border-radius:10px}
    .plant-tabs{display:flex;flex-wrap:nowrap;overflow-x:auto;gap:7px;width:auto;margin:0;padding:0 2px 2px;
      scrollbar-width:thin;overscroll-behavior-inline:contain}
    .plant-tabs button{flex:0 0 auto;min-width:105px;min-height:44px;font-size:13.5px;padding:7px 9px}
    .plant-tabs button small{font-size:10px}
    .wrap{grid-template-columns:minmax(0,1fr)}
    aside{top:0;height:100dvh;padding-top:calc(26px + env(safe-area-inset-top));transition:transform .18s ease-out}
    main{padding:20px 14px 72px}
    .plant-hero{padding:21px 18px;margin-bottom:16px}
    .hero-stats{grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}
    .phase-panel>section,.plant-panel>section{padding:21px 18px;margin-bottom:14px;scroll-margin-top:82px}
    .phase-tabs{overflow-x:auto;flex-wrap:nowrap}
    .phase-tabs button{flex:0 0 min(180px,62vw);min-height:44px}
  }
  @media(max-width:460px){
    .hero-stats{grid-template-columns:1fr}
    .plant-hero h1{font-size:26px}
  }
  @media (prefers-reduced-motion: reduce){ .plant-panel:not([hidden]){animation:none} }
</style>
</head>"""

head = head + MERGE_CSS

# ---------- body ----------
NAVBLOCKS = f"""  <div id="sidebarNav">
    <div class="nav-block on" data-nav="taichung:p1"><nav aria-label="台中一期章節">{tc_nav1}</nav></div>
    <div class="nav-block" data-nav="taichung:p2"><nav aria-label="台中二期章節">{tc_nav2}</nav></div>
    <div class="nav-block" data-nav="taichung:p3"><nav aria-label="台中機組更替章節">{tc_nav3}</nav></div>
    <div class="nav-block" data-nav="hsiehho"><nav aria-label="協和章節">{hh_nav}</nav></div>
    <div class="nav-block" data-nav="dalin"><nav aria-label="大林章節">{dl_nav}</nav></div>
    <div class="nav-block" data-nav="hsingta"><nav aria-label="興達章節">{xd_nav}</nav></div>
    <div class="nav-block" data-nav="tunghsiao"><nav aria-label="通霄章節">{tn_nav}</nav></div>
  </div>"""

TC_PANEL = f"""<section class="plant-panel" id="plant-taichung" role="tabpanel" aria-labelledby="ptab-taichung">
  {render_plant_hero("taichung")}
  <div class="phase-tabs" role="tablist" aria-label="台中計畫分頁">
    <button id="tab-p1" class="on" role="tab" aria-selected="true" tabindex="0" onclick="showSubPhase('p1')">一期<small>2 部燃氣 · 109 年</small></button>
    <button id="tab-p2" role="tab" aria-selected="false" tabindex="-1" onclick="showSubPhase('p2')">二期<small>4 部燃氣 · 114 年</small></button>
    <button id="tab-p3" role="tab" aria-selected="false" tabindex="-1" onclick="showSubPhase('p3')">機組更替<small>全程整合 · 一期→二期</small></button>
  </div>
  <div id="panel-p1" class="phase-panel on" role="tabpanel" aria-labelledby="tab-p1">{tc_p1}</div>
  <div id="panel-p2" class="phase-panel" role="tabpanel" aria-labelledby="tab-p2">{tc_p2}</div>
  <div id="panel-p3" class="phase-panel" role="tabpanel" aria-labelledby="tab-p3">{tc_p3}</div>
</section>"""

HH_PANEL = f'<section class="plant-panel" id="plant-hsiehho" role="tabpanel" aria-labelledby="ptab-hsiehho" hidden>{render_plant_hero("hsiehho")}{hh_main}</section>'
DL_PANEL = f'<section class="plant-panel" id="plant-dalin" role="tabpanel" aria-labelledby="ptab-dalin" hidden>{render_plant_hero("dalin")}{dl_main}</section>'
XD_PANEL = f'<section class="plant-panel" id="plant-hsingta" role="tabpanel" aria-labelledby="ptab-hsingta" hidden>{render_plant_hero("hsingta")}{xd_main}</section>'
TN_PANEL = f'<section class="plant-panel" id="plant-tunghsiao" role="tabpanel" aria-labelledby="ptab-tunghsiao" hidden>{render_plant_hero("tunghsiao")}{tn_main}</section>'

SCRIPT = """
<script>
  const root=document.documentElement, body=document.body;
  const PLANTS=['taichung','hsiehho','dalin','hsingta','tunghsiao'];
  const BRAND={
    taichung:['台中電廠燃氣計畫 · 環說書摘要','一期（2 部）╱二期（4 部）'],
    hsiehho:['協和電廠燃氣計畫 · 環說書摘要','燃氣機組更新改建計畫'],
    dalin:['大林電廠燃氣計畫 · 環說書摘要','燃氣機組更新改建計畫'],
    hsingta:['興達電廠燃氣計畫 · 環說書摘要','燃氣機組更新改建計畫'],
    tunghsiao:['通霄電廠燃氣計畫 · 環說書摘要','第二期更新改建計畫']
  };
  let curPlant='taichung', curSub='p1';

  function updateBrand(p){
    document.getElementById('brand').innerHTML=BRAND[p][0];
    document.getElementById('brandSub').innerHTML=BRAND[p][1];
  }
  function navKey(){ return curPlant==='taichung' ? 'taichung:'+curSub : curPlant; }
  function syncNav(){
    document.querySelectorAll('#sidebarNav .nav-block').forEach(b=>b.classList.toggle('on', b.dataset.nav===navKey()));
    body.classList.remove('nav-open');
    document.getElementById('navToggle').setAttribute('aria-expanded','false');
  }
  function keepPlantTabVisible(){
    if(!window.matchMedia('(max-width:880px)').matches) return;
    const active=document.getElementById('ptab-'+curPlant);
    if(active) requestAnimationFrame(()=>active.scrollIntoView({behavior:'auto',block:'nearest',inline:'center'}));
  }

  /* ---- 閱讀進度條 + 回到頂端 ---- */
  const prog=document.getElementById('progress'), toTop=document.getElementById('toTop');
  function onScroll(){
    const st=window.scrollY||root.scrollTop, max=root.scrollHeight-window.innerHeight;
    prog.style.width=(max>0?st/max*100:0)+'%';
    toTop.classList.toggle('show',st>400);
  }

  /* ---- scroll-spy：每次切換只觀察當前可見容器 ---- */
  let spyObs=null;
  function currentContainer(){
    return curPlant==='taichung' ? document.getElementById('panel-'+curSub)
                                 : document.getElementById('plant-'+curPlant);
  }
  function refreshSpy(){
    if(spyObs) spyObs.disconnect();
    const cont=currentContainer();
    const navBlock=document.querySelector('#sidebarNav .nav-block.on');
    if(!cont||!navBlock) return;
    const map=new Map();
    navBlock.querySelectorAll('a[href^="#"]').forEach(a=>map.set(a.getAttribute('href').slice(1),a));
    spyObs=new IntersectionObserver(es=>{
      es.forEach(e=>{ if(e.isIntersecting){
        navBlock.querySelectorAll('a').forEach(l=>l.classList.remove('active'));
        const a=map.get(e.target.id); if(a) a.classList.add('active');
      }});
    },{rootMargin:'-10% 0px -75% 0px',threshold:0});
    cont.querySelectorAll('section[id]').forEach(s=>spyObs.observe(s));
  }

  /* ---- 兩層分頁切換 ---- */
  function selectPlant(plant,opts){
    opts=opts||{};
    if(!PLANTS.includes(plant)) plant='taichung';
    curPlant=plant;
    body.dataset.theme=plant; body.dataset.plant=plant;
    PLANTS.forEach(p=>{
      const t=document.getElementById('ptab-'+p);
      t.classList.toggle('on',p===plant);
      t.setAttribute('aria-selected',p===plant?'true':'false');
      t.tabIndex=p===plant?0:-1;
      document.getElementById('plant-'+p).hidden=(p!==plant);
    });
    keepPlantTabVisible();
    updateBrand(plant);
    if(plant==='taichung'){ showSubPhase(curSub,{fromPlant:true}); }
    else { syncNav(); refreshSpy(); }
    if(!opts.noHash) writeHash();
    if(opts.scrollTop!==false) window.scrollTo({top:0,behavior:'auto'});
    onScroll();
  }
  function showSubPhase(sub,opts){
    opts=opts||{};
    if(!/^p[123]$/.test(sub)) sub='p1';
    curSub=sub;
    ['p1','p2','p3'].forEach(s=>{
      const t=document.getElementById('tab-'+s);
      t.classList.toggle('on',s===sub);
      t.setAttribute('aria-selected',s===sub?'true':'false');
      t.tabIndex=s===sub?0:-1;
      document.getElementById('panel-'+s).classList.toggle('on',s===sub);
    });
    syncNav(); refreshSpy();
    if(!opts.fromPlant){
      if(!opts.noHash) writeHash();
      if(opts.scrollTop!==false) window.scrollTo({top:0,behavior:'auto'});
      onScroll();
    }
  }
  window.selectPlant=selectPlant; window.showSubPhase=showSubPhase;

  /* ---- hash 路由 #<plant>/<sub?>/<section?> ---- */
  function writeHash(section){
    let h='#'+curPlant;
    if(curPlant==='taichung') h+='/'+curSub;
    if(section) h+='/'+section;
    try{history.replaceState(null,'',h)}catch(e){}
  }
  function applyHash(){
    const parts=decodeURIComponent(location.hash.slice(1)).split('/').filter(Boolean);
    if(!parts.length){ selectPlant('taichung',{noHash:true,scrollTop:false}); return; }
    let plant=PLANTS.includes(parts[0])?parts[0]:'taichung';
    let sub='p1', sec=null;
    if(plant==='taichung'){
      if(/^p[123]$/.test(parts[1]||'')){ sub=parts[1]; sec=parts[2]||null; }
      else if(parts[1]){ sec=parts[1]; const c=sec.slice(3,4);
        sub = c==='a'?'p1' : c==='s'?'p2' : c==='m'?'p3' : 'p1'; }
      curSub=sub;
      selectPlant('taichung',{noHash:true,scrollTop:false});
      showSubPhase(sub,{noHash:true,scrollTop:false,fromPlant:true});
    } else {
      sec=parts[1]||null;
      selectPlant(plant,{noHash:true,scrollTop:false});
    }
    if(sec){ const el=document.getElementById(sec); if(el) requestAnimationFrame(()=>el.scrollIntoView({block:'start'})); }
  }
  window.addEventListener('hashchange',applyHash);

  /* ---- 側欄連結：捲動並記錄章節 ---- */
  document.querySelectorAll('#sidebarNav a[href^="#"]').forEach(a=>{
    a.addEventListener('click',e=>{
      const id=a.getAttribute('href').slice(1), el=document.getElementById(id);
      if(!el) return;
      e.preventDefault();
      el.scrollIntoView({behavior:'smooth',block:'start'});
      writeHash(id);
      body.classList.remove('nav-open');
      document.getElementById('navToggle').setAttribute('aria-expanded','false');
    });
  });

  /* ---- 表格加上橫向捲動容器 ---- */
  document.querySelectorAll('main table').forEach(t=>{
    if(t.closest('.tbl-scroll')) return;
    const w=document.createElement('div'); w.className='tbl-scroll';
    t.parentNode.insertBefore(w,t); w.appendChild(t);
  });

  /* ---- 台中子分頁鍵盤操作 ---- */
  const subtabs=['p1','p2','p3'].map(s=>document.getElementById('tab-'+s));
  document.querySelector('#plant-taichung .phase-tabs').addEventListener('keydown',e=>{
    const cur=subtabs.indexOf(document.activeElement); if(cur<0) return;
    let n=cur;
    if(e.key==='ArrowRight'||e.key==='ArrowDown') n=(cur+1)%3;
    else if(e.key==='ArrowLeft'||e.key==='ArrowUp') n=(cur+2)%3;
    else if(e.key==='Home') n=0; else if(e.key==='End') n=2; else return;
    e.preventDefault(); showSubPhase(['p1','p2','p3'][n]); subtabs[n].focus();
  });
  /* ---- 頂層電廠分頁鍵盤操作 ---- */
  const planttabs=PLANTS.map(p=>document.getElementById('ptab-'+p));
  document.querySelector('.plant-tabs').addEventListener('keydown',e=>{
    const cur=planttabs.indexOf(document.activeElement); if(cur<0) return;
    let n=cur;
    if(e.key==='ArrowRight'||e.key==='ArrowDown') n=(cur+1)%PLANTS.length;
    else if(e.key==='ArrowLeft'||e.key==='ArrowUp') n=(cur+PLANTS.length-1)%PLANTS.length;
    else if(e.key==='Home') n=0; else if(e.key==='End') n=PLANTS.length-1; else return;
    e.preventDefault(); selectPlant(PLANTS[n],{scrollTop:false}); planttabs[n].focus();
  });

  /* ---- 時序圖：依燃氣圓點自動標註累計部數 N/6 ---- */
  document.querySelectorAll('.tl-gas').forEach(g=>{
    if(g.querySelector('.gn')) return;
    const total=g.querySelectorAll('.dot').length, on=g.querySelectorAll('.dot.on').length;
    const s=document.createElement('span'); s.className='gn';
    s.innerHTML=on+'<i>/'+total+'</i>'; g.insertBefore(s,g.firstChild);
  });

  /* ---- 手機目錄抽屜 ---- */
  const navToggle=document.getElementById('navToggle');
  const navClose=document.getElementById('navClose');
  function setNavOpen(open,restoreFocus=true){
    body.classList.toggle('nav-open',open);
    navToggle.setAttribute('aria-expanded',open?'true':'false');
    if(open) navClose.focus();
    else if(restoreFocus) navToggle.focus();
  }
  navToggle.onclick=()=>setNavOpen(!body.classList.contains('nav-open'));
  navClose.onclick=()=>setNavOpen(false);
  document.addEventListener('click',e=>{
    if(body.classList.contains('nav-open') && !e.target.closest('aside') && !e.target.closest('#navToggle')){
      setNavOpen(false,false);
    }
  });
  document.addEventListener('keydown',e=>{
    if(e.key==='Escape' && body.classList.contains('nav-open')) setNavOpen(false);
  });

  window.addEventListener('scroll',onScroll,{passive:true});
  window.addEventListener('resize',onScroll,{passive:true});
  window.addEventListener('resize',keepPlantTabVisible,{passive:true});
  toTop.onclick=()=>window.scrollTo({top:0,behavior:'smooth'});

  /* ---- 初始化 ---- */
  applyHash(); onScroll();
</script>
</body>
</html>"""

BODY = f"""<body data-plant="taichung" data-theme="taichung">
<a class="skip" href="#mainContent">跳至內容</a>
<div id="progress"></div>
<div class="site-toolbar">
<button id="navToggle" class="ctrl-btn" aria-expanded="false" aria-controls="chapterDrawer">☰ 目錄</button>
<button id="toTop" title="回到頂端" aria-label="回到頂端">↑</button>
<div class="plant-tabs" role="tablist" aria-label="電廠選擇">
  <button id="ptab-taichung" class="on" role="tab" aria-selected="true" tabindex="0" onclick="selectPlant('taichung')">台中<small>燃氣一二期</small></button>
  <button id="ptab-hsiehho" role="tab" aria-selected="false" tabindex="-1" onclick="selectPlant('hsiehho')">協和<small>更新改建</small></button>
  <button id="ptab-dalin" role="tab" aria-selected="false" tabindex="-1" onclick="selectPlant('dalin')">大林<small>燃氣計劃</small></button>
  <button id="ptab-hsingta" role="tab" aria-selected="false" tabindex="-1" onclick="selectPlant('hsingta')">興達<small>更新改建</small></button>
  <button id="ptab-tunghsiao" role="tab" aria-selected="false" tabindex="-1" onclick="selectPlant('tunghsiao')">通霄<small>第二期更新</small></button>
</div>
</div>
<div class="wrap">
<aside id="chapterDrawer" aria-label="章節導覽">
  <button id="navClose" class="ctrl-btn" aria-label="關閉章節導覽">× 關閉</button>
  <div class="brand" id="brand">台中電廠燃氣計畫 · 環說書摘要</div>
  <div class="brand-sub" id="brandSub">一期（2 部）╱二期（4 部）</div>
{NAVBLOCKS}
</aside>
<main id="mainContent" tabindex="-1">
{TC_PANEL}
{HH_PANEL}
{DL_PANEL}
{XD_PANEL}
{TN_PANEL}
</main>
</div>{SCRIPT}"""

os.makedirs(OUT_DIR, exist_ok=True)
with open(OUT, "w", encoding="utf-8") as f:
    f.write(head + "\n" + BODY)

if XD_OUT:
    os.makedirs(os.path.dirname(XD_OUT), exist_ok=True)
    with open(XD_OUT, "w", encoding="utf-8") as f:
        f.write(xd)

os.makedirs(os.path.dirname(XD_DEPLOY_OUT), exist_ok=True)
with open(XD_DEPLOY_OUT, "w", encoding="utf-8") as f:
    f.write(xd)

if TN_OUT:
    os.makedirs(os.path.dirname(TN_OUT), exist_ok=True)
    with open(TN_OUT, "w", encoding="utf-8") as f:
        f.write(tn)

os.makedirs(os.path.dirname(TN_DEPLOY_OUT), exist_ok=True)
with open(TN_DEPLOY_OUT, "w", encoding="utf-8") as f:
    f.write(tn)

print("WROTE", OUT, os.path.getsize(OUT), "bytes")
if XD_OUT:
    print("WROTE", XD_OUT, os.path.getsize(XD_OUT), "bytes")
print("WROTE", XD_DEPLOY_OUT, os.path.getsize(XD_DEPLOY_OUT), "bytes")
if TN_OUT:
    print("WROTE", TN_OUT, os.path.getsize(TN_OUT), "bytes")
print("WROTE", TN_DEPLOY_OUT, os.path.getsize(TN_DEPLOY_OUT), "bytes")
