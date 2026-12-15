#!/usr/bin/env python3
"""產生台電業務資料庫 HTML 工作區（環評資料庫、歷年污染物、歷年燃料量）的 CSS、DOM 與互動腳本。"""

from __future__ import annotations

import json
from typing import Any, Dict


def serialize_db_json(bundle: Dict[str, Any]) -> str:
    """安全序列化內嵌於 <script type="application/json"> 的資料庫 JSON（確定性排序）。"""
    raw = json.dumps(bundle, ensure_ascii=False, separators=(",", ":"), sort_keys=True)
    return raw.replace("</", "<\\/").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")


DB_CSS = """
  /* ===== 主工作區分頁與資料庫介面 ===== */
  body[data-theme="db"]{ --gas:#2f4858; --gas-soft:#eaf0f3; --gas-dark:#203440; --ring:#2f4858 }
  body[data-theme="hsingta2"]{ --gas:#9b5426; --gas-soft:#f9ede6; --gas-dark:#733c18; --ring:#9b5426 }
  .site-toolbar{flex-direction:column;align-items:stretch;gap:8px;padding:10px 22px}
  .toolbar-row{display:flex;align-items:center;gap:10px;width:min(100%,1396px);margin:0 auto}
  .toolbar-row-plants[hidden]{display:none}
  .site-brand-pill{flex:0 0 auto;font-size:13.5px;font-weight:800;color:#203440;letter-spacing:.03em;
    padding:6px 12px;border-radius:9px;background:#e5ecee;white-space:nowrap}
  .workspace-tabs{display:flex;gap:8px;flex:1;min-width:0}
  .workspace-tabs button{flex:1;min-height:46px;padding:7px 12px;border-radius:10px;border:1px solid var(--line);
    background:#fff;color:var(--ink-soft);font:inherit;font-size:14.5px;font-weight:800;cursor:pointer;line-height:1.25;
    transition:background .16s ease-out,color .16s ease-out,border-color .16s ease-out}
  .workspace-tabs button small{display:block;font-weight:500;font-size:11px;color:#7a8895;margin-top:2px}
  .workspace-tabs button.on{background:#2f4858;color:#fff;border-color:#2f4858;box-shadow:var(--shadow)}
  .workspace-tabs button.on small{color:rgba(255,255,255,.85)}
  @media (hover:hover){
    .workspace-tabs button:hover{border-color:#2f4858;color:#2f4858}
    .workspace-tabs button.on:hover{color:#fff}
  }

  /* 資料庫模式：隱藏左側電廠目錄，展開為寬版主內容 */
  body[data-mode="database"] aside,
  body[data-mode="database"] #navToggle{display:none !important}
  body[data-mode="database"] .wrap{grid-template-columns:minmax(0,1fr);max-width:1440px}
  body[data-mode="database"] main{max-width:1396px;padding:28px 26px 96px}
  body[data-mode="eia"] aside{top:126px;height:calc(100vh - 126px)}
  body[data-mode="eia"] .phase-panel>section,
  body[data-mode="eia"] .plant-panel>section{scroll-margin-top:144px}
  #plant-hsingta2 code{overflow-wrap:anywhere;word-break:break-all}

  .ws-panel[hidden]{display:none}
  .db-hero{margin:0 0 18px;padding:24px 26px;background:var(--panel);border:1px solid var(--line);
    border-top:5px solid #2f4858;border-radius:var(--radius);box-shadow:var(--shadow)}
  .db-hero .hero-kicker{color:#2f4858}
  .db-hero h1{margin:6px 0 6px;font-size:clamp(24px,2.6vw,34px);line-height:1.22}
  .db-hero .hero-subtitle{margin:0;color:var(--ink-soft);font-size:15px}
  .db-kpis{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px;margin-top:16px}
  .db-kpi{padding:12px 14px;background:#eef3f5;border:1px solid var(--line);border-radius:10px}
  .db-kpi .v{font-size:22px;font-weight:800;color:#203440;font-variant-numeric:tabular-nums;line-height:1.2}
  .db-kpi .l{font-size:11.5px;color:var(--ink-soft);margin-top:4px}

  /* 資料庫次分頁列 */
  .subtab-bar{display:flex;gap:6px;flex-wrap:wrap;padding:6px;margin:0 0 16px;background:#e6eceb;
    border-radius:12px;border:1px solid var(--line)}
  .subtab-bar button{flex:0 0 auto;min-height:44px;padding:8px 14px;border-radius:9px;border:1px solid transparent;
    background:transparent;color:#3d4d5a;font:inherit;font-size:13.5px;font-weight:700;cursor:pointer;
    transition:background .15s ease-out,color .15s ease-out}
  .subtab-bar button.on{background:#2f4858;color:#fff;box-shadow:0 1px 3px rgba(20,40,50,.15)}
  @media (hover:hover){
    .subtab-bar button:not(.on):hover{background:#fff;color:#203440}
  }

  /* 篩選卡片 */
  .db-card{background:var(--panel);border:1px solid var(--line);border-radius:var(--radius);
    padding:20px 22px;margin:0 0 18px;box-shadow:0 1px 2px rgba(20,40,50,.04)}
  .db-card h2{margin:0 0 10px;font-size:20px;color:#203440;line-height:1.35}
  .db-card-sub{margin:0 0 14px;font-size:13.5px;color:var(--ink-soft)}
  .filter-bar{display:grid;grid-template-columns:2fr repeat(3,minmax(130px,1fr)) auto;gap:10px;align-items:end}
  .filter-bar-3{display:grid;grid-template-columns:repeat(4,minmax(140px,1fr));gap:10px;align-items:end}
  .f-field label{display:block;font-size:12px;font-weight:700;color:var(--ink-soft);margin-bottom:5px}
  .f-field input,.f-field select{width:100%;min-height:44px;padding:8px 12px;border:1px solid var(--rule);
    border-radius:9px;background:#fff;color:var(--ink);font:inherit;font-size:14px}
  .f-field input:focus,.f-field select:focus{outline:2px solid #2f4858;outline-offset:1px;border-color:#2f4858}
  .btn-reset{min-height:44px;padding:8px 14px;border-radius:9px;border:1px solid var(--rule);background:#f4f6f5;
    color:var(--ink);font:inherit;font-size:13.5px;font-weight:700;cursor:pointer;white-space:nowrap}
  .btn-reset:hover{background:#e7ecea}
  .quick-chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:12px;align-items:center}
  .quick-chips span{font-size:12px;color:var(--ink-soft);font-weight:700;margin-right:2px}
  .q-chip{min-height:36px;padding:4px 11px;border-radius:999px;border:1px solid var(--rule);background:#f7f9f8;
    color:#2f4858;font:inherit;font-size:12.5px;font-weight:700;cursor:pointer}
  .q-chip:hover{background:#e5eff3;border-color:#2f4858}
  .result-meta{display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;
    margin:14px 0 10px;font-size:13px;color:var(--ink-soft)}
  .result-meta b{color:#203440;font-variant-numeric:tabular-nums}

  /* 資料庫表格與標籤 */
  .db-table{width:100%;border-collapse:collapse;font-size:13.5px;min-width:860px}
  .db-table th{background:#2f4858;color:#fff;padding:10px 11px;text-align:left;font-weight:700;white-space:nowrap}
  .db-table td{border-bottom:1px solid var(--line);padding:10px 11px;vertical-align:top;line-height:1.5}
  .db-table tr:last-child td{border-bottom:0}
  .db-table tr:hover td{background:#f8faf9}
  .db-table .num{font-variant-numeric:tabular-nums;font-weight:700;color:#17232d}
  .db-table .muted-val{color:#7a8895;font-style:italic}
  .db-matrix{width:100%;border-collapse:collapse;font-size:13px;min-width:1020px}
  .db-matrix th{background:#2f4858;color:#fff;padding:10px;text-align:left;vertical-align:top}
  .db-matrix th.sticky-col,.db-matrix td.sticky-col{position:sticky;left:0;z-index:2;min-width:155px}
  .db-matrix th.sticky-col{background:#203440}
  .db-matrix td.sticky-col{background:#f5f8f7;font-weight:800;color:#203440;border-right:1px solid var(--line)}
  .db-matrix td{border-bottom:1px solid var(--line);border-right:1px solid #ebefee;padding:10px;vertical-align:top;line-height:1.45;min-width:128px}
  .db-matrix tr:last-child td{border-bottom:0}
  .m-val{font-weight:800;color:#17232d;font-variant-numeric:tabular-nums;display:block;margin-bottom:4px}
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
  .plant-dot{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:6px;vertical-align:middle}
  .jump-link{display:inline-block;margin-top:4px;font-size:12px;color:#2f4858;font-weight:700;text-decoration:underline;cursor:pointer;background:none;border:0;padding:0;font-family:inherit}

  /* 歷年圖表與空狀態 */
  .chart-wrap{background:#fbfcfc;border:1px solid var(--line);border-radius:11px;padding:16px;margin:14px 0;overflow-x:auto}
  .chart-wrap svg{display:block;width:100%;max-width:980px;height:auto;margin:0 auto}
  .chart-legend{display:flex;gap:16px;flex-wrap:wrap;font-size:12.5px;color:var(--ink-soft);margin-top:8px}
  .chart-legend i{display:inline-block;width:14px;height:3px;vertical-align:middle;margin-right:6px}
  .empty-state{padding:26px 22px;background:#f7f9f8;border:1px dashed var(--rule);border-radius:12px;margin:14px 0}
  .empty-state h3{margin:0 0 8px;font-size:16px;color:#203440}
  .empty-state p{margin:0 0 8px;font-size:13.5px;color:var(--ink-soft);line-height:1.65}
  .ref-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:10px;margin-top:12px}
  .ref-box{background:#fff;border:1px solid var(--line);border-radius:10px;padding:12px 14px}
  .ref-box .rk{font-size:12px;color:var(--ink-soft);font-weight:700}
  .ref-box .rv{font-size:17px;font-weight:800;color:#203440;margin:4px 0;font-variant-numeric:tabular-nums}
  .ref-box .rs{font-size:11.5px;color:var(--ink-soft)}

  @media(max-width:980px){
    .filter-bar{grid-template-columns:1fr 1fr}
    .filter-bar-3{grid-template-columns:1fr 1fr}
  }
  @media(max-width:880px){
    .site-toolbar{padding:calc(8px + env(safe-area-inset-top)) 12px 8px;gap:6px}
    .toolbar-row{gap:6px}
    .site-brand-pill{display:none}
    .workspace-tabs{overflow-x:auto;flex-wrap:nowrap;scrollbar-width:thin;overscroll-behavior-inline:contain}
    .workspace-tabs button{flex:0 0 auto;min-width:112px;min-height:44px;font-size:13.5px;padding:6px 10px}
    .workspace-tabs button small{font-size:10px}
    body[data-mode="database"] main{padding:18px 14px 72px}
    .db-hero{padding:18px 16px}
    .db-kpis{grid-template-columns:repeat(2,minmax(0,1fr))}
    .subtab-bar{flex-wrap:nowrap;overflow-x:auto;scrollbar-width:thin}
    .filter-bar,.filter-bar-3{grid-template-columns:1fr}
    .db-card{padding:16px 14px}
  }
  @media(max-width:460px){
    .db-kpis{grid-template-columns:1fr}
  }
"""


