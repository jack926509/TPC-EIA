#!/usr/bin/env python3
"""產生『環評資料：總覽對照』與獨立『歷年資料：空氣污染物／燃料使用量』之 CSS、DOM 與互動腳本。"""

from __future__ import annotations

import html
import json
from typing import Any, Dict


HIST_EMBED_COLS = {
    "emissions": ["year_ad", "period_type", "period_value", "plant_id", "unit_id", "scope_level",
                  "pollutant_id", "metric", "value_numeric", "value_display", "unit", "value_status",
                  "basis", "conditions", "source_id", "source_ref", "notes"],
    "fuels": ["year_ad", "period_type", "period_value", "plant_id", "unit_id", "scope_level",
              "fuel_id", "value_numeric", "value_display", "unit", "value_status",
              "generation_mwh", "capacity_factor_pct", "basis", "source_id", "source_ref", "notes"],
}


def _compact_history(bundle: Dict[str, Any]) -> Dict[str, Any]:
    """歷年紀錄改為欄式表格內嵌（省略重複鍵名與前端未使用之 id），前端載入時還原。"""
    hist = dict(bundle["history"])
    for key, cols in HIST_EMBED_COLS.items():
        hist[key] = {"cols": cols, "rows": [[rec.get(c) for c in cols] for rec in bundle["history"][key]]}
    return {**bundle, "history": hist}


def serialize_db_json(bundle: Dict[str, Any]) -> str:
    """安全序列化內嵌於 <script type="application/json"> 的資料庫 JSON（確定性排序）。"""
    raw = json.dumps(bundle, ensure_ascii=False, separators=(",", ":"), sort_keys=True)
    return raw.replace("</", "<\\/").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")


DB_CSS = """
  /* ===== 全站兩層式極簡導覽列與視覺系統優化 ===== */
  :root{
    --paper:#f5f7f6; --panel:#ffffff; --ink:#15222c; --ink-soft:#52616e;
    --line:#e1e6e4; --rule:#cbd4d2; --radius:12px;
    --shadow:0 1px 2px rgba(15,23,42,.04),0 4px 14px rgba(15,23,42,.04);
    --shadow-hover:0 2px 6px rgba(15,23,42,.07),0 10px 22px rgba(15,23,42,.06);
  }
  body[data-theme="db"]{ --gas:#2f4858; --gas-soft:#edf2f4; --gas-dark:#1f3340; --ring:#2f4858 }
  body[data-theme="history"]{ --gas:#1e3a5f; --gas-soft:#ebf0f6; --gas-dark:#152a45; --ring:#1e3a5f }
  body[data-theme="hsingta2"]{ --gas:#9b5426; --gas-soft:#f9ede6; --gas-dark:#733c18; --ring:#9b5426 }
  body{background:var(--paper);color:var(--ink)}

  /* 雙層輕量頂部導覽 */
  .site-toolbar{position:sticky;top:0;z-index:920;display:flex;flex-direction:column;align-items:stretch;
    min-height:0;padding:0;background:#ffffff;border-bottom:1px solid var(--line)}
  .toolbar-top{display:flex;align-items:center;justify-content:space-between;gap:16px;
    width:min(100%,1440px);margin:0 auto;padding:8px 24px;min-height:54px}
  .toolbar-brand{display:flex;align-items:center;gap:14px;min-width:0}
  .site-title{font-size:15px;font-weight:800;color:#15222c;letter-spacing:.02em;white-space:nowrap}
  .domain-switch{display:inline-flex;gap:3px;padding:3px;background:#edf1f0;border-radius:10px;border:1px solid #dde3e1}
  .domain-switch button{min-height:36px;padding:6px 16px;border:0;border-radius:7px;background:transparent;
    color:#4c5c69;font:inherit;font-size:13.5px;font-weight:800;cursor:pointer;white-space:nowrap;
    transition:background .15s ease-out,color .15s ease-out}
  .domain-switch button.on{background:#ffffff;color:#15222c;box-shadow:0 1px 3px rgba(15,23,42,.10)}
  .domain-switch button[data-domain="history"].on{color:#1e3a5f}
  .toolbar-scope-note{font-size:12px;color:var(--ink-soft);white-space:nowrap}

  /* 第二層：輕量底線分頁列（環評 / 歷年各自獨立顯示） */
  .toolbar-sub{background:#f8fafa;border-top:1px solid var(--line)}
  .toolbar-sub[hidden]{display:none}
  .toolbar-sub-inner{display:flex;align-items:center;gap:8px;width:min(100%,1440px);margin:0 auto;padding:0 24px}
  .plant-tabs,.history-tabs{display:flex;align-items:stretch;gap:4px;flex:1;min-width:0;width:auto;margin:0;padding:0;
    overflow-x:auto;flex-wrap:nowrap;scrollbar-width:thin;overscroll-behavior-inline:contain}
  .plant-tabs button,.history-tabs button{flex:0 0 auto;min-height:44px;padding:8px 14px;border:0;
    border-bottom:2.5px solid transparent;border-radius:0;background:transparent;color:#4f5f6d;
    font:inherit;font-size:14px;font-weight:700;cursor:pointer;line-height:1.25;white-space:nowrap;
    box-shadow:none;transition:color .15s ease-out,border-color .15s ease-out,background .15s ease-out}
  .plant-tabs button small,.history-tabs button small{display:inline;font-size:11px;font-weight:600;
    color:#80909d;margin-left:5px}
  .plant-tabs button.on,.history-tabs button.on{background:transparent;color:var(--gas);
    border-bottom-color:var(--gas);box-shadow:none}
  .plant-tabs button.on small,.history-tabs button.on small{color:var(--gas);opacity:.85}
  @media (hover:hover){
    .plant-tabs button:hover,.history-tabs button:hover{color:var(--gas);background:rgba(15,23,42,.025)}
    .plant-tabs button.on:hover,.history-tabs button.on:hover{color:var(--gas)}
  }
  .sub-divider{flex:0 0 1px;width:1px;height:20px;background:#d6dedc;align-self:center;margin:0 4px}
  .tag-review-mini{display:inline-block;padding:1px 6px;margin-left:5px;border-radius:999px;
    background:#f9ede6;color:#9b5426;font-size:10.5px;font-weight:800;vertical-align:1px}

  /* 版面統一全寬：側邊目錄改為按需展開的浮動抽屜，絕不壓縮主內容閱讀寬度 */
  body[data-layout="wide"] aside,
  body[data-layout="wide"] #navToggle{display:none !important}
  body[data-layout="wide"] .wrap,
  body[data-layout="sidebar"] .wrap{grid-template-columns:minmax(0,1fr);max-width:1440px}
  body[data-layout="wide"] main{max-width:1360px;margin:0 auto;padding:28px 28px 96px}
  body[data-layout="sidebar"] main{max-width:1240px;margin:0 auto;padding:28px 32px 104px}
  body[data-layout="sidebar"] .phase-panel>section,
  body[data-layout="sidebar"] .plant-panel>section{scroll-margin-top:118px}
  body[data-layout="sidebar"] #navToggle{display:inline-flex;align-items:center;justify-content:center;gap:6px;
    position:static;flex:0 0 auto;min-height:36px;padding:6px 12px;border-radius:8px;
    border:1px solid var(--rule);background:#ffffff;color:#203440;font:inherit;font-size:13px;font-weight:700;
    cursor:pointer;white-space:nowrap;box-shadow:none;z-index:auto}
  body[data-layout="sidebar"] #navToggle:hover{border-color:var(--gas);color:var(--gas)}
  aside{position:fixed;left:0;top:101px;bottom:0;width:280px;max-width:84vw;height:auto;z-index:930;
    padding:18px 20px 48px;background:#ffffff;border-right:1px solid var(--line);overflow-y:auto;
    box-shadow:0 8px 30px rgba(15,23,42,.12);transform:translateX(-105%);visibility:hidden;
    transition:transform .18s ease-out,visibility .18s ease-out}
  body.nav-open aside{transform:translateX(0);visibility:visible}
  #navClose{display:flex;align-items:center;justify-content:center;min-height:40px;padding:6px 12px;
    margin:0 0 14px auto;border-radius:8px;border:1px solid var(--rule);background:#f5f7f6;
    color:var(--ink);font:inherit;font-size:13px;font-weight:700;cursor:pointer}
  #navClose:hover{background:#e7ecea}
  #drawerScrim{position:fixed;inset:0;z-index:925;background:rgba(15,23,42,.22);opacity:0;
    pointer-events:none;transition:opacity .18s ease-out}
  body.nav-open #drawerScrim{opacity:1;pointer-events:auto}
  #plant-hsingta2 code{overflow-wrap:anywhere;word-break:break-all}

  .ws-panel[hidden]{display:none}
  .db-hero{margin:0 0 20px;padding:24px 28px;background:var(--panel);border:1px solid var(--line);
    border-left:4px solid var(--gas);border-radius:var(--radius);box-shadow:var(--shadow)}
  .db-hero .hero-kicker{font-size:12px;font-weight:800;color:var(--gas);letter-spacing:.06em}
  .db-hero h1{margin:6px 0 6px;font-size:clamp(22px,2.4vw,30px);line-height:1.25;text-wrap:balance;color:var(--ink)}
  .db-hero .hero-subtitle{margin:0;color:var(--ink-soft);font-size:14.5px;line-height:1.65;text-wrap:pretty;max-width:960px}
  .db-kpis{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px;margin-top:18px}
  .db-kpi{padding:14px 16px;background:var(--gas-soft);border:1px solid var(--line);border-radius:10px}
  .db-kpi .v{font-size:21px;font-weight:800;color:var(--gas-dark);font-variant-numeric:tabular-nums;line-height:1.2}
  .db-kpi .l{font-size:12px;color:var(--ink-soft);margin-top:4px;line-height:1.4}

  /* 內頁次分頁列（輕量膠囊切換） */
  .subtab-bar{display:flex;gap:6px;flex-wrap:wrap;padding:5px;margin:0 0 18px;background:#ebefef;
    border-radius:11px;border:1px solid var(--line)}
  .subtab-bar button{flex:0 0 auto;min-height:44px;padding:8px 15px;border-radius:8px;border:0;
    background:transparent;color:#445462;font:inherit;font-size:13.5px;font-weight:700;cursor:pointer;
    transition:background .15s ease-out,color .15s ease-out}
  .subtab-bar button.on{background:#ffffff;color:var(--gas-dark);box-shadow:0 1px 3px rgba(15,23,42,.10)}
  @media (hover:hover){
    .subtab-bar button:not(.on):hover{background:rgba(255,255,255,.65);color:var(--ink)}
  }

  /* 卡片與篩選列 */
  .db-card{background:var(--panel);border:1px solid var(--line);border-radius:var(--radius);
    padding:22px 24px;margin:0 0 18px;box-shadow:var(--shadow)}
  .db-card h2{margin:0 0 6px;font-size:19px;color:var(--ink);line-height:1.35;text-wrap:balance}
  .db-card-sub{margin:0 0 16px;font-size:13.5px;color:var(--ink-soft);line-height:1.6;text-wrap:pretty}
  .filter-bar{display:grid;grid-template-columns:2fr repeat(3,minmax(130px,1fr)) auto;gap:10px;align-items:end}
  .filter-bar-hist{display:grid;grid-template-columns:repeat(5,minmax(130px,1fr));gap:10px;align-items:end}
  .f-field label{display:block;font-size:12px;font-weight:700;color:var(--ink-soft);margin-bottom:5px}
  .f-field input,.f-field select{width:100%;min-height:44px;padding:8px 12px;border:1px solid var(--rule);
    border-radius:8px;background:#fff;color:var(--ink);font:inherit;font-size:14px}
  .f-field input:focus,.f-field select:focus{outline:2px solid var(--gas);outline-offset:1px;border-color:var(--gas)}
  .btn-reset{min-height:44px;padding:8px 14px;border-radius:8px;border:1px solid var(--rule);background:#f5f7f6;
    color:var(--ink);font:inherit;font-size:13.5px;font-weight:700;cursor:pointer;white-space:nowrap}
  .btn-reset:hover{background:#e7ecea}
  .quick-chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:12px;align-items:center}
  .quick-chips span{font-size:12px;color:var(--ink-soft);font-weight:700;margin-right:2px}
  .q-chip{min-height:36px;padding:4px 12px;border-radius:999px;border:1px solid var(--line);background:#f7f9f8;
    color:#2f4858;font:inherit;font-size:12.5px;font-weight:700;cursor:pointer}
  .q-chip:hover{background:#e7eff2;border-color:#2f4858}
  .result-meta{display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;
    margin:14px 0 10px;font-size:13px;color:var(--ink-soft)}
  .result-meta b{color:var(--ink);font-variant-numeric:tabular-nums}

  /* 表格系統 */
  .db-table{width:100%;border-collapse:collapse;font-size:13.5px;min-width:860px}
  .db-table th{background:#293c49;color:#fff;padding:11px 12px;text-align:left;font-weight:700;white-space:nowrap}
  body[data-theme="history"] .db-table th{background:#1e3a5f}
  body[data-theme="history"] #mainContent{width:100%;min-width:0}
  /* 新複循環機組專頁 */
  .nu-banner{display:flex;flex-wrap:wrap;align-items:center;gap:10px 16px;margin:14px 0 12px;padding:10px 14px;border-left:4px solid #9a3412;border-radius:8px;background:#fdf3ef;color:#5c2410;font-size:13px;line-height:1.65}
  .nu-banner p{flex:1 1 360px;margin:0}
  .nu-go{min-height:36px;padding:6px 12px;border:1px solid #9a3412;border-radius:8px;background:#fff;color:#9a3412;font:inherit;font-size:13px;font-weight:700;cursor:pointer;white-space:nowrap}
  .nu-go:hover{background:#9a3412;color:#fff}
  td.nu-flag{background:#fdf3ef}
  .db-table.pivot td.nu-flag.partial{background:#fdf3ef}
  .nu-mark{margin-left:3px;color:#9a3412;font-weight:800;text-decoration:none}
  .nu-mark:hover{text-decoration:underline}
  #ws-history-newunits{min-width:0;max-width:100%}
  #ws-history-newunits .db-card h3{margin:14px 0 6px;font-size:14.5px;color:#1e3a5f}
  .nu-callout{margin:0 0 16px;padding:12px 14px;border-left:4px solid #c9a227;border-radius:8px;background:#fffaf0;color:#4d4325;font-size:13.5px;line-height:1.7}
  .nu-table{min-width:980px}
  .nu-table th,.nu-detail th,.nu-check th{white-space:nowrap}
  .nu-table th.nu-grp,.nu-detail th.nu-grp{text-align:center;border-bottom:1px solid rgba(255,255,255,.35)}
  body[data-theme="history"] .db-table th.nu-fc-h{background:#7a5a00}
  .nu-table td.nu-fc{background:#fffaf0}
  .nu-table td:first-child b,.nu-detail td.nu-unit b,.nu-check td:first-child b{white-space:nowrap}
  .nu-table .nu-plant{display:block;font-size:11.5px;color:var(--ink-soft);font-weight:600}
  .nu-basis{font-size:12.5px;color:var(--ink-soft)}
  .nu-ratio{color:#9a3412}
  .nu-permit{display:inline-block;padding:2px 8px;border-radius:999px;font-size:12px;font-weight:700;white-space:nowrap}
  .nu-permit.ok{background:#e6f4ea;color:#1e6b34}
  .nu-permit.mid{background:#e8f0fb;color:#1e3a5f}
  .nu-permit.pending{background:#fdecea;color:#9a3412}
  .nu-detail{min-width:820px}
  .nu-detail td.nu-unit{vertical-align:top;background:#fff;border-right:1px solid var(--line)}
  .nu-tag{margin-left:6px;padding:0 5px;border-radius:4px;background:#fff4d6;color:#7a5a00;font-size:11px;font-weight:700}
  .nu-check{min-width:720px}
  .nu-st{display:inline-block;padding:1px 8px;border-radius:999px;font-size:12px;font-weight:700}
  .nu-st.ok{background:#e6f4ea;color:#1e6b34}
  .nu-st.diff{background:#fdecea;color:#9a3412}
  .nu-st.na{background:#eef2f6;color:#5b6b7b}
  .nu-legend{display:flex;gap:16px;margin:2px 0 10px;font-size:12.5px;color:var(--ink-soft)}
  .nu-legend i{display:inline-block;width:14px;height:10px;margin-right:6px;border-radius:2px;vertical-align:middle}
  .nu-legend i.dec,.nu-bar.dec{background:#9a3412}
  .nu-legend i.mon,.nu-bar.mon{background:#1e3a5f}
  .nu-bars{display:flex;flex-direction:column;gap:12px}
  .nu-bar-row{display:grid;grid-template-columns:110px minmax(0,1fr);gap:10px;align-items:center}
  .nu-bar-label{font-weight:700;font-size:13.5px}
  .nu-bar-track{display:flex;flex-direction:column;gap:3px;min-width:0;padding-right:78px}
  .nu-bar{position:relative;height:16px;border-radius:3px;min-width:2px}
  .nu-bar span{position:absolute;left:calc(100% + 6px);top:-1px;font-size:12px;font-weight:700;color:var(--ink);white-space:nowrap;font-variant-numeric:tabular-nums}
  .nu-notes ul{margin:0;padding-left:20px;font-size:13.5px;line-height:1.75}
  .nu-src{margin:12px 0 0;font-size:12.5px;color:var(--ink-soft);word-break:break-all}
  @media (max-width:640px){ .nu-bar-row{grid-template-columns:1fr;gap:4px} }
  #ws-history-emissions,#ws-history-fuels,#ws-history-plants,#ws-history-emissions .db-card,#ws-history-fuels .db-card,#emContent,#fuelContent{min-width:0;max-width:100%}
  #emContent .tbl-scroll,#fuelContent .tbl-scroll{max-width:100%;overflow-x:auto;-webkit-overflow-scrolling:touch}
  .db-table.pivot th{color:#fff}
  .pivot-legend{display:flex;flex-wrap:wrap;gap:6px 16px;margin:4px 0 6px;color:var(--ink-soft);font-size:12.5px}
  .pivot-legend b{display:inline-block;min-width:22px;padding:0 4px;margin-right:4px;border-radius:4px;background:#eef2f6;color:#1e3a5f;text-align:center}
  .pivot-legend b.lg-nu{background:#fdf3ef;color:#9a3412}
  .pivot-legend b.lg-partial{background:#fff4d6;color:#7a5a00}
  .pivot-legend b.lg-note{text-decoration:underline dotted #8a9aab;text-underline-offset:3px;background:transparent}
  .pivot-legend .lg-tip{margin-left:auto;font-weight:600;color:#1e3a5f}
  .db-table.pivot td.partial{background:#fffaf0}
  .db-table.pivot th.partial{background:#7a5a00}
  .db-table.pivot tr.row-first td{border-top:2px solid #cfd8e3}
  .area-chips{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:6px}
  .area-chip{display:inline-flex;align-items:center;gap:6px;min-height:36px;padding:6px 14px;border:1px solid var(--line);border-radius:999px;background:#fff;color:var(--ink);font:inherit;font-size:14px;font-weight:600;cursor:pointer}
  .area-chip span{font-size:12px;color:var(--ink-soft);font-weight:700}
  .area-chip.on{background:#1e3a5f;border-color:#1e3a5f;color:#fff}
  .area-chip.on span{color:#cfdcec}
  .inv-area{display:flex;align-items:baseline;gap:8px;margin:22px 0 10px;font-size:17px;color:#1e3a5f}
  .inv-area small{font-size:12px;font-weight:700;color:var(--ink-soft)}
  .inv-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:12px}
  .inv-card{display:flex;flex-direction:column;gap:10px;padding:16px;border:1px solid var(--line);border-radius:12px;background:#fff}
  .inv-card header{display:flex;justify-content:space-between;align-items:flex-start;gap:8px}
  .inv-card h4{margin:0;font-size:16px;color:var(--ink)}
  .fuel-tags{display:flex;flex-wrap:wrap;gap:4px;justify-content:flex-end}
  .fuel-tag{padding:2px 8px;border-radius:999px;font-size:11.5px;font-weight:700;background:#eef2f6;color:#1e3a5f;white-space:nowrap}
  .fuel-tag.f-coal{background:#ece8e3;color:#4a3f35}
  .fuel-tag.f-lng{background:#e3f0f4;color:#1f5866}
  .fuel-tag.f-heavy_oil,.fuel-tag.f-oil,.fuel-tag.f-diesel{background:#f5ecdf;color:#7a4f16}
  .inv-meta{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin:0}
  .inv-meta div{padding:8px;border-radius:8px;background:#f5f7f9}
  .inv-meta dt{font-size:11.5px;color:var(--ink-soft)}
  .inv-meta dd{margin:2px 0 0;font-weight:700;font-variant-numeric:tabular-nums;font-size:13.5px}
  .inv-units summary{cursor:pointer;font-size:13px;font-weight:700;color:#1e3a5f}
  .inv-units table{width:100%;margin-top:6px;border-collapse:collapse;font-size:12.5px}
  .inv-units th,.inv-units td{padding:4px 6px;border-bottom:1px solid var(--line);text-align:left}
  .inv-units td.num{font-variant-numeric:tabular-nums}
  .inv-units small{margin-left:4px;padding:0 4px;border-radius:4px;background:#fff4d6;color:#7a5a00;font-size:10.5px}
  .inv-note{margin:0;padding:8px 10px;border-left:3px solid #c9a227;background:#fffaf0;font-size:12.5px;line-height:1.6;color:#4d4325}
  .inv-actions{display:flex;gap:8px;margin-top:auto}
  .inv-actions button{flex:1;min-height:38px;border:1px solid #1e3a5f;border-radius:8px;background:#fff;color:#1e3a5f;font:inherit;font-size:13.5px;font-weight:700;cursor:pointer}
  .inv-actions button:hover{background:#1e3a5f;color:#fff}
  .inv-meta dd{white-space:nowrap}
  @media (max-width:640px){
    .pivot-legend .lg-tip{margin-left:0} .inv-grid{grid-template-columns:1fr}
    #ws-history-emissions .db-kpis,#ws-history-fuels .db-kpis,#ws-history-plants .db-kpis,#ws-history-newunits .db-kpis{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}
    #ws-history-emissions .db-kpi .v,#ws-history-fuels .db-kpi .v,#ws-history-plants .db-kpi .v,#ws-history-newunits .db-kpi .v{font-size:18px}
  }
  .pivot-hint{margin:4px 0 12px;color:var(--ink-soft);font-size:13px}
  .pivot-title{display:flex;align-items:baseline;gap:10px;margin:18px 0 8px;font-size:16px;color:#1e3a5f}
  .pivot-title span{font-size:12.5px;font-weight:600;color:var(--ink-soft)}
  .db-table.pivot{font-variant-numeric:tabular-nums;white-space:nowrap}
  .db-table.pivot th small{display:block;font-size:10.5px;font-weight:600;opacity:.85}
  .db-table.pivot td,.db-table.pivot th{padding:6px 9px;font-size:13px}
  .db-table.pivot .sticky{position:sticky;left:0;z-index:1;background:#fff}
  .db-table.pivot .sticky2{position:sticky;left:52px;z-index:1;background:#fff;border-right:1px solid var(--line)}
  .db-table.pivot th.sticky,.db-table.pivot th.sticky2{background:#1e3a5f;z-index:2}
  .db-table.pivot tr.row-total td{font-weight:700;background:#f3f6fa}
  .db-table.pivot td.has-note{text-decoration:underline dotted #8a9aab;text-underline-offset:3px}
  .db-table td{border-bottom:1px solid var(--line);padding:11px 12px;vertical-align:top;line-height:1.5}
  .db-table tr:last-child td{border-bottom:0}
  .db-table tr:hover td{background:#f8faf9}
  .db-table .num{font-variant-numeric:tabular-nums;font-weight:700;color:var(--ink)}
  .db-table .muted-val{color:#7a8895;font-style:italic}

  .db-matrix{width:100%;border-collapse:collapse;font-size:13px;min-width:1020px}
  .db-matrix th{background:#293c49;color:#fff;padding:11px 10px;text-align:left;vertical-align:top}
  .db-matrix th.sticky-col,.db-matrix td.sticky-col{position:sticky;left:0;z-index:2;min-width:155px}
  .db-matrix th.sticky-col{background:#1d2e39}
  .db-matrix td.sticky-col{background:#f6f8f7;font-weight:800;color:#1d2e39;border-right:1px solid var(--line)}
  .db-matrix td{border-bottom:1px solid var(--line);border-right:1px solid #edf0ef;padding:10px;vertical-align:top;line-height:1.45;min-width:128px}
  .db-matrix tr:last-child td{border-bottom:0}
  .m-val{font-weight:800;color:var(--ink);font-variant-numeric:tabular-nums;display:block;margin-bottom:4px}
  .m-val.is-none{font-weight:500;color:#7a8895;font-style:italic}
  .m-meta{font-size:11.5px;color:var(--ink-soft);display:block;margin-top:4px}

  .badge{display:inline-block;padding:2px 8px;border-radius:999px;font-size:11.5px;font-weight:700;line-height:1.4;white-space:nowrap}
  .b-commit{background:#e5f3ee;color:#0f6e54}
  .b-contract{background:#e2f0f5;color:#0a6e8a}
  .b-cap{background:#fbf0e2;color:#8c5218}
  .b-proposed{background:#f9ede6;color:#9b5426}
  .b-estimate{background:#eef2f4;color:#43515d}
  .b-permit{background:#f2eaf7;color:#5f4478}
  .b-review{background:#fff0e6;color:#9b5426;border:1px solid #e6c3a8;margin-left:4px}
  .plant-dot{display:inline-block;width:8px;height:8px;border-radius:50%;margin-right:6px;vertical-align:middle}
  .jump-link{display:inline-block;margin-top:4px;font-size:12px;color:#2f4858;font-weight:700;text-decoration:underline;cursor:pointer;background:none;border:0;padding:0;font-family:inherit}

  /* 歷年獨立區域：圖表、電廠清冊與空狀態 */
  .chart-wrap{background:#fbfcfc;border:1px solid var(--line);border-radius:10px;padding:16px;margin:14px 0;overflow-x:auto}
  .chart-wrap svg{display:block;width:100%;max-width:980px;height:auto;margin:0 auto}
  .chart-legend{display:flex;gap:16px;flex-wrap:wrap;font-size:12.5px;color:var(--ink-soft);margin-top:8px}
  .chart-legend i{display:inline-block;width:14px;height:3px;vertical-align:middle;margin-right:6px}
  .empty-state{padding:24px 22px;background:#f8fafc;border:1px dashed #c7d3e0;border-radius:12px;margin:16px 0 4px}
  .empty-state h3{margin:0 0 8px;font-size:16px;color:#1e3a5f}
  .empty-state p{margin:0 0 10px;font-size:13.5px;color:var(--ink-soft);line-height:1.65;text-wrap:pretty}
  .region-grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px;margin-top:14px}
  .region-box{background:#fff;border:1px solid var(--line);border-radius:10px;padding:12px 14px}
  .region-box .rk{font-size:11.5px;font-weight:800;color:#1e3a5f;margin-bottom:6px}
  .region-box .rv{font-size:13px;color:var(--ink);line-height:1.65}

  @media(max-width:1080px){
    .filter-bar{grid-template-columns:1fr 1fr}
    .filter-bar-hist{grid-template-columns:repeat(2,minmax(0,1fr))}
    .region-grid{grid-template-columns:repeat(2,minmax(0,1fr))}
  }
  @media(max-width:880px){
    .toolbar-top{padding:calc(8px + env(safe-area-inset-top)) 14px 8px;min-height:48px;gap:10px}
    .site-title{font-size:14px}
    .toolbar-scope-note{display:none}
    .domain-switch button{padding:6px 12px;font-size:13px}
    .toolbar-sub-inner{padding:0 12px;gap:6px}
    .plant-tabs button,.history-tabs button{min-width:auto;padding:8px 11px;font-size:13.5px}
    .plant-tabs button small,.history-tabs button small{display:none}
    body[data-layout="wide"] main,body[data-layout="sidebar"] main{padding:18px 14px 72px}
    aside{top:0;padding-top:calc(20px + env(safe-area-inset-top))}
    .db-hero{padding:18px 16px}
    .db-kpis{grid-template-columns:repeat(2,minmax(0,1fr))}
    .subtab-bar{flex-wrap:nowrap;overflow-x:auto;scrollbar-width:thin}
    .filter-bar,.filter-bar-hist{grid-template-columns:1fr}
    .db-card{padding:16px 14px}
  }
  @media(max-width:460px){
    .db-kpis,.region-grid{grid-template-columns:1fr}
    .site-title{display:none}
    .domain-switch{width:100%}
    .domain-switch button{flex:1}
  }
"""