def render_db_panels(bundle: Dict[str, Any]) -> str:
    """輸出 3 大資料庫工作區的 DOM 骨架與內嵌 JSON 資料區塊。"""
    counts = {
        "plants": len(bundle["catalog"]["plants"]),
        "projects": len(bundle["catalog"]["projects"]),
        "eia": len(bundle["eia_records"]),
        "hist_em": len(bundle["historical_emissions"]),
        "hist_fuel": len(bundle["historical_fuels"]),
    }
    embedded_json = serialize_db_json(bundle)

    return f'''<section class="ws-panel" id="ws-db" role="tabpanel" aria-labelledby="wstab-db">
  <header class="db-hero">
    <div class="hero-kicker">台電公司環保與發電業務資料庫</div>
    <h1>環評指標快查與 7 案跨廠對照</h1>
    <p class="hero-subtitle">整合台中（一、二期）、協和、大林、興達（一、二期）與通霄二期之燃料需求、傳統空污、甲醛、氨氣（溢氨）、溫室氣體與水資源數據；每筆皆保留性質標示與 PDF 頁碼來源。</p>
    <div class="db-kpis">
      <div class="db-kpi"><div class="v">{counts["projects"]} 案</div><div class="l">涵蓋 5 座電廠、7 項環評計畫（含興達二期）</div></div>
      <div class="db-kpi"><div class="v">{counts["eia"]} 筆</div><div class="l">已核對可追溯環評結構化指標</div></div>
      <div class="db-kpi"><div class="v">{counts["hist_em"]} 筆</div><div class="l">歷年污染物實績（持續擴充中）</div></div>
      <div class="db-kpi"><div class="v">{counts["hist_fuel"]} 筆</div><div class="l">歷年燃料量實績（持續擴充中）</div></div>
    </div>
  </header>

  <div class="subtab-bar" id="dbSubtabs" role="tablist" aria-label="環評資料庫分類分頁">
    <button id="dbtab-matrix" class="on" role="tab" aria-selected="true" tabindex="0" data-dbtab="matrix">跨廠對照矩陣</button>
    <button id="dbtab-special" role="tab" aria-selected="false" tabindex="-1" data-dbtab="special">甲醛與氨氣專區</button>
    <button id="dbtab-fuel" role="tab" aria-selected="false" tabindex="-1" data-dbtab="fuel">燃料與溫室氣體</button>
    <button id="dbtab-air" role="tab" aria-selected="false" tabindex="-1" data-dbtab="air">傳統空污與總量</button>
    <button id="dbtab-water" role="tab" aria-selected="false" tabindex="-1" data-dbtab="water">用水與溫排水</button>
    <button id="dbtab-all" role="tab" aria-selected="false" tabindex="-1" data-dbtab="all">全部指標快查</button>
  </div>

  <div id="dbMatrixView" class="db-card">
    <h2>7 項環評計畫核心指標橫向對照</h2>
    <p class="db-card-sub">一眼比較各廠裝置容量、天然氣需求、NOx／PM／SOx、氨氣（溢氨）、甲醛、溫室氣體與用水條件；「審查中」與「文件推估」均分開標註，不與已核定承諾混稱。</p>
    <div class="tbl-scroll" id="dbMatrixContainer"></div>
  </div>

  <div id="dbListView" class="db-card" hidden>
    <h2 id="dbListTitle">環評指標明細查詢</h2>
    <div class="filter-bar">
      <div class="f-field">
        <label for="dbSearch">關鍵字快查（支援別名：甲醛、NH3、溢氨、天然氣、CO2e…）</label>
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
      <button type="button" class="btn-reset" id="dbResetBtn">重設篩選</button>
    </div>
    <div class="quick-chips" aria-label="常用快查詞">
      <span>快速查找：</span>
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

<section class="ws-panel" id="ws-emissions" role="tabpanel" aria-labelledby="wstab-emissions" hidden>
  <header class="db-hero">
    <div class="hero-kicker">歷年營運實績資料庫</div>
    <h1>歷年污染物排放量・濃度・排放強度</h1>
    <p class="hero-subtitle">支援「各電廠全廠」與「單一機組」雙層粒度查詢；已入庫實績將自動繪製年度趨勢圖，並疊加對應電廠之環評上限作為對照參考線。</p>
  </header>

  <div class="subtab-bar" id="emMetricTabs" role="tablist" aria-label="歷年污染物指標分頁">
    <button id="emtab-emission_ton" class="on" role="tab" aria-selected="true" tabindex="0" data-metric="emission_ton">年排放量</button>
    <button id="emtab-concentration" role="tab" aria-selected="false" tabindex="-1" data-metric="concentration">排放濃度</button>
    <button id="emtab-intensity" role="tab" aria-selected="false" tabindex="-1" data-metric="intensity">排放強度</button>
  </div>

  <div class="db-card">
    <div class="filter-bar-3">
      <div class="f-field">
        <label for="emPlantFilter">電廠</label>
        <select id="emPlantFilter"></select>
      </div>
      <div class="f-field">
        <label for="emScopeFilter">統計粒度（全廠／機組）</label>
        <select id="emScopeFilter"></select>
      </div>
      <div class="f-field">
        <label for="emPollutantFilter">污染物項目</label>
        <select id="emPollutantFilter"></select>
      </div>
      <div class="f-field">
        <label for="emBasisFilter">統計口徑</label>
        <select id="emBasisFilter">
          <option value="ALL">全部口徑</option>
          <option value="cems">CEMS 連續監測</option>
          <option value="stack_test">定期檢測</option>
          <option value="fee_declaration">空污費申報</option>
          <option value="sustainability_report">永續報告書</option>
          <option value="internal_report">內部統計報表</option>
        </select>
      </div>
    </div>
    <div id="emContent"></div>
  </div>
</section>

<section class="ws-panel" id="ws-fuels" role="tabpanel" aria-labelledby="wstab-fuels" hidden>
  <header class="db-hero">
    <div class="hero-kicker">歷年燃料消耗資料庫</div>
    <h1>歷年燃料使用量（各電廠與機組）</h1>
    <p class="hero-subtitle">依電廠、機組與燃料別（天然氣、燃煤、重油、輕油、混氫）查詢歷年燃料使用量，並並列對應電廠之環評規劃需求量以供對照。</p>
  </header>

  <div class="subtab-bar" id="fuelScopeTabs" role="tablist" aria-label="歷年燃料粒度分頁">
    <button id="fueltab-ALL" class="on" role="tab" aria-selected="true" tabindex="0" data-scope="ALL">全部粒度</button>
    <button id="fueltab-plant" role="tab" aria-selected="false" tabindex="-1" data-scope="plant">各電廠全廠</button>
    <button id="fueltab-unit" role="tab" aria-selected="false" tabindex="-1" data-scope="unit">單一機組／機組群</button>
  </div>

  <div class="db-card">
    <div class="filter-bar-3">
      <div class="f-field">
        <label for="fuelPlantFilter">電廠</label>
        <select id="fuelPlantFilter"></select>
      </div>
      <div class="f-field">
        <label for="fuelUnitFilter">機組／期別</label>
        <select id="fuelUnitFilter"></select>
      </div>
      <div class="f-field">
        <label for="fuelTypeFilter">燃料種類</label>
        <select id="fuelTypeFilter"></select>
      </div>
      <div class="f-field">
        <label for="fuelBasisFilter">資料來源口徑</label>
        <select id="fuelBasisFilter">
          <option value="ALL">全部口徑</option>
          <option value="internal_report">內部統計報表</option>
          <option value="sustainability_report">永續報告書</option>
          <option value="energy_admin">能源署公開統計</option>
        </select>
      </div>
    </div>
    <div id="fuelContent"></div>
  </div>
</section>
<script id="tpcDbData" type="application/json">{embedded_json}</script>'''