# ---------------------------------------------------------------------------
# 新燃氣複循環機組專頁（含預估值，與歷年實績分開；伺服端產生靜態 HTML）
# ---------------------------------------------------------------------------

def _esc(v: Any) -> str:
    return html.escape("" if v is None else str(v), quote=True)


def _fmt_t(v: Any, digits: int = 3) -> str:
    if v is None:
        return '<span class="muted-val">—</span>'
    if v == 0:
        return "0"
    return f"{v:,.{digits}f}"


def _roc_date(iso: Any) -> str:
    if not iso or len(str(iso)) < 10:
        return "—"
    y, m, d = str(iso)[:10].split("-")
    return f"{int(y) - 1911}.{m}.{d}"


def _new_units_panel(hist: Dict[str, Any]) -> str:
    doc = hist.get("new_units") or {}
    units = doc.get("units") or []
    if not units:
        return ""
    recs = doc.get("records") or []
    labels = doc.get("basis_labels") or {}
    plants = {p["id"]: p for p in hist["catalog"]["plants"]}
    by_unit: Dict[str, list] = {u["key"]: [] for u in units}
    for r in recs:
        by_unit.setdefault(r["unit_key"], []).append(r)
    for rows in by_unit.values():
        rows.sort(key=lambda r: (r["year_ad"], r["quarter"]))

    def s(rows, key):
        vals = [r[key] for r in rows if r.get(key) is not None]
        return round(sum(vals), 3) if vals else None

    latest_year = max(r["year_ad"] for r in recs)
    roc = latest_year - 1911
    actual_q = [r for r in recs if r["year_ad"] == latest_year and not r["is_forecast"]]
    max_q = max((r["quarter"] for r in actual_q), default=0)
    dec_nox = s(actual_q, "declared_nox_t") or 0
    mon_nox = s(actual_q, "monitored_nox_t") or 0
    n_by_plant: Dict[str, int] = {}
    for u in units:
        n_by_plant[u["plant_id"]] = n_by_plant.get(u["plant_id"], 0) + 1
    plant_mix = "、".join(f"{plants.get(pid, {}).get('short_name', pid)} {n}" for pid, n in n_by_plant.items())

    # 一、各機組概況
    summary_rows = []
    bar_rows = []
    bar_max = max((s([r for r in by_unit[u["key"]] if r["year_ad"] == latest_year and not r["is_forecast"]], "declared_nox_t") or 0)
                  for u in units) or 1
    for u in units:
        rows = by_unit[u["key"]]
        yr = [r for r in rows if r["year_ad"] == latest_year]
        act = [r for r in yr if not r["is_forecast"]]
        d_pm, d_nox = s(act, "declared_pm_t"), s(act, "declared_nox_t")
        m_pm, m_nox = s(act, "monitored_pm_t"), s(act, "monitored_nox_t")
        y_d_nox, y_m_nox = s(yr, "declared_nox_t"), s(yr, "monitored_nox_t")
        bases = []
        for r in yr:
            b = labels.get(r["declared_basis"], r["declared_basis"])
            if b not in bases:
                bases.append(b)
        ratio = (d_nox / m_nox) if (d_nox and m_nox) else None
        ratio_html = f"{ratio:,.1f} 倍" if ratio and abs(ratio - 1) > 0.005 else "相同"
        permit_cls = {"permitted": "ok", "permitted_mid_year": "mid", "pending": "pending"}.get(u["permit_status"], "")
        summary_rows.append(
            f'<tr><td><b>{_esc(u["label"])}</b><small class="nu-plant">{_esc(plants.get(u["plant_id"], {}).get("name", ""))}</small></td>'
            f'<td><span class="nu-permit {permit_cls}">{_esc(u["permit"])}</span></td>'
            f'<td class="nu-basis">{"<br>".join(_esc(b) for b in bases)}</td>'
            f'<td class="num">{_fmt_t(d_pm)}</td><td class="num">{_fmt_t(d_nox, 1)}</td>'
            f'<td class="num">{_fmt_t(m_pm)}</td><td class="num">{_fmt_t(m_nox, 1)}</td>'
            f'<td class="num nu-ratio">{ratio_html}</td>'
            f'<td class="num nu-fc">{_fmt_t(y_d_nox, 1)}</td><td class="num nu-fc">{_fmt_t(y_m_nox, 1)}</td></tr>'
        )
        w_d = 100 * (d_nox or 0) / bar_max
        w_m = 100 * (m_nox or 0) / bar_max
        bar_rows.append(
            f'<div class="nu-bar-row"><div class="nu-bar-label">{_esc(u["label"])}</div><div class="nu-bar-track">'
            f'<div class="nu-bar dec" style="width:{w_d:.2f}%"><span>{_fmt_t(d_nox, 1)}</span></div>'
            f'<div class="nu-bar mon" style="width:{max(w_m, 0.4):.2f}%"><span>{_fmt_t(m_nox, 1)}</span></div>'
            f'</div></div>'
        )

    # 二、季別明細
    detail_rows = []
    for u in units:
        rows = by_unit[u["key"]]
        for i, r in enumerate(rows):
            per = f'{r["year_ad"] - 1911} 年 Q{r["quarter"]}'
            tag = '<small class="nu-tag">預估</small>' if r["is_forecast"] else ""
            first = ' class="row-first"' if i == 0 else ""
            cls_fc = " partial" if r["is_forecast"] else ""
            unit_cell = f'<td class="nu-unit" rowspan="{len(rows)}"><b>{_esc(u["label"])}</b></td>' if i == 0 else ""
            detail_rows.append(
                f'<tr{first}>{unit_cell}<td class="{cls_fc.strip()}">{per}{tag}</td>'
                f'<td class="nu-basis{cls_fc}">{_esc(labels.get(r["declared_basis"], r["declared_basis"]))}</td>'
                f'<td class="num{cls_fc}">{_fmt_t(r["gas_knm3"], 0)}</td>'
                f'<td class="num{cls_fc}">{_fmt_t(r["declared_pm_t"])}</td><td class="num{cls_fc}">{_fmt_t(r["declared_nox_t"])}</td>'
                f'<td class="num{cls_fc}">{_fmt_t(r["monitored_pm_t"])}</td><td class="num{cls_fc}">{_fmt_t(r["monitored_nox_t"])}</td></tr>'
            )

    # 三、與歷年年報表核對（申報量 vs historical_emissions 之 emission_ton）
    hist_val: Dict[tuple, Any] = {}
    for r in hist["emissions"]:
        if r.get("metric") == "emission_ton" and r.get("unit_id") and r.get("pollutant_id") in ("pm", "nox"):
            hist_val[(r["unit_id"], r["year_ad"], r["pollutant_id"])] = r
    check_rows = []
    n_ok = n_diff = 0
    for u in units:
        rows = by_unit[u["key"]]
        for y in sorted({r["year_ad"] for r in rows}):
            act = [r for r in rows if r["year_ad"] == y and not r["is_forecast"]]
            if not act:
                continue
            qs = sorted(r["quarter"] for r in act)
            span = f'{y - 1911} 年 Q{qs[0]}–Q{qs[-1]}' if len(qs) > 1 else f'{y - 1911} 年 Q{qs[0]}'
            for pol, key, name in (("pm", "declared_pm_t", "粒狀物"), ("nox", "declared_nox_t", "氮氧化物")):
                mine = s(act, key)
                h = hist_val.get((u["unit_id"], y, pol))
                hv = h.get("value_numeric") if h else None
                if hv is None:
                    status = '<span class="nu-st na">年報表無此值</span>'
                    diff = "—"
                else:
                    d = (mine or 0) - hv
                    tol = max(0.05, abs(hv) * 0.001)
                    if abs(d) <= tol:
                        status = '<span class="nu-st ok">一致</span>'; n_ok += 1
                    else:
                        status = '<span class="nu-st diff">不一致</span>'; n_diff += 1
                    diff = "0" if abs(d) < 0.005 else f"{d:+,.2f}"
                check_rows.append(
                    f'<tr><td><b>{_esc(u["label"])}</b></td><td>{span}</td><td>{name}</td>'
                    f'<td class="num">{_fmt_t(mine)}</td><td class="num">{_fmt_t(hv)}</td><td class="num">{diff}</td><td>{status}</td></tr>'
                )

    coef = doc.get("coefficients") or {}
    coef_items = "".join(
        f'<li><b>{_esc(c.get("note", k))}</b>：粒狀物 {c.get("pm")}、氮氧化物 {c.get("nox")} {_esc(c.get("unit", ""))}</li>'
        for k, c in coef.items()
    )
    notes_html = "".join(f"<li>{_esc(n).replace(chr(10), '<br>')}</li>" for n in doc.get("notes", []))
    src = doc.get("source") or {}
    ratio_all = (dec_nox / mon_nox) if mon_nox else None

    return f"""
<section class="ws-panel" id="ws-history-newunits" role="tabpanel" aria-labelledby="htab-newunits" hidden>
  <header class="db-hero">
    <div class="hero-kicker">歷年資料 · 新燃氣複循環機組</div>
    <h1>興達、台中新複循環機組排放量：申報與監測係數估算</h1>
    <p class="hero-subtitle">新機組取得操作許可前，須以公告係數申報排放量，數值會明顯高於實際排放。本頁並列「申報量」與「以實際監(檢)測係數估算量」，並列出 {roc} 年第 4 季預估值。</p>
    <div class="db-kpis">
      <div class="db-kpi"><div class="v">{len(units)} 部</div><div class="l">新燃氣複循環機組（{_esc(plant_mix)}）</div></div>
      <div class="db-kpi"><div class="v">{dec_nox:,.0f} 公噸</div><div class="l">{roc} 年 Q1–Q{max_q} NOx 申報量合計</div></div>
      <div class="db-kpi"><div class="v">{mon_nox:,.0f} 公噸</div><div class="l">同期以監(檢)測係數估算{f"（約為申報量 1/{ratio_all:,.0f}）" if ratio_all else ""}</div></div>
      <div class="db-kpi"><div class="v">{_roc_date(src.get("prepared_on"))}</div><div class="l">原表製表日期</div></div>
    </div>
  </header>

  <p class="nu-callout"><b>判讀提醒：</b>本頁含第 4 季「預估」值與「以監(檢)測係數估算」之推估值，僅供內部對照，<b>不併入歷年實績</b>。「歷年空氣污染物」頁仍以年報表之申報值為準。</p>

  <div class="db-card">
    <h2>各機組 {roc} 年概況</h2>
    <p class="db-card-sub">申報量與估算量之 Q1–Q{max_q} 為實績；「全年（含預估）」加計第 4 季預估值。單位：公噸。</p>
    <div class="tbl-scroll">
      <table class="db-table nu-table">
        <thead>
          <tr><th rowspan="2">機組</th><th rowspan="2">操作許可</th><th rowspan="2">申報係數</th>
              <th colspan="2" class="nu-grp">申報量 Q1–Q{max_q}</th><th colspan="2" class="nu-grp">監測係數估算 Q1–Q{max_q}</th>
              <th rowspan="2">NOx 申報／估算</th><th colspan="2" class="nu-grp nu-fc-h">{roc} 年全年 NOx（含預估）</th></tr>
          <tr><th>粒狀物</th><th>NOx</th><th>粒狀物</th><th>NOx</th><th class="nu-fc-h">申報</th><th class="nu-fc-h">估算</th></tr>
        </thead>
        <tbody>{"".join(summary_rows)}</tbody>
      </table>
    </div>
  </div>

  <div class="db-card">
    <h2>NOx 申報量與估算量比較（{roc} 年 Q1–Q{max_q}）</h2>
    <p class="db-card-sub">同一機組上下兩條：上為申報量，下為以監(檢)測係數估算量。單位：公噸。</p>
    <div class="nu-legend"><span><i class="dec"></i>申報量</span><span><i class="mon"></i>監測係數估算量</span></div>
    <div class="nu-bars">{"".join(bar_rows)}</div>
  </div>

  <div class="db-card">
    <h2>季別明細</h2>
    <p class="db-card-sub">黃底為預估季別。天然氣用量單位為千立方公尺，排放量單位為公噸。</p>
    <div class="tbl-scroll">
      <table class="db-table pivot nu-detail">
        <thead>
          <tr><th rowspan="2">機組</th><th rowspan="2">期別</th><th rowspan="2">申報係數</th><th rowspan="2">天然氣用量</th>
              <th colspan="2" class="nu-grp">申報量</th><th colspan="2" class="nu-grp">監測係數估算量</th></tr>
          <tr><th>粒狀物</th><th>NOx</th><th>粒狀物</th><th>NOx</th></tr>
        </thead>
        <tbody>{"".join(detail_rows)}</tbody>
      </table>
    </div>
  </div>

  <div class="db-card">
    <h2>與歷年年報表核對</h2>
    <p class="db-card-sub">將本表申報量（實績季別加總）與「歷年空氣污染物」所收年報表數值比對：一致 {n_ok} 項、不一致 {n_diff} 項。不一致者請以承辦確認之版本為準。</p>
    <div class="tbl-scroll">
      <table class="db-table nu-check">
        <thead><tr><th>機組</th><th>期間</th><th>污染物</th><th>本表申報量</th><th>年報表</th><th>差值</th><th>結果</th></tr></thead>
        <tbody>{"".join(check_rows)}</tbody>
      </table>
    </div>
  </div>

  <div class="db-card nu-notes">
    <h2>原表註記與係數</h2>
    <ul>{notes_html}</ul>
    <h3>排放係數</h3>
    <ul>{coef_items}</ul>
    <p class="nu-src">資料來源：{_esc(src.get("title"))}（檔名「{_esc(src.get("file_name"))}」，SHA-256 {_esc((src.get("sha256") or "")[:12])}…）</p>
  </div>
</section>"""