DB_SCRIPT = """
  /* ==== 台電業務資料庫查詢與視覺化模組 ==== */
  const DB = JSON.parse(document.getElementById('tpcDbData').textContent);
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
    cems:'CEMS 監測',
    stack_test:'定期檢測',
    fee_declaration:'空污費申報',
    sustainability_report:'永續報告書',
    eia_baseline:'環評基準實績',
    energy_admin:'能源署統計',
    internal_report:'內部統計'
  };
  const plantMap = Object.fromEntries(DB.catalog.plants.map(p=>[p.id,p]));
  const projectMap = Object.fromEntries(DB.catalog.projects.map(p=>[p.id,p]));
  const unitMap = Object.fromEntries(DB.catalog.units.map(u=>[u.id,u]));
  const pollutantMap = Object.fromEntries(DB.catalog.pollutants.map(p=>[p.id,p]));
  const fuelMap = Object.fromEntries(DB.catalog.fuels.map(f=>[f.id,f]));
  const sourceMap = Object.fromEntries(DB.catalog.sources.map(s=>[s.id,s]));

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

  /* ---- 資料庫子分頁狀態 ---- */
  let curDbTab = 'matrix';
  let curEmMetric = 'emission_ton';
  let curFuelScope = 'ALL';

  function buildSearchHaystack(rec){
    const plant = plantMap[rec.plant_id] || {};
    const proj = projectMap[rec.project_id] || {};
    const unit = unitMap[rec.unit_id] || {};
    const pol = pollutantMap[rec.item_id] || {};
    const fuel = fuelMap[rec.item_id] || {};
    const nat = NATURE_META[rec.value_nature] || {};
    const parts = [
      plant.name, plant.short_name, proj.name, proj.full_name, unit.name,
      rec.item_id, rec.item_label, rec.value_display, rec.unit, rec.conditions,
      rec.source_ref, rec.notes, nat.label, CAT_LABELS[rec.category],
      ...(pol.aliases || []), ...(fuel.aliases || [])
    ];
    return parts.filter(Boolean).join(' ').toLowerCase();
  }
  const EIA_INDEXED = DB.eia_records.map(r=>({rec:r, hay:buildSearchHaystack(r)}));

  /* ---- 7 案跨廠矩陣 ---- */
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
    const projects = DB.catalog.projects;
    let html = '<table class="db-matrix"><thead><tr><th class="sticky-col">指標項目</th>';
    projects.forEach(p=>{
      const pl = plantMap[p.plant_id] || {};
      html += '<th><span class="plant-dot" style="background:'+esc(pl.theme_color||'#2f4858')+'"></span>'
           + esc(p.name) + reviewBadge(p.review_status)
           + '<div style="font-size:11px;font-weight:500;opacity:.85;margin-top:3px">'
           + '<a href="'+esc(p.eia_hash)+'" style="color:#fff;text-decoration:underline">看摘要頁</a></div></th>';
    });
    html += '</tr></thead><tbody>';
    MATRIX_ROWS.forEach(row=>{
      html += '<tr><td class="sticky-col">'+esc(row.label)+'</td>';
      projects.forEach(p=>{
        const hits = DB.eia_records.filter(r=>r.project_id===p.id && row.match(r));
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

  /* ---- 環評明細快查 ---- */
  const DB_TAB_CONFIG = {
    matrix: {title:'7 項環評計畫核心指標橫向對照', cats:null},
    special: {title:'甲醛與氨氣（溢氨）專區', cats:['air_special']},
    fuel: {title:'燃料需求與溫室氣體專區', cats:['fuel','ghg']},
    air: {title:'傳統空污（NOx／PM／SOx）與總量管制', cats:['air_criteria','cap_control']},
    water: {title:'用水、回收率與溫排水條件', cats:['water']},
    all: {title:'全部環評結構化指標快查', cats:null}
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
      '<span>共符合 <b>'+filtered.length+'</b> 筆紀錄（全庫共 '+DB.eia_records.length+' 筆）</span>'
      + '<span>數值性質均依原環評文件區分，不將推估或審查中條件改稱為已核定許可值。</span>';

    if(!filtered.length){
      document.getElementById('dbListContainer').innerHTML =
        '<div class="empty-state"><h3>查無符合條件的紀錄</h3><p>請放寬關鍵字或點選「重設篩選」。</p></div>';
      return;
    }
    let html = '<table class="db-table"><thead><tr>'
      + '<th>計畫／電廠</th><th>分類</th><th>指標項目</th><th>數值與單位</th><th>性質</th><th>條件與備註</th><th>明確來源</th>'
      + '</tr></thead><tbody>';
    filtered.forEach(({rec})=>{
      const proj = projectMap[rec.project_id] || {};
      const pl = plantMap[rec.plant_id] || {};
      const src = sourceMap[rec.source_id] || {};
      const isNone = (rec.value_status==='not_listed'||rec.value_status==='not_applicable');
      const condText = [rec.conditions, rec.notes].filter(Boolean).join('；');
      html += '<tr>'
        + '<td><span class="plant-dot" style="background:'+esc(pl.theme_color||'#2f4858')+'"></span><b>'+esc(proj.name||rec.project_id)+'</b>'+reviewBadge(rec.review_status)
        + '<div><button type="button" class="jump-link" data-jump-hash="'+esc(proj.eia_hash||'#eia')+'">開啟摘要頁</button></div></td>'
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

  /* ---- 共用 SVG 趨勢折線／長條圖產生器（純原生、零外部套件） ---- */
  function renderTrendSvg(points, unitLabel, refLine){
    if(!points.length) return '';
    const W = 860, H = 300, padL = 68, padR = 28, padT = 28, padB = 48;
    const plotW = W - padL - padR, plotH = H - padT - padB;
    const vals = points.map(p=>p.value).filter(v=>typeof v==='number');
    if(refLine && typeof refLine.value==='number') vals.push(refLine.value);
    const maxV = Math.max(...vals, 1) * 1.15;
    const xPos = idx => points.length===1 ? padL + plotW/2 : padL + (idx/(points.length-1))*plotW;
    const yPos = v => padT + plotH - (v/maxV)*plotH;

    let svg = '<div class="chart-wrap"><svg viewBox="0 0 '+W+' '+H+'" role="img" aria-label="歷年趨勢圖">';
    // 水平格線
    for(let i=0;i<=4;i++){
      const v = (maxV/4)*i, y = yPos(v);
      svg += '<line x1="'+padL+'" y1="'+y.toFixed(1)+'" x2="'+(W-padR)+'" y2="'+y.toFixed(1)+'" stroke="#dce2e0" stroke-width="1"/>';
      svg += '<text x="'+(padL-8)+'" y="'+(y+4).toFixed(1)+'" text-anchor="end" font-size="11" fill="#536270">'+Math.round(v).toLocaleString('en-US')+'</text>';
    }
    svg += '<text x="'+padL+'" y="15" font-size="11.5" font-weight="700" fill="#203440">單位：'+esc(unitLabel)+'</text>';

    // 環評參考線
    if(refLine && typeof refLine.value==='number'){
      const ry = yPos(refLine.value);
      svg += '<line x1="'+padL+'" y1="'+ry.toFixed(1)+'" x2="'+(W-padR)+'" y2="'+ry.toFixed(1)+'" stroke="#c44a6a" stroke-width="2" stroke-dasharray="6,4"/>';
      svg += '<text x="'+(W-padR)+'" y="'+(ry-6).toFixed(1)+'" text-anchor="end" font-size="11.5" font-weight="700" fill="#c44a6a">'+esc(refLine.label)+'</text>';
    }

    // 折線與資料點
    const pathPts = points.map((p,i)=>xPos(i).toFixed(1)+','+yPos(p.value).toFixed(1)).join(' ');
    if(points.length>1){
      svg += '<polyline fill="none" stroke="#2f4858" stroke-width="2.5" points="'+pathPts+'"/>';
    }
    points.forEach((p,i)=>{
      const cx = xPos(i), cy = yPos(p.value);
      svg += '<circle cx="'+cx.toFixed(1)+'" cy="'+cy.toFixed(1)+'" r="5" fill="#2f4858" stroke="#fff" stroke-width="2"/>';
      svg += '<text x="'+cx.toFixed(1)+'" y="'+(cy-10).toFixed(1)+'" text-anchor="middle" font-size="11" font-weight="700" fill="#17232d">'+esc(p.display)+'</text>';
      svg += '<text x="'+cx.toFixed(1)+'" y="'+(H-padB+18)+'" text-anchor="middle" font-size="11.5" fill="#3d4d5a">'+esc(p.label)+'</text>';
      svg += '<text x="'+cx.toFixed(1)+'" y="'+(H-padB+33)+'" text-anchor="middle" font-size="10.5" fill="#7a8895">'+esc(p.subLabel||'')+'</text>';
    });
    svg += '</svg></div>';
    return svg;
  }

  /* ---- 歷年污染物分頁 ---- */
  function renderEmissions(){
    const plantId = document.getElementById('emPlantFilter').value;
    const unitId = document.getElementById('emScopeFilter').value;
    const polId = document.getElementById('emPollutantFilter').value;
    const basis = document.getElementById('emBasisFilter').value;
    const metricLabelMap = {emission_ton:'年排放量', concentration:'排放濃度', intensity:'排放強度'};

    const rows = DB.historical_emissions.filter(r=>{
      if(r.metric!==curEmMetric) return false;
      if(plantId!=='ALL' && r.plant_id!==plantId) return false;
      if(unitId!=='ALL' && r.unit_id!==unitId) return false;
      if(polId!=='ALL' && r.pollutant_id!==polId) return false;
      if(basis!=='ALL' && r.basis!==basis) return false;
      return true;
    }).sort((a,b)=>(a.year_ad-b.year_ad)||((a.period_value||0)-(b.period_value||0)));

    // 找出該電廠／污染物的環評基準作為對照卡片或參考線
    const eiaRefs = DB.eia_records.filter(r=>{
      if(plantId!=='ALL' && r.plant_id!==plantId) return false;
      if(polId!=='ALL' && r.item_id!==polId) return false;
      if(curEmMetric==='emission_ton') return r.metric==='annual_emission' && r.value_numeric!==null;
      if(curEmMetric==='concentration') return r.metric==='concentration' && r.value_numeric!==null;
      return false;
    });

    const container = document.getElementById('emContent');
    if(!rows.length){
      let refHtml = '';
      if(eiaRefs.length){
        refHtml = '<div class="ref-grid">' + eiaRefs.slice(0,6).map(r=>{
          const proj = projectMap[r.project_id]||{};
          return '<div class="ref-box"><div class="rk">'+esc(proj.name)+' · '+esc(r.item_label)+'</div>'
            + '<div class="rv">'+esc(r.value_display)+'</div>'
            + '<div class="rs">'+natureBadge(r.value_nature)+' '+esc(r.source_ref)+'</div></div>';
        }).join('') + '</div>';
      }
      container.innerHTML = '<div class="empty-state">'
        + '<h3>尚未匯入符合條件的「'+esc(metricLabelMap[curEmMetric])+'」歷年實績</h3>'
        + '<p>本頁已就緒，待你提供各電廠與機組的歷年實績資料（寫入 <code>data/historical_emissions.json</code> 並重建）後，將自動顯示年度趨勢圖、西元／民國對照表與環評上限參考線。</p>'
        + (refHtml ? '<p style="margin-top:12px;font-weight:700;color:#203440">以下先列出目前篩選條件對應之環評基準供參照：</p>'+refHtml : '')
        + '</div>';
      return;
    }

    const numericPts = rows.filter(r=>typeof r.value_numeric==='number').map(r=>({
      label: String(r.year_ad) + (r.period_type==='month'?'/'+String(r.period_value).padStart(2,'0'):(r.period_type==='quarter'?' Q'+r.period_value:'')),
      subLabel: '民國 '+(r.year_ad-1911)+' 年',
      value: r.value_numeric,
      display: r.value_display
    }));
    const refCandidate = (plantId!=='ALL' && polId!=='ALL' && eiaRefs.length===1)
      ? {value:eiaRefs[0].value_numeric, label:'環評基準：'+eiaRefs[0].value_display}
      : null;

    let html = numericPts.length ? renderTrendSvg(numericPts, rows[0].unit, refCandidate) : '';
    html += '<div class="tbl-scroll"><table class="db-table"><thead><tr>'
      + '<th>年度（西元／民國）</th><th>電廠</th><th>機組／粒度</th><th>污染物</th><th>數值</th><th>單位</th><th>統計口徑</th><th>條件與來源</th>'
      + '</tr></thead><tbody>';
    rows.forEach(r=>{
      const pl = plantMap[r.plant_id]||{};
      const u = r.unit_id==='ALL' ? '全廠合計' : ((unitMap[r.unit_id]||{}).name || r.unit_id);
      const pol = pollutantMap[r.pollutant_id]||{};
      const periodStr = r.period_type==='month' ? ('-'+String(r.period_value).padStart(2,'0')+'月')
                      : (r.period_type==='quarter' ? (' Q'+r.period_value) : '');
      html += '<tr>'
        + '<td class="num">'+r.year_ad+periodStr+'（民國 '+(r.year_ad-1911)+'）</td>'
        + '<td>'+esc(pl.short_name||r.plant_id)+'</td>'
        + '<td>'+esc(u)+'</td>'
        + '<td>'+esc(pol.name||r.pollutant_id)+'</td>'
        + '<td class="num">'+esc(r.value_display)+'</td>'
        + '<td>'+esc(r.unit)+'</td>'
        + '<td>'+esc(BASIS_LABELS[r.basis]||r.basis)+'</td>'
        + '<td>'+esc([r.conditions,r.source_ref,r.notes].filter(Boolean).join('；')||'—')+'</td>'
        + '</tr>';
    });
    html += '</tbody></table></div>';
    container.innerHTML = html;
  }

  /* ---- 歷年燃料量分頁 ---- */
  function renderFuels(){
    const plantId = document.getElementById('fuelPlantFilter').value;
    const unitId = document.getElementById('fuelUnitFilter').value;
    const fuelId = document.getElementById('fuelTypeFilter').value;
    const basis = document.getElementById('fuelBasisFilter').value;

    const rows = DB.historical_fuels.filter(r=>{
      if(curFuelScope==='plant' && r.scope_level!=='plant') return false;
      if(curFuelScope==='unit' && r.scope_level==='plant') return false;
      if(plantId!=='ALL' && r.plant_id!==plantId) return false;
      if(unitId!=='ALL' && r.unit_id!==unitId) return false;
      if(fuelId!=='ALL' && r.fuel_id!==fuelId) return false;
      if(basis!=='ALL' && r.basis!==basis) return false;
      return true;
    }).sort((a,b)=>(a.year_ad-b.year_ad)||((a.period_value||0)-(b.period_value||0)));

    const fuelRefs = DB.eia_records.filter(r=>{
      if(r.category!=='fuel' || r.item_id==='capacity') return false;
      if(plantId!=='ALL' && r.plant_id!==plantId) return false;
      if(fuelId!=='ALL' && r.item_id!==fuelId) return false;
      return true;
    });

    const container = document.getElementById('fuelContent');
    if(!rows.length){
      const refHtml = fuelRefs.length ? ('<div class="ref-grid">' + fuelRefs.slice(0,8).map(r=>{
        const proj = projectMap[r.project_id]||{};
        return '<div class="ref-box"><div class="rk">'+esc(proj.name)+' · '+esc(r.item_label)+'</div>'
          + '<div class="rv">'+esc(r.value_display)+'</div>'
          + '<div class="rs">'+esc(r.conditions||'')+'（'+esc(r.source_ref)+'）</div></div>';
      }).join('') + '</div>') : '';
      container.innerHTML = '<div class="empty-state">'
        + '<h3>尚未匯入符合條件的歷年燃料使用量實績</h3>'
        + '<p>本頁已就緒，待你提供各電廠與機組歷年燃料量資料（寫入 <code>data/historical_fuels.json</code> 並重建）後，將自動顯示年度燃料趨勢圖與明細表。</p>'
        + (refHtml ? '<p style="margin-top:12px;font-weight:700;color:#203440">以下為目前已建庫之各廠環評設計燃料需求量供參照：</p>'+refHtml : '')
        + '</div>';
      return;
    }

    const numericPts = rows.filter(r=>typeof r.value_numeric==='number').map(r=>({
      label: String(r.year_ad) + (r.period_type==='month'?'/'+String(r.period_value).padStart(2,'0'):(r.period_type==='quarter'?' Q'+r.period_value:'')),
      subLabel: '民國 '+(r.year_ad-1911)+' 年',
      value: r.value_numeric,
      display: r.value_display
    }));
    let html = numericPts.length ? renderTrendSvg(numericPts, rows[0].unit, null) : '';
    html += '<div class="tbl-scroll"><table class="db-table"><thead><tr>'
      + '<th>年度（西元／民國）</th><th>電廠</th><th>機組／粒度</th><th>燃料別</th><th>使用量</th><th>單位</th><th>發電量（MWh）</th><th>來源與備註</th>'
      + '</tr></thead><tbody>';
    rows.forEach(r=>{
      const pl = plantMap[r.plant_id]||{};
      const u = r.unit_id==='ALL' ? '全廠合計' : ((unitMap[r.unit_id]||{}).name || r.unit_id);
      const fl = fuelMap[r.fuel_id]||{};
      html += '<tr>'
        + '<td class="num">'+r.year_ad+'（民國 '+(r.year_ad-1911)+'）</td>'
        + '<td>'+esc(pl.short_name||r.plant_id)+'</td>'
        + '<td>'+esc(u)+'</td>'
        + '<td>'+esc(fl.name||r.fuel_id)+'</td>'
        + '<td class="num">'+esc(r.value_display)+'</td>'
        + '<td>'+esc(r.unit)+'</td>'
        + '<td class="num">'+(r.generation_mwh!=null?Number(r.generation_mwh).toLocaleString('en-US'):'—')+'</td>'
        + '<td>'+esc([BASIS_LABELS[r.basis]||r.basis, r.source_ref, r.notes].filter(Boolean).join('；'))+'</td>'
        + '</tr>';
    });
    html += '</tbody></table></div>';
    container.innerHTML = html;
  }

  /* ---- 下拉選單與事件初始化 ---- */
  function populateDbSelects(){
    const dbPlant = document.getElementById('dbPlantFilter');
    dbPlant.innerHTML = '<option value="ALL">全部電廠與環評案</option>'
      + DB.catalog.projects.map(p=>'<option value="'+esc(p.id)+'">'+esc(p.name)+(p.review_status==='under_review'?'（審查中）':'')+'</option>').join('');

    const dbNature = document.getElementById('dbNatureFilter');
    dbNature.innerHTML = '<option value="ALL">全部性質</option>'
      + Object.entries(NATURE_META).map(([k,v])=>'<option value="'+k+'">'+esc(v.label)+'</option>').join('');

    const plantOpts = '<option value="ALL">全部電廠</option>'
      + DB.catalog.plants.map(p=>'<option value="'+esc(p.id)+'">'+esc(p.name)+'</option>').join('');
    document.getElementById('emPlantFilter').innerHTML = plantOpts;
    document.getElementById('fuelPlantFilter').innerHTML = plantOpts;

    const unitOpts = '<option value="ALL">全廠／全部機組</option>'
      + DB.catalog.units.map(u=>'<option value="'+esc(u.id)+'">'+esc((plantMap[u.plant_id]||{}).short_name+' · '+u.name)+'</option>').join('');
    document.getElementById('emScopeFilter').innerHTML = unitOpts;
    document.getElementById('fuelUnitFilter').innerHTML = unitOpts;

    document.getElementById('emPollutantFilter').innerHTML = '<option value="ALL">全部污染物</option>'
      + DB.catalog.pollutants.map(p=>'<option value="'+esc(p.id)+'">'+esc(p.name)+'</option>').join('');
    document.getElementById('fuelTypeFilter').innerHTML = '<option value="ALL">全部燃料</option>'
      + DB.catalog.fuels.map(f=>'<option value="'+esc(f.id)+'">'+esc(f.name)+'</option>').join('');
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
    ['emPlantFilter','emScopeFilter','emPollutantFilter','emBasisFilter'].forEach(id=>{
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
    ['fuelPlantFilter','fuelUnitFilter','fuelTypeFilter','fuelBasisFilter'].forEach(id=>{
      document.getElementById(id).addEventListener('change', renderFuels);
    });
  }

  document.getElementById('dbListContainer').addEventListener('click',e=>{
    const btn = e.target.closest('[data-jump-hash]');
    if(btn) location.hash = btn.dataset.jumpHash;
  });

  populateDbSelects();
  renderMatrix();
  bindDbEvents();
  renderEmissions();
  renderFuels();
"""