def render_db_panels(bundle: Dict[str, Any]) -> str:
    """輸出『環評總覽對照』與完全獨立之『歷年空氣污染物／歷年燃料使用量』DOM 與內嵌資料。"""
    eia = bundle["eia"]
    hist = bundle["history"]
    eia_counts = {
        "plants": len(eia["catalog"]["plants"]),
        "projects": len(eia["catalog"]["projects"]),
        "records": len(eia["records"]),
        "sources": len(eia["catalog"]["sources"]),
    }
    hist_counts = {
        "plants": len(hist["catalog"]["plants"]),
        "units": len(hist["catalog"]["units"]),
        "emissions": len(hist["emissions"]),
        "fuels": len(hist["fuels"]),
    }
    _plants = hist["catalog"]["plants"]
    _units = [u for u in hist["catalog"]["units"] if u.get("scope_level") == "unit"]
    _em_years = sorted({r["year_ad"] for r in hist["emissions"]}) or [0]
    _fu_years = sorted({r["year_ad"] for r in hist["fuels"]}) or [0]
    _partial = sorted({r["year_ad"] for r in hist["emissions"] + hist["fuels"] if r.get("period_type") != "year"})
    hist_info = {
        "main": sum(1 for p in _plants if p.get("region") != "離島"),
        "island": sum(1 for p in _plants if p.get("region") == "離島"),
        "units": len(_units),
        "em_range": f"{_em_years[0] - 1911}–{_em_years[-1] - 1911}",
        "fu_range": f"{_fu_years[0] - 1911}–{_fu_years[-1] - 1911}",
        "partial": "、".join(f"{y - 1911} 年" for y in _partial) or "無",
        "fuel_kinds": len({r["fuel_id"] for r in hist["fuels"]}),
    }
    embedded_json = serialize_db_json(_compact_history(bundle))
    new_units_html = _new_units_panel(hist)

    return f'''<section class="ws-panel" id="ws-eia-overview" role="tabpanel" aria-labelledby="ptab-overview">
  <header class="db-hero">
    <div class="hero-kicker">環評資料 · 各電廠計畫總覽</div>
    <h1>各電廠環評條件查詢與對照</h1>
    <p class="hero-subtitle">依各廠環境影響說明書與專審原文整理，涵蓋台中（一期、二期）、協和、大林、興達（一期、二期）及通霄二期之燃料需求、空氣污染物、甲醛、氨氣（溢氨）、溫室氣體、用水及溫排水條件；各項數值均標註原文件性質及 PDF 頁碼。</p>
    <div class="db-kpis">
      <div class="db-kpi"><div class="v">{eia_counts["plants"]} 廠 / {eia_counts["projects"]} 案</div><div class="l">台中一二期、協和、大林、興達一二期、通霄二期</div></div>
      <div class="db-kpi"><div class="v">{eia_counts["records"]} 筆</div><div class="l">依環評原文核對之結構化條件項目</div></div>
      <div class="db-kpi"><div class="v">{eia_counts["sources"]} 份</div><div class="l">具 SHA-256 雜湊與頁碼標記之來源文件</div></div>
      <div class="db-kpi"><div class="v">獨立建檔</div><div class="l">與全公司歷年實際排放／燃料資料完全分流</div></div>
    </div>
  </header>

  <div class="subtab-bar" id="dbSubtabs" role="tablist" aria-label="環評資料分類分頁">
    <button id="dbtab-matrix" class="on" role="tab" aria-selected="true" tabindex="0" data-dbtab="matrix">各廠環評對照表</button>
    <button id="dbtab-special" role="tab" aria-selected="false" tabindex="-1" data-dbtab="special">甲醛與氨氣（溢氨）</button>
    <button id="dbtab-fuel" role="tab" aria-selected="false" tabindex="-1" data-dbtab="fuel">燃料與溫室氣體</button>
    <button id="dbtab-air" role="tab" aria-selected="false" tabindex="-1" data-dbtab="air">傳統空污與總量管制</button>
    <button id="dbtab-water" role="tab" aria-selected="false" tabindex="-1" data-dbtab="water">用水與溫排水</button>
    <button id="dbtab-all" role="tab" aria-selected="false" tabindex="-1" data-dbtab="all">全部項目查詢</button>
  </div>

  <div id="dbMatrixView" class="db-card">
    <h2>各電廠環評計畫主要條件對照表</h2>
    <p class="db-card-sub">並列七項環評案之裝置容量、天然氣需求量、NOx／粒狀物／SOx、氨氣（溢氨）、甲醛、溫室氣體及用水條件；「審查中」與「文件推估」均分開標註，不與已核定承諾混稱。</p>
    <div class="tbl-scroll" id="dbMatrixContainer"></div>
  </div>

  <div id="dbListView" class="db-card" hidden>
    <h2 id="dbListTitle">環評條件明細查詢</h2>
    <div class="filter-bar">
      <div class="f-field">
        <label for="dbSearch">關鍵字查詢（可輸入甲醛、NH3、溢氨、天然氣、CO2e 等）</label>
        <input id="dbSearch" type="search" placeholder="輸入關鍵字，例如：甲醛、溢氨、5 ppm、大林、興達二期">
      </div>
      <div class="f-field">
        <label for="dbPlantFilter">電廠／計畫</label>
        <select id="dbPlantFilter"></select>
      </div>
      <div class="f-field">
        <label for="dbNatureFilter">數值性質</label>
        <select id="dbNatureFilter"></select>
      </div>
      <div class="f-field">
        <label for="dbStatusFilter">審查狀態</label>
        <select id="dbStatusFilter">
          <option value="ALL">全部狀態</option>
          <option value="approved">已核定／既有環說書</option>
          <option value="under_review">審查中（送審／專審）</option>
        </select>
      </div>
      <button type="button" class="btn-reset" id="dbResetBtn">重設條件</button>
    </div>
    <div class="quick-chips" aria-label="常用查詢項目">
      <span>常用項目：</span>
      <button type="button" class="q-chip" data-q="甲醛">甲醛</button>
      <button type="button" class="q-chip" data-q="溢氨">氨氣／溢氨</button>
      <button type="button" class="q-chip" data-q="天然氣">天然氣需求量</button>
      <button type="button" class="q-chip" data-q="NOx">NOx 限值與年量</button>
      <button type="button" class="q-chip" data-q="CO2e">溫室氣體</button>
      <button type="button" class="q-chip" data-q="興達二期">興達二期</button>
    </div>
    <div class="result-meta" id="dbResultMeta"></div>
    <div class="tbl-scroll" id="dbListContainer"></div>
  </div>
</section>

<section class="ws-panel" id="ws-history-emissions" role="tabpanel" aria-labelledby="htab-emissions" hidden>
  <header class="db-hero">
    <div class="hero-kicker">歷年資料 · 內部空氣污染物年報表</div>
    <h1>歷年空氣污染物排放量、濃度及排放強度</h1>
    <p class="hero-subtitle">彙整各電廠與機組之粒狀污染物、硫氧化物、氮氧化物實際排放，民國 {hist_info["em_range"]} 年（{hist_info["partial"]}為 1–9 月累計）。NOx 採未乘 0.69 之數值；與環評資料分開管理、互不混用。</p>
    <div class="db-kpis">
      <div class="db-kpi"><div class="v">{hist_counts["plants"]} 座</div><div class="l">電廠（本島 {hist_info["main"]}、離島 {hist_info["island"]}）</div></div>
      <div class="db-kpi"><div class="v">{hist_info["units"]} 部</div><div class="l">個別機組（另含機組群組合計）</div></div>
      <div class="db-kpi"><div class="v">民國 {hist_info["em_range"]}</div><div class="l">涵蓋年度</div></div>
      <div class="db-kpi"><div class="v">{hist_counts["emissions"]:,} 筆</div><div class="l">排放量、濃度、排放強度紀錄</div></div>
    </div>
  </header>

  <div class="subtab-bar" id="emMetricTabs" role="tablist" aria-label="歷年空氣污染物項目分頁">
    <button id="emtab-emission_ton" class="on" role="tab" aria-selected="true" tabindex="0" data-metric="emission_ton">年排放量</button>
    <button id="emtab-concentration" role="tab" aria-selected="false" tabindex="-1" data-metric="concentration">排放濃度</button>
    <button id="emtab-intensity" role="tab" aria-selected="false" tabindex="-1" data-metric="intensity">排放強度</button>
  </div>

  <div class="db-card">
    <div class="filter-bar-hist">
      <div class="f-field">
        <label for="emRegionFilter">區域</label>
        <select id="emRegionFilter"></select>
      </div>
      <div class="f-field">
        <label for="emPlantFilter">電廠</label>
        <select id="emPlantFilter"></select>
      </div>
      <div class="f-field">
        <label for="emScopeFilter">統計層級（全廠／個別機組）</label>
        <select id="emScopeFilter"></select>
      </div>
      <div class="f-field">
        <label for="emPollutantFilter">污染物項目</label>
        <select id="emPollutantFilter"></select>
      </div>
      <div class="f-field">
        <label for="emRangeFilter">年度範圍</label>
        <select id="emRangeFilter">
          <option value="ALL">全部年度</option>
          <option value="10">近 10 年</option>
          <option value="5">近 5 年</option>
        </select>
      </div>
    </div>
    <div id="emContent"></div>
  </div>
</section>

<section class="ws-panel" id="ws-history-fuels" role="tabpanel" aria-labelledby="htab-fuels" hidden>
  <header class="db-hero">
    <div class="hero-kicker">歷年資料 · 用煤量、天然氣用量與機組燃料統計</div>
    <h1>歷年燃料使用量（各電廠及機組）</h1>
    <p class="hero-subtitle">全廠燃煤與天然氣用量自民國 104 年起；個別機組燃料使用量自 114 年報表起。各廠燃煤依向地方政府申報之基準（到達基、乾基、氣乾基）呈現，原表註明僅供內參，跨廠加總前請先確認基準。</p>
    <div class="db-kpis">
      <div class="db-kpi"><div class="v">{hist_counts["plants"]} 座</div><div class="l">電廠（本島 {hist_info["main"]}、離島 {hist_info["island"]}）</div></div>
      <div class="db-kpi"><div class="v">{hist_info["fuel_kinds"]} 類</div><div class="l">燃料別（燃煤、天然氣、重油、柴油等）</div></div>
      <div class="db-kpi"><div class="v">民國 {hist_info["fu_range"]}</div><div class="l">涵蓋年度</div></div>
      <div class="db-kpi"><div class="v">{hist_counts["fuels"]:,} 筆</div><div class="l">燃料使用量紀錄</div></div>
    </div>
  </header>

  <div class="subtab-bar" id="fuelScopeTabs" role="tablist" aria-label="歷年燃料統計層級分頁">
    <button id="fueltab-ALL" class="on" role="tab" aria-selected="true" tabindex="0" data-scope="ALL">全部層級</button>
    <button id="fueltab-plant" role="tab" aria-selected="false" tabindex="-1" data-scope="plant">全廠合計</button>
    <button id="fueltab-unit" role="tab" aria-selected="false" tabindex="-1" data-scope="unit">個別機組</button>
  </div>

  <div class="db-card">
    <div class="filter-bar-hist">
      <div class="f-field">
        <label for="fuelRegionFilter">區域</label>
        <select id="fuelRegionFilter"></select>
      </div>
      <div class="f-field">
        <label for="fuelPlantFilter">電廠</label>
        <select id="fuelPlantFilter"></select>
      </div>
      <div class="f-field">
        <label for="fuelUnitFilter">個別機組</label>
        <select id="fuelUnitFilter"></select>
      </div>
      <div class="f-field">
        <label for="fuelTypeFilter">燃料種類</label>
        <select id="fuelTypeFilter"></select>
      </div>
      <div class="f-field">
        <label for="fuelRangeFilter">年度範圍</label>
        <select id="fuelRangeFilter">
          <option value="ALL">全部年度</option>
          <option value="10">近 10 年</option>
          <option value="5">近 5 年</option>
        </select>
      </div>
    </div>
    <div id="fuelContent"></div>
  </div>
</section>
<section class="ws-panel" id="ws-history-plants" role="tabpanel" aria-labelledby="htab-plants" hidden>
  <header class="db-hero">
    <div class="hero-kicker">歷年資料 · 收錄範圍</div>
    <h1>收錄電廠與機組</h1>
    <p class="hero-subtitle">列出歷年資料已收錄之電廠、機組、燃料別與資料年度，以及各廠之判讀注意事項。點選「看排放」或「看燃料」可直接帶入該廠查詢。</p>
    <div class="db-kpis">
      <div class="db-kpi"><div class="v">{hist_info["main"]} 座</div><div class="l">本島電廠（北、中、南部）</div></div>
      <div class="db-kpi"><div class="v">{hist_info["island"]} 座</div><div class="l">離島電廠（金門、馬祖、澎湖、臺東）</div></div>
      <div class="db-kpi"><div class="v">{hist_info["units"]} 部</div><div class="l">個別機組</div></div>
      <div class="db-kpi"><div class="v">民國 {hist_info["em_range"]}</div><div class="l">排放資料年度</div></div>
    </div>
  </header>
  <div class="db-card">
    <div class="area-chips" id="plantAreaChips" role="group" aria-label="依地區篩選電廠"></div>
    <div id="plantInventory"></div>
  </div>
</section>{new_units_html}
<script id="tpcDbData" type="application/json">{embedded_json}</script>'''


DB_SCRIPT = """
  /* ==== 資料庫模組（環評資料與歷年資料完全獨立） ==== */
  const DB = JSON.parse(document.getElementById('tpcDbData').textContent);
  const EIA_DB = DB.eia;
  const HIST_DB = DB.history;
  /* 歷年紀錄以欄式（cols/rows）內嵌以縮小檔案，載入時還原為物件 */
  ['emissions','fuels'].forEach(k=>{
    const t = HIST_DB[k];
    if(t && !Array.isArray(t)) HIST_DB[k] = t.rows.map(r=>Object.fromEntries(t.cols.map((c,i)=>[c,r[i]])));
  });

  const NATURE_META = {
    eia_commitment: {label:'環評承諾', cls:'b-commit'},
    contract_guarantee: {label:'採購保證值', cls:'b-contract'},
    cap_limit: {label:'總量管制線', cls:'b-cap'},
    alert_trigger: {label:'警戒條件', cls:'b-cap'},
    proposed_limit: {label:'送審擬採', cls:'b-proposed'},
    permit_limit: {label:'操作許可', cls:'b-permit'},
    eia_estimate: {label:'文件推估', cls:'b-estimate'},
    design_assumption: {label:'設計／計算假設', cls:'b-estimate'}
  };
  const CAT_LABELS = {
    fuel:'燃料與規模',
    air_criteria:'傳統空污',
    air_special:'甲醛與氨氣',
    ghg:'溫室氣體',
    cap_control:'總量與警戒',
    water:'用水與溫排水'
  };
  const BASIS_LABELS = {
    cems:'CEMS 連續自動監測',
    stack_test:'定期檢測',
    fee_declaration:'空污費申報',
    sustainability_report:'永續報告書',
    energy_admin:'能源署公開統計',
    internal_report:'內部統計報表'
  };

  /* 環評專用字典 */
  const eiaPlantMap = Object.fromEntries(EIA_DB.catalog.plants.map(p=>[p.id,p]));
  const eiaProjectMap = Object.fromEntries(EIA_DB.catalog.projects.map(p=>[p.id,p]));
  const eiaUnitMap = Object.fromEntries(EIA_DB.catalog.units.map(u=>[u.id,u]));
  const eiaPollutantMap = Object.fromEntries(EIA_DB.catalog.pollutants.map(p=>[p.id,p]));
  const eiaFuelMap = Object.fromEntries(EIA_DB.catalog.fuels.map(f=>[f.id,f]));
  const eiaSourceMap = Object.fromEntries(EIA_DB.catalog.sources.map(s=>[s.id,s]));

  /* 歷年專用字典（獨立於環評） */
  const histPlantMap = Object.fromEntries(HIST_DB.catalog.plants.map(p=>[p.id,p]));
  /* 新複循環機組：取得操作許可前以公告係數申報之「機組×年度」，於歷年排放量／排放強度加註並連到專頁 */
  const NU_FLAG = {};
  const NU_PLANT_YEARS = {};
  ((HIST_DB.new_units||{}).records||[]).forEach(r=>{
    if(r.is_forecast || r.declared_basis==='monitored') return;
    const u = ((HIST_DB.new_units.units)||[]).find(x=>x.key===r.unit_key);
    if(!u) return;
    const k = u.unit_id+'|'+r.year_ad;
    if(!NU_FLAG[k]) NU_FLAG[k] = {label:u.label, plant_id:u.plant_id, dec:0, mon:0};
    NU_FLAG[k].dec += r.declared_nox_t||0; NU_FLAG[k].mon += r.monitored_nox_t||0;
    NU_PLANT_YEARS[u.plant_id+'|'+r.year_ad] = true;
  });
  const NU_METRICS = {emission_ton:true, intensity:true};
  const NU_POLS = {pm:true, nox:true};  /* 原表僅就粒狀物、NOx 以公告係數申報；SOx 申報為 0 */
  function nuFlag(r){
    if(!r || !NU_METRICS[r.metric] || !NU_POLS[r.pollutant_id] || r.unit_id==='ALL' || r.scope_level!=='unit') return null;
    const f = NU_FLAG[r.unit_id+'|'+r.year_ad];
    return (f && f.dec>0) ? f : null;
  }
  function nuNote(f){
    return '新機組取得操作許可前以公告係數申報，高於實際排放；同期 NOx 以監(檢)測係數估算約 '
      + f.mon.toLocaleString('zh-TW',{maximumFractionDigits:1})+' 公噸（申報 '+f.dec.toLocaleString('zh-TW',{maximumFractionDigits:1})+' 公噸），詳見「新複循環機組」頁';
  }
  const NU_LINK = '<a href="#history/newunits" class="nu-mark" title="前往「新複循環機組」頁" onclick="selectHistoryView(\\'newunits\\');return false">※</a>';
  function nuBanner(rows){
    const flagged = rows.filter(nuFlag);
    const aggs = rows.filter(r=>NU_METRICS[r.metric] && NU_POLS[r.pollutant_id] && (r.unit_id==='ALL' || r.scope_level!=='unit') && NU_PLANT_YEARS[r.plant_id+'|'+r.year_ad]);
    if(!flagged.length && !aggs.length) return '';
    const names = Array.from(new Set(flagged.map(r=>NU_FLAG[r.unit_id+'|'+r.year_ad].label+'（'+(r.year_ad-1911)+' 年）')));
    const byPlant = {};
    aggs.forEach(r=>{ (byPlant[r.plant_id] = byPlant[r.plant_id] || new Set()).add(r.year_ad-1911); });
    const plants = Object.keys(byPlant).map(pid=>(histPlantMap[pid]||{}).short_name+'（'+Array.from(byPlant[pid]).sort().join('、')+' 年）');
    let msg = '<b>※ 新機組以公告係數申報：</b>';
    if(names.length) msg += '標示 ※ 之粒狀物與 NOx 數值（'+esc(names.join('、'))+'）為取得操作許可前以公告係數申報之量，明顯高於實際排放。';
    if(plants.length) msg += esc(plants.join('、'))+'的全廠及燃氣機組合計，也含有這些申報量。';
    return '<div class="nu-banner"><p>'+msg+'</p><button type="button" class="nu-go" onclick="selectHistoryView(\\'newunits\\')">看申報與監測係數估算對照 →</button></div>';
  }
  const histUnitMap = Object.fromEntries(HIST_DB.catalog.units.map(u=>[u.id,u]));
  const histPollutantMap = Object.fromEntries(HIST_DB.catalog.pollutants.map(p=>[p.id,p]));
  const histFuelMap = Object.fromEntries(HIST_DB.catalog.fuels.map(f=>[f.id,f]));

  function esc(s){
    return String(s==null?'':s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
  }
  function natureBadge(code){
    const m = NATURE_META[code] || {label:code, cls:'b-estimate'};
    return '<span class="badge '+m.cls+'">'+esc(m.label)+'</span>';
  }
  function reviewBadge(status){
    return status==='under_review' ? '<span class="badge b-review">審查中</span>' : '';
  }

  /* ---- 環評總覽與對照 ---- */
  let curDbTab = 'matrix';
  let curEmMetric = 'emission_ton';
  let curFuelScope = 'ALL';

  function buildSearchHaystack(rec){
    const plant = eiaPlantMap[rec.plant_id] || {};
    const proj = eiaProjectMap[rec.project_id] || {};
    const unit = eiaUnitMap[rec.unit_id] || {};
    const pol = eiaPollutantMap[rec.item_id] || {};
    const fuel = eiaFuelMap[rec.item_id] || {};
    const nat = NATURE_META[rec.value_nature] || {};
    const parts = [
      plant.name, plant.short_name, proj.name, proj.full_name, unit.name,
      rec.item_id, rec.item_label, rec.value_display, rec.unit, rec.conditions,
      rec.source_ref, rec.notes, nat.label, CAT_LABELS[rec.category],
      ...(pol.aliases || []), ...(fuel.aliases || [])
    ];
    return parts.filter(Boolean).join(' ').toLowerCase();
  }
  const EIA_INDEXED = EIA_DB.records.map(r=>({rec:r, hay:buildSearchHaystack(r)}));

  const MATRIX_ROWS = [
    {label:'裝置容量與部數', match:r=>r.item_id==='capacity'},
    {label:'天然氣小時需求', match:r=>r.item_id==='lng' && r.metric==='fuel_rate'},
    {label:'天然氣年需求（體積）', match:r=>r.item_id==='lng' && r.metric==='fuel_consumption' && r.unit==='m³/年'},
    {label:'NOx 排放濃度', match:r=>r.item_id==='nox' && r.metric==='concentration'},
    {label:'NOx 年排放量', match:r=>r.item_id==='nox' && r.metric==='annual_emission' && r.scope_level!=='plant'},
    {label:'粒狀污染物（PM）', match:r=>r.item_id==='pm' && r.metric==='annual_emission'},
    {label:'硫氧化物（SOx）', match:r=>r.item_id==='sox' && r.metric==='annual_emission'},
    {label:'氨氣／溢氨（NH₃）', match:r=>r.item_id==='nh3'},
    {label:'甲醛（HCHO）', match:r=>r.item_id==='hcho'},
    {label:'溫室氣體（CO₂e）', match:r=>r.item_id==='co2e'},
    {label:'用水與溫排水', match:r=>r.item_id==='water_intake'}
  ];

  function renderMatrix(){
    const projects = EIA_DB.catalog.projects;
    let html = '<table class="db-matrix"><thead><tr><th class="sticky-col">項目</th>';
    projects.forEach(p=>{
      const pl = eiaPlantMap[p.plant_id] || {};
      html += '<th><span class="plant-dot" style="background:'+esc(pl.theme_color||'#2f4858')+'"></span>'
           + esc(p.name) + reviewBadge(p.review_status)
           + '<div style="font-size:11px;font-weight:500;opacity:.85;margin-top:3px">'
           + '<a href="'+esc(p.eia_hash)+'" style="color:#fff;text-decoration:underline">檢視摘要</a></div></th>';
    });
    html += '</tr></thead><tbody>';
    MATRIX_ROWS.forEach(row=>{
      html += '<tr><td class="sticky-col">'+esc(row.label)+'</td>';
      projects.forEach(p=>{
        const hits = EIA_DB.records.filter(r=>r.project_id===p.id && row.match(r));
        if(!hits.length){
          html += '<td><span class="m-val is-none">—</span></td>';
          return;
        }
        html += '<td>';
        hits.forEach((h,i)=>{
          if(i>0) html += '<hr style="border:0;border-top:1px dashed #dce2e0;margin:6px 0">';
          const isNone = (h.value_status==='not_listed'||h.value_status==='not_applicable');
          html += '<span class="m-val'+(isNone?' is-none':'')+'">'+esc(h.value_display)+'</span>';
          html += natureBadge(h.value_nature);
          html += '<span class="m-meta">'+esc(h.source_ref)+'</span>';
        });
        html += '</td>';
      });
      html += '</tr>';
    });
    html += '</tbody></table>';
    document.getElementById('dbMatrixContainer').innerHTML = html;
  }

  const DB_TAB_CONFIG = {
    matrix: {title:'各電廠環評計畫主要條件對照表', cats:null},
    special: {title:'甲醛與氨氣（溢氨）條件彙整', cats:['air_special']},
    fuel: {title:'燃料需求與溫室氣體推估', cats:['fuel','ghg']},
    air: {title:'傳統空氣污染物（NOx／粒狀物／SOx）與總量管制', cats:['air_criteria','cap_control']},
    water: {title:'用水量、回收率與溫排水條件', cats:['water']},
    all: {title:'全部環評條件項目查詢', cats:null}
  };

  function selectDbTab(tab){
    if(!DB_TAB_CONFIG[tab]) tab='matrix';
    curDbTab = tab;
    document.querySelectorAll('#dbSubtabs button').forEach(b=>{
      const on = b.dataset.dbtab===tab;
      b.classList.toggle('on', on);
      b.setAttribute('aria-selected', on?'true':'false');
      b.tabIndex = on?0:-1;
    });
    const isMatrix = tab==='matrix';
    document.getElementById('dbMatrixView').hidden = !isMatrix;
    document.getElementById('dbListView').hidden = isMatrix;
    if(!isMatrix){
      document.getElementById('dbListTitle').textContent = DB_TAB_CONFIG[tab].title;
      renderDbList();
    }
  }

  function renderDbList(){
    const q = document.getElementById('dbSearch').value.trim().toLowerCase();
    const tokens = q ? q.split(/\s+/).filter(Boolean) : [];
    const projVal = document.getElementById('dbPlantFilter').value;
    const natVal = document.getElementById('dbNatureFilter').value;
    const stVal = document.getElementById('dbStatusFilter').value;
    const allowedCats = DB_TAB_CONFIG[curDbTab].cats;

    const filtered = EIA_INDEXED.filter(({rec, hay})=>{
      if(allowedCats && !allowedCats.includes(rec.category)) return false;
      if(projVal!=='ALL' && rec.project_id!==projVal && rec.plant_id!==projVal) return false;
      if(natVal!=='ALL' && rec.value_nature!==natVal) return false;
      if(stVal!=='ALL' && rec.review_status!==stVal) return false;
      if(tokens.length && !tokens.every(t=>hay.includes(t))) return false;
      return true;
    });

    document.getElementById('dbResultMeta').innerHTML =
      '<span>共符合 <b>'+filtered.length+'</b> 筆紀錄（環評庫共 '+EIA_DB.records.length+' 筆）</span>'
      + '<span>各項數值依原環評文件性質標註，不將推估或審查中條件改稱為已核定許可值。</span>';

    if(!filtered.length){
      document.getElementById('dbListContainer').innerHTML =
        '<div class="empty-state"><h3>查無符合條件的紀錄</h3><p>請調整關鍵字或點選「重設條件」。</p></div>';
      return;
    }
    let html = '<table class="db-table"><thead><tr>'
      + '<th>計畫／電廠</th><th>分類</th><th>項目</th><th>數值與單位</th><th>性質</th><th>條件與備註</th><th>明確來源</th>'
      + '</tr></thead><tbody>';
    filtered.forEach(({rec})=>{
      const proj = eiaProjectMap[rec.project_id] || {};
      const pl = eiaPlantMap[rec.plant_id] || {};
      const src = eiaSourceMap[rec.source_id] || {};
      const isNone = (rec.value_status==='not_listed'||rec.value_status==='not_applicable');
      const condText = [rec.conditions, rec.notes].filter(Boolean).join('；');
      html += '<tr>'
        + '<td><span class="plant-dot" style="background:'+esc(pl.theme_color||'#2f4858')+'"></span><b>'+esc(proj.name||rec.project_id)+'</b>'+reviewBadge(rec.review_status)
        + '<div><button type="button" class="jump-link" data-jump-hash="'+esc(proj.eia_hash||'#taichung')+'">開啟摘要</button></div></td>'
        + '<td>'+esc(CAT_LABELS[rec.category]||rec.category)+'</td>'
        + '<td><b>'+esc(rec.item_label)+'</b></td>'
        + '<td class="'+(isNone?'muted-val':'num')+'">'+esc(rec.value_display)+'</td>'
        + '<td>'+natureBadge(rec.value_nature)+'</td>'
        + '<td>'+esc(condText || '—')+'</td>'
        + '<td><div>'+esc(rec.source_ref)+'</div><div class="m-meta">'+esc(src.file_name||'')+'</div></td>'
        + '</tr>';
    });
    html += '</tbody></table>';
    document.getElementById('dbListContainer').innerHTML = html;
  }

  /* ---- 歷年資料專用 SVG 折線圖（完全不引用環評資料） ---- */
  function renderHistorySvg(points, unitLabel){
    if(!points.length) return '';
    const W = 880, H = 300, padL = 68, padR = 28, padT = 28, padB = 48;
    const plotW = W - padL - padR, plotH = H - padT - padB;
    const vals = points.map(p=>p.value).filter(v=>typeof v==='number');
    const maxV = Math.max(...vals, 1) * 1.15;
    const xPos = idx => points.length===1 ? padL + plotW/2 : padL + (idx/(points.length-1))*plotW;
    const yPos = v => padT + plotH - (v/maxV)*plotH;

    let svg = '<div class="chart-wrap"><svg viewBox="0 0 '+W+' '+H+'" role="img" aria-label="歷年變化圖">';
    for(let i=0;i<=4;i++){
      const v = (maxV/4)*i, y = yPos(v);
      svg += '<line x1="'+padL+'" y1="'+y.toFixed(1)+'" x2="'+(W-padR)+'" y2="'+y.toFixed(1)+'" stroke="#e2e7e6" stroke-width="1"/>';
      svg += '<text x="'+(padL-8)+'" y="'+(y+4).toFixed(1)+'" text-anchor="end" font-size="11" fill="#52616e">'+Math.round(v).toLocaleString('en-US')+'</text>';
    }
    svg += '<text x="'+padL+'" y="15" font-size="11.5" font-weight="700" fill="#1e3a5f">單位：'+esc(unitLabel)+'</text>';

    const full = points.map((p,i)=>[p,i]).filter(([p])=>!p.partial);
    if(full.length>1){
      svg += '<polyline fill="none" stroke="#1e3a5f" stroke-width="2.5" points="'+full.map(([p,i])=>xPos(i).toFixed(1)+','+yPos(p.value).toFixed(1)).join(' ')+'"/>';
    }
    points.forEach((p,i)=>{
      const cx = xPos(i), cy = yPos(p.value);
      svg += p.partial
        ? '<circle cx="'+cx.toFixed(1)+'" cy="'+cy.toFixed(1)+'" r="5" fill="#fff" stroke="#1e3a5f" stroke-width="2" stroke-dasharray="2 2"><title>部分年度累計，未與全年數值相連</title></circle>'
        : '<circle cx="'+cx.toFixed(1)+'" cy="'+cy.toFixed(1)+'" r="5" fill="#1e3a5f" stroke="#fff" stroke-width="2"/>';
      svg += '<text x="'+cx.toFixed(1)+'" y="'+(cy-10).toFixed(1)+'" text-anchor="middle" font-size="11" font-weight="700" fill="#15222c">'+esc(p.display)+'</text>';
      svg += '<text x="'+cx.toFixed(1)+'" y="'+(H-padB+18)+'" text-anchor="middle" font-size="11.5" fill="#3d4d5a">'+esc(p.label)+'</text>';
      svg += '<text x="'+cx.toFixed(1)+'" y="'+(H-padB+33)+'" text-anchor="middle" font-size="10.5" fill="#7a8895">'+esc(p.subLabel||'')+'</text>';
    });
    svg += '</svg></div>';
    return svg;
  }

  function renderRegisteredPlantsGrid(regionFilter){
    const regions = ['北部','中部','南部','離島'];
    const shown = regionFilter==='ALL' ? regions : [regionFilter];
    return '<div class="region-grid">' + shown.map(reg=>{
      const list = HIST_DB.catalog.plants.filter(p=>p.region===reg).map(p=>p.short_name);
      return '<div class="region-box"><div class="rk">'+esc(reg)+'電廠</div>'
        + '<div class="rv">'+(list.length?esc(list.join('、')):'待新增')+'</div></div>';
    }).join('') + '</div>';
  }

  /* ---- 歷年資料共用：期別標籤、單一序列判斷、年度矩陣 ---- */
  function periodKey(r){ return r.year_ad*10 + (r.period_type==='year'?0:(r.period_value||0)); }
  function periodHead(r){
    const roc = r.year_ad-1911;
    if(r.period_type==='quarter') return {top: roc+'<small>1–'+(r.period_value*3)+'月</small>', sub: String(r.year_ad)};
    if(r.period_type==='month') return {top: roc+'<small>'+r.period_value+'月</small>', sub: String(r.year_ad)};
    return {top: String(roc), sub: String(r.year_ad)};
  }
  function histUnitLabel(r){
    return r.unit_id==='ALL' ? '全廠合計' : ((histUnitMap[r.unit_id]||{}).name || r.unit_id);
  }
  function cellHtml(r){
    if(!r) return '<td class="muted-val">·</td>';
    const tip = [r.notes, r.source_ref].filter(Boolean).join('；');
    if(r.value_numeric==null) return '<td class="muted-val" title="'+esc(tip)+'">'+esc(r.value_display||'—')+'</td>';
    const mark = r.value_status==='approx' ? '≈' : '';
    const f = nuFlag(r);
    if(f) return '<td class="num nu-flag" title="'+esc([nuNote(f), tip].filter(Boolean).join('；'))+'">'+mark+esc(r.value_display)+NU_LINK+'</td>';
    return '<td class="num'+(r.notes?' has-note':'')+'" title="'+esc(tip)+'">'+mark+esc(r.value_display)+'</td>';
  }
  /* 依序列（電廠×機組×項目×單位）分組 */
  function groupSeries(rows, itemKey){
    const map = new Map();
    rows.forEach(r=>{
      const k = r.plant_id+'|'+r.unit_id+'|'+r[itemKey]+'|'+r.unit;
      if(!map.has(k)) map.set(k, []);
      map.get(k).push(r);
    });
    return map;
  }
  function renderPivot(rows, itemKey, itemLabelFn){
    const periods = new Map();
    rows.forEach(r=>{ const k=periodKey(r); if(!periods.has(k)) periods.set(k, r); });
    const cols = Array.from(periods.keys()).sort((a,b)=>a-b);
    const plantOrder = Object.fromEntries(HIST_DB.catalog.plants.map((p,i)=>[p.id,i]));
    const unitOrder = Object.fromEntries(HIST_DB.catalog.units.map((u,i)=>[u.id,i]));
    const byItem = new Map();
    rows.forEach(r=>{ const k=r[itemKey]+'|'+r.unit; if(!byItem.has(k)) byItem.set(k, []); byItem.get(k).push(r); });
    let html = '';
    Array.from(byItem.keys()).sort().forEach(ik=>{
      const list = byItem.get(ik);
      const series = groupSeries(list, itemKey);
      const keys = Array.from(series.keys()).sort((a,b)=>{
        const [pa,ua]=a.split('|'), [pb,ub]=b.split('|');
        return (plantOrder[pa]-plantOrder[pb]) || ((ua==='ALL'?-1:unitOrder[ua]) - (ub==='ALL'?-1:unitOrder[ub]));
      });
      html += '<h3 class="pivot-title">'+esc(itemLabelFn(list[0]))+'<span>單位：'+esc(list[0].unit)+'</span></h3>';
      html += '<div class="tbl-scroll"><table class="db-table pivot"><thead><tr><th class="sticky">電廠</th><th class="sticky2">機組／層級</th>';
      cols.forEach(c=>{ const pr=periods.get(c), h=periodHead(pr); html += '<th class="num'+(pr.period_type!=='year'?' partial':'')+'" title="西元 '+h.sub+(pr.period_type!=='year'?'（部分年度累計）':'')+'">'+h.top+'</th>'; });
      html += '</tr></thead><tbody>';
      let prevPlant = null;
      const perPlant = {};
      keys.forEach(k=>{ const pid=k.split('|')[0]; perPlant[pid]=(perPlant[pid]||0)+1; });
      keys.forEach(k=>{
        const rs = series.get(k);
        const byP = Object.fromEntries(rs.map(r=>[periodKey(r), r]));
        const pl = histPlantMap[rs[0].plant_id]||{};
        const first = rs[0].plant_id!==prevPlant; prevPlant = rs[0].plant_id;
        const cls = [rs[0].unit_id==='ALL'?'row-total':'', (first && perPlant[rs[0].plant_id]>1)?'row-first':''].filter(Boolean).join(' ');
        html += '<tr'+(cls?' class="'+cls+'"':'')+'><td class="sticky">'+(first?esc(pl.short_name||rs[0].plant_id):'')+'</td><td class="sticky2">'+esc(histUnitLabel(rs[0]))+'</td>'
          + cols.map(c=>{ const pr=periods.get(c); return cellHtml(byP[c]).replace('<td class="', pr.period_type!=='year'?'<td class="partial ':'<td class="'); }).join('') + '</tr>';
      });
      html += '</tbody></table></div>';
    });
    return '<div class="pivot-legend"><span><b>98</b> 欄位為民國年</span><span><b class="lg-partial">115</b> 部分年度累計</span><span><b>·</b> 原表未列</span><span><b>≈</b> 估算值</span><span><b class="lg-nu">※</b> 新機組以公告係數申報（點選看對照）</span><span><b class="lg-note">12.3</b> 有備註（滑鼠停留或長按查看）</span><span class="lg-tip">選擇單一電廠、機組與項目即顯示趨勢圖</span></div>' + html;
  }
  function seriesPoints(rows){
    return rows.filter(r=>typeof r.value_numeric==='number').sort((a,b)=>periodKey(a)-periodKey(b)).map(r=>({
      label: String(r.year_ad-1911) + (r.period_type==='quarter'?'(1–'+(r.period_value*3)+'月)':''),
      subLabel: String(r.year_ad),
      value: r.value_numeric,
      display: r.value_display,
      partial: r.period_type!=='year'
    }));
  }
  /* 年度範圍篩選：以資料最新年度往回推 N 年 */
  function inRange(rows, val){
    if(val==='ALL' || !rows.length) return rows;
    const maxY = Math.max(...rows.map(r=>r.year_ad));
    return rows.filter(r=>r.year_ad > maxY - Number(val));
  }
  function emptyState(title, body, regionVal){
    return '<div class="empty-state"><h3>'+esc(title)+'</h3><p>'+body+'</p>'
      + '<p style="font-weight:700;color:#1e3a5f;margin-bottom:4px">目前已登錄之歷年電廠主檔：</p>'
      + renderRegisteredPlantsGrid(regionVal) + '</div>';
  }

  /* ---- 歷年空氣污染物（完全獨立於環評） ---- */
  function renderEmissions(){
    const regionVal = document.getElementById('emRegionFilter').value;
    const plantId = document.getElementById('emPlantFilter').value;
    const unitId = document.getElementById('emScopeFilter').value;
    const polId = document.getElementById('emPollutantFilter').value;
    const range = document.getElementById('emRangeFilter').value;
    const metricLabelMap = {emission_ton:'年排放量', concentration:'平均排放濃度', intensity:'單位排放量（排放強度）'};

    let rows = HIST_DB.emissions.filter(r=>{
      if(r.metric!==curEmMetric) return false;
      const pl = histPlantMap[r.plant_id] || {};
      if(regionVal!=='ALL' && pl.region!==regionVal) return false;
      if(plantId!=='ALL' && r.plant_id!==plantId) return false;
      if(unitId==='PLANT'){ if(r.unit_id!=='ALL') return false; }
      else if(unitId==='UNITS'){ if(r.unit_id==='ALL') return false; }
      else if(r.unit_id!==unitId) return false;
      if(polId!=='ALL' && r.pollutant_id!==polId) return false;
      return true;
    });
    rows = inRange(rows, range);

    const container = document.getElementById('emContent');
    if(!rows.length){
      container.innerHTML = emptyState('沒有符合條件之歷年「'+metricLabelMap[curEmMetric]+'」資料',
        '請調整區域、電廠或統計層級；部分年度原表未列機組層級之排放強度。', regionVal);
      return;
    }
    const series = groupSeries(rows, 'pollutant_id');
    if(series.size>1){
      container.innerHTML = nuBanner(rows) + renderPivot(rows, 'pollutant_id', r=>(histPollutantMap[r.pollutant_id]||{}).name || r.pollutant_id);
      return;
    }
    const sorted = rows.slice().sort((a,b)=>periodKey(a)-periodKey(b));
    const pts = seriesPoints(sorted);
    let html = nuBanner(sorted) + (pts.length ? renderHistorySvg(pts, sorted[0].unit) : '');
    html += '<div class="tbl-scroll"><table class="db-table"><thead><tr>'
      + '<th>年度（民國／西元）</th><th>電廠</th><th>機組／層級</th><th>污染物</th><th>數值</th><th>單位</th><th>統計方式</th><th>來源與備註</th>'
      + '</tr></thead><tbody>';
    sorted.forEach(r=>{
      const pl = histPlantMap[r.plant_id]||{};
      const pol = histPollutantMap[r.pollutant_id]||{};
      const h = periodHead(r);
      html += '<tr>'
        + '<td class="num">'+h.top+'（'+h.sub+'）</td>'
        + '<td>'+esc(pl.short_name||r.plant_id)+'</td>'
        + '<td>'+esc(histUnitLabel(r))+'</td>'
        + '<td>'+esc(pol.name||r.pollutant_id)+'</td>'
        + (r.value_numeric==null ? '<td class="muted-val">'+esc(r.value_display)+'</td>' : '<td class="num'+(nuFlag(r)?' nu-flag':'')+'">'+esc(r.value_display)+(nuFlag(r)?NU_LINK:'')+'</td>')
        + '<td>'+esc(r.unit)+'</td>'
        + '<td>'+esc(BASIS_LABELS[r.basis]||r.basis)+'</td>'
        + '<td>'+esc([nuFlag(r)?nuNote(nuFlag(r)):'', r.conditions,r.source_ref,r.notes].filter(Boolean).join('；')||'—')+'</td>'
        + '</tr>';
    });
    html += '</tbody></table></div>';
    container.innerHTML = html;
  }

  /* ---- 歷年燃料使用量（完全獨立於環評） ---- */
  function renderFuels(){
    const regionVal = document.getElementById('fuelRegionFilter').value;
    const plantId = document.getElementById('fuelPlantFilter').value;
    const unitId = document.getElementById('fuelUnitFilter').value;
    const fuelId = document.getElementById('fuelTypeFilter').value;
    const range = document.getElementById('fuelRangeFilter').value;

    let rows = HIST_DB.fuels.filter(r=>{
      if(curFuelScope==='plant' && r.scope_level!=='plant') return false;
      if(curFuelScope==='unit' && r.scope_level==='plant') return false;
      const pl = histPlantMap[r.plant_id] || {};
      if(regionVal!=='ALL' && pl.region!==regionVal) return false;
      if(plantId!=='ALL' && r.plant_id!==plantId) return false;
      if(unitId!=='ALL' && r.unit_id!==unitId) return false;
      if(fuelId!=='ALL' && r.fuel_id!==fuelId) return false;
      return true;
    });
    rows = inRange(rows, range);

    const container = document.getElementById('fuelContent');
    if(!rows.length){
      container.innerHTML = emptyState('沒有符合條件之歷年燃料使用量資料',
        '全廠燃煤與天然氣用量涵蓋 104 年起；個別機組燃料使用量自 114 年報表起才有。', regionVal);
      return;
    }
    const series = groupSeries(rows, 'fuel_id');
    if(series.size>1){
      container.innerHTML = renderPivot(rows, 'fuel_id', r=>(histFuelMap[r.fuel_id]||{}).name || r.fuel_id);
      return;
    }
    const sorted = rows.slice().sort((a,b)=>periodKey(a)-periodKey(b));
    const pts = seriesPoints(sorted);
    let html = pts.length ? renderHistorySvg(pts, sorted[0].unit) : '';
    html += '<div class="tbl-scroll"><table class="db-table"><thead><tr>'
      + '<th>年度（民國／西元）</th><th>電廠</th><th>機組／層級</th><th>燃料別</th><th>使用量</th><th>單位</th><th>毛發電量（百萬度）</th><th>來源與備註</th>'
      + '</tr></thead><tbody>';
    sorted.forEach(r=>{
      const pl = histPlantMap[r.plant_id]||{};
      const fl = histFuelMap[r.fuel_id]||{};
      const h = periodHead(r);
      html += '<tr>'
        + '<td class="num">'+h.top+'（'+h.sub+'）</td>'
        + '<td>'+esc(pl.short_name||r.plant_id)+'</td>'
        + '<td>'+esc(histUnitLabel(r))+'</td>'
        + '<td>'+esc(fl.name||r.fuel_id)+'</td>'
        + '<td class="num">'+(r.value_status==='approx'?'≈':'')+esc(r.value_display)+'</td>'
        + '<td>'+esc(r.unit)+'</td>'
        + '<td class="num">'+(r.generation_mwh!=null?(r.generation_mwh/1000).toLocaleString('en-US',{maximumFractionDigits:1}):'—')+'</td>'
        + '<td>'+esc([r.source_ref, r.notes].filter(Boolean).join('；'))+'</td>'
        + '</tr>';
    });
    html += '</tbody></table></div>';
    container.innerHTML = html;
  }

  /* ---- 收錄電廠與機組 ---- */
  const FUEL_SHORT = {coal:'燃煤', lng:'天然氣', heavy_oil:'重油', oil:'燃油', diesel:'柴油', hydrogen:'氫氣', mixed:'混燒'};
  const AREA_ORDER = ['北部','中部','南部','金門','馬祖','澎湖','臺東'];
  let curPlantArea = 'ALL';
  function rocRange(years){
    if(!years.length) return '—';
    const a = Math.min(...years)-1911, b = Math.max(...years)-1911;
    return a===b ? String(a) : a+'–'+b;
  }
  function plantCoverage(){
    const cov = {};
    const add = (r,k)=>{ (cov[r.plant_id] = cov[r.plant_id] || {em:new Set(), fu:new Set(), uem:new Map()}); cov[r.plant_id][k].add(r.year_ad); };
    HIST_DB.emissions.forEach(r=>{
      add(r,'em');
      if(r.unit_id!=='ALL'){ const m=cov[r.plant_id].uem; if(!m.has(r.unit_id)) m.set(r.unit_id,new Set()); m.get(r.unit_id).add(r.year_ad); }
    });
    HIST_DB.fuels.forEach(r=>add(r,'fu'));
    return cov;
  }
  let PLANT_COV = null;
  function renderPlantInventory(){
    PLANT_COV = PLANT_COV || plantCoverage();
    const plants = HIST_DB.catalog.plants;
    const areas = AREA_ORDER.filter(a=>plants.some(p=>(p.area||p.region)===a));
    document.getElementById('plantAreaChips').innerHTML =
      ['ALL'].concat(areas).map(a=>{
        const n = a==='ALL' ? plants.length : plants.filter(p=>(p.area||p.region)===a).length;
        return '<button type="button" class="area-chip'+(a===curPlantArea?' on':'')+'" data-area="'+esc(a)+'" aria-pressed="'+(a===curPlantArea)+'">'+(a==='ALL'?'全部':esc(a))+'<span>'+n+'</span></button>';
      }).join('');
    let html = '';
    areas.filter(a=>curPlantArea==='ALL'||a===curPlantArea).forEach(a=>{
      const list = plants.filter(p=>(p.area||p.region)===a);
      html += '<h3 class="inv-area">'+esc(a)+(['金門','馬祖','澎湖','臺東'].includes(a)?'<small>離島</small>':'')+'</h3><div class="inv-grid">';
      list.forEach(p=>{
        const c = PLANT_COV[p.id] || {em:new Set(), fu:new Set(), uem:new Map()};
        const units = HIST_DB.catalog.units.filter(u=>u.plant_id===p.id && u.scope_level==='unit');
        const fuels = (p.fuels||[]).map(f=>'<span class="fuel-tag f-'+esc(f)+'">'+esc(FUEL_SHORT[f]||f)+'</span>').join('');
        html += '<article class="inv-card">'
          + '<header><h4>'+esc(p.name)+'</h4><div class="fuel-tags">'+fuels+'</div></header>'
          + '<dl class="inv-meta"><div><dt>排放（民國年）</dt><dd>'+rocRange([...c.em])+'</dd></div>'
          + '<div><dt>燃料（民國年）</dt><dd>'+(c.fu.size?rocRange([...c.fu]):'—')+'</dd></div>'
          + '<div><dt>機組</dt><dd>'+units.length+' 部</dd></div></dl>'
          + '<details class="inv-units"><summary>機組清單</summary><table><thead><tr><th>機組</th><th>燃料</th><th>資料年度</th></tr></thead><tbody>'
          + units.map(u=>'<tr><td>'+esc(u.name)+'</td><td>'+esc(FUEL_SHORT[u.fuel]||'—')+(u.fuel_inferred?'<small title="原表未標示，依同廠機組推定">推定</small>':'')+'</td><td class="num">'+rocRange([...(c.uem.get(u.id)||[])])+'</td></tr>').join('')
          + '</tbody></table></details>'
          + (p.note?'<p class="inv-note">'+esc(p.note)+'</p>':'')
          + '<div class="inv-actions"><button type="button" data-goto="emissions" data-plant="'+esc(p.id)+'">看排放</button>'
          + (c.fu.size?'<button type="button" data-goto="fuels" data-plant="'+esc(p.id)+'">看燃料</button>':'')+'</div>'
          + '</article>';
      });
      html += '</div>';
    });
    document.getElementById('plantInventory').innerHTML = html;
  }
  function gotoPlant(view, plantId){
    if(typeof selectHistoryView==='function') selectHistoryView(view);
    const pre = view==='fuels' ? 'fuel' : 'em';
    document.getElementById(pre+'RegionFilter').value = 'ALL';
    populateHistPlantSelect(pre+'RegionFilter', pre+'PlantFilter', view==='fuels'?'fuelUnitFilter':'emScopeFilter');
    document.getElementById(pre+'PlantFilter').value = plantId;
    populateHistUnitSelect(pre+'PlantFilter', view==='fuels'?'fuelUnitFilter':'emScopeFilter');
    if(view==='fuels') renderFuels(); else renderEmissions();
  }

  /* ---- 篩選器初始化 ---- */
  function populateHistPlantSelect(regionElId, plantElId, unitElId){
    const reg = document.getElementById(regionElId).value;
    const plants = HIST_DB.catalog.plants.filter(p=>reg==='ALL'||p.region===reg);
    document.getElementById(plantElId).innerHTML = '<option value="ALL">全部電廠（'+plants.length+' 座）</option>'
      + plants.map(p=>'<option value="'+esc(p.id)+'">'+esc(p.name)+'</option>').join('');
    populateHistUnitSelect(plantElId, unitElId);
  }
  function populateHistUnitSelect(plantElId, unitElId){
    const pid = document.getElementById(plantElId).value;
    const units = HIST_DB.catalog.units.filter(u=>pid==='ALL'||u.plant_id===pid);
    const head = unitElId==='emScopeFilter'
      ? '<option value="PLANT">全廠合計</option><option value="UNITS">各機組（含機組群組）</option>'
      : '<option value="ALL">全廠合計／全部機組</option>';
    document.getElementById(unitElId).innerHTML = head
      + units.map(u=>'<option value="'+esc(u.id)+'">'+esc((histPlantMap[u.plant_id]||{}).short_name+' · '+u.name)+'</option>').join('');
  }

  function populateDbSelects(){
    document.getElementById('dbPlantFilter').innerHTML = '<option value="ALL">全部環評計畫</option>'
      + EIA_DB.catalog.projects.map(p=>'<option value="'+esc(p.id)+'">'+esc(p.name)+(p.review_status==='under_review'?'（審查中）':'')+'</option>').join('');

    document.getElementById('dbNatureFilter').innerHTML = '<option value="ALL">全部性質</option>'
      + Object.entries(NATURE_META).map(([k,v])=>'<option value="'+k+'">'+esc(v.label)+'</option>').join('');

    const regions = ['北部','中部','南部','離島'];
    const regOpts = '<option value="ALL">全部區域</option>' + regions.map(r=>'<option value="'+r+'">'+r+'</option>').join('');
    document.getElementById('emRegionFilter').innerHTML = regOpts;
    document.getElementById('fuelRegionFilter').innerHTML = regOpts;

    populateHistPlantSelect('emRegionFilter','emPlantFilter','emScopeFilter');
    populateHistPlantSelect('fuelRegionFilter','fuelPlantFilter','fuelUnitFilter');

    document.getElementById('emPollutantFilter').innerHTML = '<option value="ALL">全部污染物</option>'
      + HIST_DB.catalog.pollutants.map(p=>'<option value="'+esc(p.id)+'">'+esc(p.name)+'</option>').join('');
    document.getElementById('fuelTypeFilter').innerHTML = '<option value="ALL">全部燃料</option>'
      + HIST_DB.catalog.fuels.map(f=>'<option value="'+esc(f.id)+'">'+esc(f.name)+'</option>').join('');
  }

  function bindDbEvents(){
    document.querySelectorAll('#dbSubtabs button').forEach(b=>{
      b.addEventListener('click',()=>selectDbTab(b.dataset.dbtab));
    });
    document.getElementById('dbSubtabs').addEventListener('keydown',e=>{
      const btns = Array.from(document.querySelectorAll('#dbSubtabs button'));
      const cur = btns.indexOf(document.activeElement); if(cur<0) return;
      let n = cur;
      if(e.key==='ArrowRight'||e.key==='ArrowDown') n=(cur+1)%btns.length;
      else if(e.key==='ArrowLeft'||e.key==='ArrowUp') n=(cur+btns.length-1)%btns.length;
      else if(e.key==='Home') n=0; else if(e.key==='End') n=btns.length-1; else return;
      e.preventDefault(); selectDbTab(btns[n].dataset.dbtab); btns[n].focus();
    });
    ['dbSearch','dbPlantFilter','dbNatureFilter','dbStatusFilter'].forEach(id=>{
      document.getElementById(id).addEventListener(id==='dbSearch'?'input':'change', renderDbList);
    });
    document.getElementById('dbResetBtn').addEventListener('click',()=>{
      document.getElementById('dbSearch').value='';
      document.getElementById('dbPlantFilter').value='ALL';
      document.getElementById('dbNatureFilter').value='ALL';
      document.getElementById('dbStatusFilter').value='ALL';
      renderDbList();
    });
    document.querySelectorAll('.q-chip').forEach(c=>{
      c.addEventListener('click',()=>{
        document.getElementById('dbSearch').value = c.dataset.q;
        if(curDbTab!=='all') selectDbTab('all');
        else renderDbList();
      });
    });

    document.querySelectorAll('#emMetricTabs button').forEach(b=>{
      b.addEventListener('click',()=>{
        curEmMetric = b.dataset.metric;
        document.querySelectorAll('#emMetricTabs button').forEach(x=>{
          const on = x===b; x.classList.toggle('on',on); x.setAttribute('aria-selected',on?'true':'false'); x.tabIndex=on?0:-1;
        });
        renderEmissions();
      });
    });
    document.getElementById('emRegionFilter').addEventListener('change',()=>{
      populateHistPlantSelect('emRegionFilter','emPlantFilter','emScopeFilter');
      renderEmissions();
    });
    document.getElementById('emPlantFilter').addEventListener('change',()=>{
      populateHistUnitSelect('emPlantFilter','emScopeFilter');
      renderEmissions();
    });
    ['emScopeFilter','emPollutantFilter','emRangeFilter'].forEach(id=>{
      document.getElementById(id).addEventListener('change', renderEmissions);
    });

    document.querySelectorAll('#fuelScopeTabs button').forEach(b=>{
      b.addEventListener('click',()=>{
        curFuelScope = b.dataset.scope;
        document.querySelectorAll('#fuelScopeTabs button').forEach(x=>{
          const on = x===b; x.classList.toggle('on',on); x.setAttribute('aria-selected',on?'true':'false'); x.tabIndex=on?0:-1;
        });
        renderFuels();
      });
    });
    document.getElementById('fuelRegionFilter').addEventListener('change',()=>{
      populateHistPlantSelect('fuelRegionFilter','fuelPlantFilter','fuelUnitFilter');
      renderFuels();
    });
    document.getElementById('fuelPlantFilter').addEventListener('change',()=>{
      populateHistUnitSelect('fuelPlantFilter','fuelUnitFilter');
      renderFuels();
    });
    ['fuelUnitFilter','fuelTypeFilter','fuelRangeFilter'].forEach(id=>{
      document.getElementById(id).addEventListener('change', renderFuels);
    });

    document.getElementById('plantAreaChips').addEventListener('click',e=>{
      const b = e.target.closest('[data-area]'); if(!b) return;
      curPlantArea = b.dataset.area; renderPlantInventory();
    });
    document.getElementById('plantInventory').addEventListener('click',e=>{
      const b = e.target.closest('[data-goto]'); if(!b) return;
      gotoPlant(b.dataset.goto, b.dataset.plant);
    });
    document.getElementById('dbListContainer').addEventListener('click',e=>{
      const btn = e.target.closest('[data-jump-hash]');
      if(btn) location.hash = btn.dataset.jumpHash;
    });
  }

  populateDbSelects();
  renderMatrix();
  bindDbEvents();
  renderEmissions();
  renderFuels();
  renderPlantInventory();
"""
