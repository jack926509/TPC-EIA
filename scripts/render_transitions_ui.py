#!/usr/bin/env python3
"""產生「機組更迭與排量」互動式工作區（台中一期→二期機組盤面、堆疊柱狀/折線連動圖與對照表）。"""

from __future__ import annotations

TRANSITIONS_CSS = """
  /* ===== 機組更迭與排量互動工作區 ===== */
  .tr-node-bar{display:flex;gap:6px;flex-wrap:wrap;align-items:center;margin:0 0 14px}
  .tr-node-group{display:flex;gap:5px;flex-wrap:wrap;align-items:center;padding:6px 8px;
    background:#f2f5f4;border:1px solid var(--line);border-radius:10px}
  .tr-group-lbl{font-size:11.5px;font-weight:800;color:#2f4858;padding:0 4px;white-space:nowrap}
  .tr-node-btn{min-height:40px;padding:5px 10px;border-radius:8px;border:1px solid var(--rule);
    background:#fff;color:#2f4858;font:inherit;font-size:12.5px;font-weight:700;cursor:pointer;
    font-variant-numeric:tabular-nums;transition:background .14s ease-out,color .14s ease-out,border-color .14s ease-out}
  .tr-node-btn.p2{border-color:#b7d4cf;color:#0c5c52}
  .tr-node-btn.on{background:#0f7a6e;color:#fff;border-color:#0f7a6e;box-shadow:0 1px 4px rgba(15,122,110,.25)}
  .tr-step-ctrls{display:flex;gap:6px;margin-left:auto}
  .tr-step-btn{min-height:40px;padding:6px 12px;border-radius:8px;border:1px solid var(--rule);
    background:#fff;color:#203440;font:inherit;font-size:13px;font-weight:700;cursor:pointer}
  .tr-step-btn:hover{background:#eaf0f3}

  /* 16 部機組視覺狀態盤面 */
  .tr-stage-grid{display:grid;grid-template-columns:minmax(0,1.25fr) minmax(0,1fr);gap:16px;align-items:start}
  .unit-board{background:#f8faf9;border:1px solid var(--line);border-radius:12px;padding:16px}
  .unit-row-lbl{font-size:12px;font-weight:800;color:#3d4d5a;margin:0 0 8px;display:flex;justify-content:space-between;align-items:center}
  .unit-row-lbl+.unit-cells{margin-bottom:14px}
  .unit-cells{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:7px}
  .unit-cells.gas-cells{grid-template-columns:repeat(6,minmax(0,1fr))}
  .u-cell{padding:9px 6px;border-radius:9px;text-align:center;font-size:12px;font-weight:800;
    border:1.5px solid transparent;line-height:1.25;transition:background .15s ease-out,border-color .15s ease-out}
  .u-cell small{display:block;font-size:10.5px;font-weight:600;margin-top:3px;opacity:.92}
  .u-coal-active{background:#374957;color:#fff;border-color:#26343f}
  .u-coal-seasonal{background:#5c6f7e;color:#fff;border-color:#485a68}
  .u-coal-standby{background:#fbf0e2;color:#8c5218;border-color:#c98a3e;border-style:dashed}
  .u-coal-emergency{background:#f9eae4;color:#9b4520;border-color:#c46a45;border-style:dashed}
  .u-coal-decomm{background:#ecefef;color:#8996a0;border-color:#d4dada;text-decoration:line-through}
  .u-gas-active{background:#0f7a6e;color:#fff;border-color:#0b5e55}
  .u-gas-unbuilt{background:#f4f6f5;color:#9aa6b2;border-color:#d5dddb;border-style:dashed}
  .unit-legend{display:flex;flex-wrap:wrap;gap:10px;margin-top:12px;padding-top:10px;border-top:1px solid var(--line);font-size:11.5px;color:var(--ink-soft)}
  .unit-legend span{display:inline-flex;align-items:center;gap:5px}
  .unit-legend i{display:inline-block;width:12px;height:12px;border-radius:3px}

  .stage-detail{background:#fff;border:1px solid var(--line);border-radius:12px;padding:16px 18px}
  .stage-detail-head{display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;margin-bottom:8px}
  .stage-detail h3{margin:0;font-size:19px;color:#17232d}
  .stage-rule{margin:8px 0 12px;padding:10px 12px;background:#f5f8f7;border-left:4px solid #0f7a6e;
    border-radius:0 8px 8px 0;font-size:13px;line-height:1.6;color:#2b3a47}
  .stage-metrics{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px}
  .sm-box{padding:10px;background:#f7f9f8;border:1px solid var(--line);border-radius:9px}
  .sm-box .k{font-size:11px;color:var(--ink-soft);font-weight:700}
  .sm-box .v{font-size:16.5px;font-weight:800;color:#17232d;font-variant-numeric:tabular-nums;margin-top:2px}
  .sm-box .d{font-size:11px;font-weight:700;color:#0f6e54;margin-top:2px;font-variant-numeric:tabular-nums}
  .stage-src{margin-top:10px;font-size:11.5px;color:var(--ink-soft)}

  /* 圖表控制列與互動 Tooltip */
  .tr-ctrl-row{display:flex;flex-wrap:wrap;gap:10px;align-items:center;justify-content:space-between;margin:0 0 12px}
  .seg-group{display:inline-flex;gap:4px;padding:4px;background:#e8eeed;border-radius:10px;border:1px solid var(--line);flex-wrap:wrap}
  .seg-group button{min-height:40px;padding:6px 12px;border-radius:7px;border:0;background:transparent;
    color:#3d4d5a;font:inherit;font-size:13px;font-weight:700;cursor:pointer}
  .seg-group button.on{background:#2f4858;color:#fff}
  .tr-check{display:inline-flex;align-items:center;gap:6px;font-size:13px;font-weight:700;color:#203440;
    padding:8px 12px;background:#f4f7f6;border:1px solid var(--line);border-radius:9px;cursor:pointer;min-height:40px}
  .tr-check input{width:16px;height:16px;accent-color:#0f7a6e}
  .tr-chart-stage{position:relative;background:#fbfcfc;border:1px solid var(--line);border-radius:12px;padding:14px 12px 10px;overflow-x:auto}
  .tr-chart-stage svg{display:block;width:100%;min-width:760px;height:auto}
  .tr-hover-bar{margin:0 0 10px;padding:9px 12px;background:#eef4f3;border:1px solid #cfe0dd;border-radius:9px;
    font-size:13px;color:#17232d;display:flex;flex-wrap:wrap;gap:14px;align-items:center;min-height:42px}
  .tr-hover-bar b{color:#0c5c52;font-variant-numeric:tabular-nums}
  .tr-svg-col{cursor:pointer}
  .tr-svg-col:hover .col-bg{fill:#e3f1ee;opacity:.55}
  .tr-svg-col.is-sel .col-bg{fill:#d7ece8;opacity:.75}
  .tr-table-row-sel td{background:#e7f3f0 !important}
  .tr-table-click tbody tr{cursor:pointer}

  @media(max-width:960px){
    .tr-stage-grid{grid-template-columns:1fr}
    .unit-cells.gas-cells{grid-template-columns:repeat(3,minmax(0,1fr))}
  }
  @media(max-width:880px){
    .tr-node-bar{flex-direction:column;align-items:stretch}
    .tr-node-group{overflow-x:auto;flex-wrap:nowrap}
    .tr-node-btn{flex:0 0 auto;white-space:nowrap}
    .tr-step-ctrls{margin-left:0}
    .unit-cells{grid-template-columns:repeat(5,minmax(0,1fr));gap:5px}
    .u-cell{padding:7px 3px;font-size:11px}
    .stage-metrics{grid-template-columns:repeat(2,minmax(0,1fr))}
  }
"""


def render_transitions_panel() -> str:
    """輸出『機組更迭與排量』獨立主工作區 DOM。"""
    return '''<section class="ws-panel" id="ws-transitions" role="tabpanel" aria-labelledby="wstab-transitions" hidden>
  <header class="db-hero">
    <div class="hero-kicker">全廠機組更迭・空污排放・用煤量整合推估</div>
    <h1>台中電廠一期 → 二期｜機組數更迭與排放量預估</h1>
    <p class="hero-subtitle">串聯一期環說書第七章（107～114 年逐年推估，含最劣／常態情境）與二期環說書第七章（#3～#6 氣商轉 5 階段、燃煤除役／轉緊急備用、用煤量與溫室氣體）。點選任一年度或圖表長條即可聯動檢視全廠 16 部機組狀態。</p>
    <div class="db-kpis">
      <div class="db-kpi"><div class="v">10 煤 → 0 煤常態</div><div class="l">煤#1～#4 除役拆除；煤#5～#10 轉緊急備用</div></div>
      <div class="db-kpi"><div class="v">0 氣 → 6 氣商轉</div><div class="l">一期 2 部（≤260 萬瓩）＋二期 4 部（≤550 萬瓩）</div></div>
      <div class="db-kpi"><div class="v">29,700 → 4,936 噸</div><div class="l">PM＋SOx＋NOx 合計較 107 年減量 83.4%</div></div>
      <div class="db-kpi"><div class="v">1,597 → 0 萬噸煤</div><div class="l">終期發電無煤化（緊急備用測試上限 10 萬噸/年）</div></div>
    </div>
  </header>

  <div class="subtab-bar" id="trPlantTabs" role="tablist" aria-label="電廠機組更迭分頁">
    <button id="trptab-taichung" class="on" role="tab" aria-selected="true" tabindex="0" data-trplant="taichung">台中電廠（一期 → 二期全歷程）</button>
  </div>

  <div class="db-card">
    <h2>一、全廠 16 部機組狀態更迭互動盤面（點擊年度／階段或圖表聯動）</h2>
    <p class="db-card-sub">一期按「107～114 逐年」呈現，二期按「燃氣 #3～#6 商轉次年度」階段呈現；涵蓋二期商轉穩定前 1 年過渡期最大機組數與緊急備用電力設施規定。</p>
    <div class="tr-node-bar" id="trNodeBar"></div>
    <div class="tr-stage-grid">
      <div class="unit-board" id="trUnitBoard"></div>
      <div class="stage-detail" id="trStageDetail"></div>
    </div>
  </div>

  <div class="db-card">
    <h2>二、互動式趨勢圖表（空污排放・用煤量・機組數・溫室氣體）</h2>
    <div class="subtab-bar" id="trChartModeTabs" role="tablist" aria-label="圖表主題分頁">
      <button id="trmode-emissions" class="on" role="tab" aria-selected="true" tabindex="0" data-mode="emissions">空污排放＋機組數連動</button>
      <button id="trmode-coal" role="tab" aria-selected="false" tabindex="-1" data-mode="coal">用煤量＋空污總量連動</button>
      <button id="trmode-co2e" role="tab" aria-selected="false" tabindex="-1" data-mode="co2e">溫室氣體（CO₂e）演變</button>
    </div>

    <div class="tr-ctrl-row" id="trChartCtrls">
      <div class="seg-group" id="trPollutantSeg" role="group" aria-label="選擇污染物">
        <button type="button" class="on" data-pol="total">三項合計</button>
        <button type="button" data-pol="pm">粒狀物 PM</button>
        <button type="button" data-pol="sox">硫氧化物 SOx</button>
        <button type="button" data-pol="nox">氮氧化物 NOx</button>
      </div>
      <div class="seg-group" id="trScenarioSeg" role="group" aria-label="一期情境切換">
        <button type="button" class="on" data-scen="worst">一期：最劣情境（表 7.1.2-13）</button>
        <button type="button" data-scen="normal">一期：常態情境（表 7.1.2-14，銜接二期）</button>
      </div>
      <div class="seg-group" id="trChartTypeSeg" role="group" aria-label="圖表類型">
        <button type="button" class="on" data-ctype="bar">柱狀圖</button>
        <button type="button" data-ctype="line">折線圖</button>
      </div>
      <label class="tr-check" id="trOverlayWrap">
        <input type="checkbox" id="trOverlayUnits" checked> 疊加燃煤／燃氣機組數折線
      </label>
    </div>

    <div class="tr-hover-bar" id="trHoverBar">移動滑鼠至圖表欄位查看詳細數據，點擊欄位可立即切換上方機組盤面。</div>
    <div class="tr-chart-stage" id="trChartStage"></div>
    <div class="chart-legend" id="trChartLegend"></div>
  </div>

  <div class="db-card">
    <h2 id="trP1TableTitle">三、台中一期全廠逐年空污排放量及減量效益推估（107～114 年）</h2>
    <p class="db-card-sub" id="trP1TableSub">對應一期第七章表 7.1.2-13（最劣情境）／表 7.1.2-14（常態情境）；保留原表「-」不填 0。點擊任一列可連動上方機組盤面。</p>
    <div class="tbl-scroll" id="trP1TableWrap"></div>
  </div>

  <div class="db-card">
    <h2>四、台中二期各商轉階段機組更迭、空污、用煤量與溫室氣體總表</h2>
    <p class="db-card-sub">對應二期第七章表 7.1.2-10、表 7.1.2-11（註 2：銜接自一期常態終期 8,423 噸）、圖 7.1.2-5 與表 7.1.3-3；點擊任一列可連動上方機組盤面。</p>
    <div class="tbl-scroll" id="trP2TableWrap"></div>
  </div>
</section>'''


TRANSITIONS_SCRIPT = """
  /* ==== 機組更迭與排量互動模組 ==== */
  (function initTransitions(){
    const trList = DB.unit_transitions || [];
    if(!trList.length) return;
    const trData = trList[0]; // 台中一期→二期
    const timeline = [
      ...trData.phase1_yearly.map(d=>({kind:'p1', id:d.id, short:d.short_label, label:d.label, raw:d})),
      ...trData.phase2_stages.map(d=>({kind:'p2', id:d.id, short:d.short_label, label:d.label, raw:d}))
    ];
    let selIdx = 7; // 預設定位在 114 年（一期終期／銜接點）或可點任意節點
    let chartMode = 'emissions'; // emissions | coal | co2e
    let polKey = 'total';        // total | pm | sox | nox
    let p1Scen = 'worst';        // worst | normal
    let chartType = 'bar';       // bar | line
    let overlayUnits = true;

    const COAL_LABELS = {
      active:['運轉','u-coal-active'],
      standby_seasonal:['空品季停','u-coal-seasonal'],
      standby:['一期備用','u-coal-standby'],
      emergency:['緊急備用','u-coal-emergency'],
      decommissioned:['除役拆除','u-coal-decomm']
    };
    const GAS_LABELS = {
      active:['商轉運轉','u-gas-active'],
      unbuilt:['尚未商轉','u-gas-unbuilt']
    };
    const POL_NAMES = {total:'三項合計（PM+SOx+NOx）', pm:'粒狀污染物（PM）', sox:'硫氧化物（SOx）', nox:'氮氧化物（NOx）'};

    function fmtNum(v){ return v==null ? '—' : Number(v).toLocaleString('en-US'); }
    function fmtDash(v){ return v==null ? '-' : Number(v).toLocaleString('en-US'); }
    function pctVsBase(val, base){
      if(val==null || !base) return '';
      const pct = ((val - base) / base) * 100;
      return (pct>0?'+':'') + pct.toFixed(1) + '%';
    }
    function getP1Val(d, scen, pol){
      const sc = d[scen];
      if(pol==='total') return {
        coal: (sc.pm.coal||0)+(sc.sox.coal||0)+(sc.nox.coal||0),
        gas: (sc.pm.gas!=null||sc.sox.gas!=null||sc.nox.gas!=null) ? ((sc.pm.gas||0)+(sc.sox.gas||0)+(sc.nox.gas||0)) : null,
        total: sc.pm.total + sc.sox.total + sc.nox.total
      };
      return sc[pol];
    }
    function getBase(pol){
      const b = trData.baseline_107;
      return pol==='total' ? b.total : b[pol];
    }

    function renderNodeBar(){
      const p1Btns = timeline.filter(t=>t.kind==='p1').map((t,i)=>
        '<button type="button" class="tr-node-btn'+(i===selIdx?' on':'')+'" data-idx="'+i+'">'+esc(t.short)+'</button>'
      ).join('');
      const offset = trData.phase1_yearly.length;
      const p2Btns = timeline.filter(t=>t.kind==='p2').map((t,j)=>{
        const idx = offset + j;
        return '<button type="button" class="tr-node-btn p2'+(idx===selIdx?' on':'')+'" data-idx="'+idx+'">'+esc(t.short)+'</button>';
      }).join('');
      document.getElementById('trNodeBar').innerHTML =
        '<div class="tr-node-group"><span class="tr-group-lbl">一期逐年（民國）</span>'+p1Btns+'</div>'
        + '<div class="tr-node-group"><span class="tr-group-lbl">二期商轉階段</span>'+p2Btns+'</div>'
        + '<div class="tr-step-ctrls">'
        + '<button type="button" class="tr-step-btn" id="trPrevBtn">◀ 上一階段</button>'
        + '<button type="button" class="tr-step-btn" id="trNextBtn">下一階段 ▶</button>'
        + '</div>';
      document.querySelectorAll('#trNodeBar .tr-node-btn').forEach(b=>{
        b.addEventListener('click',()=>selectNode(Number(b.dataset.idx)));
      });
      document.getElementById('trPrevBtn').addEventListener('click',()=>selectNode((selIdx-1+timeline.length)%timeline.length));
      document.getElementById('trNextBtn').addEventListener('click',()=>selectNode((selIdx+1)%timeline.length));
    }

    function renderUnitBoardAndDetail(){
      const item = timeline[selIdx];
      const d = item.raw;
      const coalNames = trData.unit_layout.coal_units;
      const gasNames = trData.unit_layout.gas_units;

      const coalHtml = d.coal_statuses.map((st,i)=>{
        const [lbl, cls] = COAL_LABELS[st] || [st,'u-coal-active'];
        return '<div class="u-cell '+cls+'">'+esc(coalNames[i])+'<small>'+esc(lbl)+'</small></div>';
      }).join('');
      const gasHtml = d.gas_statuses.map((st,i)=>{
        const [lbl, cls] = GAS_LABELS[st] || [st,'u-gas-unbuilt'];
        return '<div class="u-cell '+cls+'">'+esc(gasNames[i])+'<small>'+esc(lbl)+'</small></div>';
      }).join('');

      const activeCoalCount = item.kind==='p1' ? d.coal_active_max : d.coal_active;
      const standbyCoal = d.coal_standby || 0;
      const emergCoal = d.coal_emergency || 0;
      const decommCoal = d.coal_decommissioned || 0;

      document.getElementById('trUnitBoard').innerHTML =
        '<div class="unit-row-lbl"><span>既有燃煤機組（#1～#10）</span><span>常態 '+activeCoalCount+' · 備用 '+standbyCoal+' · 緊備 '+emergCoal+' · 除役 '+decommCoal+'</span></div>'
        + '<div class="unit-cells">'+coalHtml+'</div>'
        + '<div class="unit-row-lbl"><span>新建燃氣複循環機組（一期 #1～#2 ＋ 二期 #3～#6）</span><span>商轉運轉 '+d.gas_active+' / 6 部</span></div>'
        + '<div class="unit-cells gas-cells">'+gasHtml+'</div>'
        + '<div class="unit-legend">'
        + '<span><i style="background:#374957"></i>常態燃煤</span>'
        + '<span><i style="background:#5c6f7e"></i>空品季降載停機</span>'
        + '<span><i style="background:#fbf0e2;border:1.5px dashed #c98a3e"></i>一期備用（≤240hr）</span>'
        + '<span><i style="background:#f9eae4;border:1.5px dashed #c46a45"></i>緊急備用（≤720hr）</span>'
        + '<span><i style="background:#ecefef;border:1px solid #d4dada"></i>除役拆除</span>'
        + '<span><i style="background:#0f7a6e"></i>燃氣商轉</span>'
        + '<span><i style="background:#f4f6f5;border:1.5px dashed #d5dddb"></i>尚未商轉</span>'
        + '</div>';

      // 右側明細卡
      let pmV, soxV, noxV, totV, coalV, co2V, ruleText, badgeHtml;
      if(item.kind==='p1'){
        const sc = d[p1Scen];
        pmV = sc.pm.total; soxV = sc.sox.total; noxV = sc.nox.total;
        totV = pmV + soxV + noxV;
        coalV = d.coal_use_10k_ton!=null ? (fmtNum(d.coal_use_10k_ton)+' 萬噸（107 實際）') : '一期各年未單列（詳註）';
        const c2 = p1Scen==='worst' ? d.co2e_worst_10k_ton : d.co2e_normal_10k_ton;
        co2V = c2!=null ? (fmtNum(c2)+' 萬噸') : '僅列 107 / 114 年';
        ruleText = p1Scen==='worst' ? d.dispatch_worst : d.dispatch_normal;
        badgeHtml = '<span class="badge '+(p1Scen==='worst'?'b-cap':'b-commit')+'">'
          + (p1Scen==='worst'?'一期最劣情境（表 7.1.2-13）':'一期常態情境（表 7.1.2-14）')+'</span>';
      } else {
        pmV = d.pm; soxV = d.sox; noxV = d.nox; totV = d.total;
        coalV = fmtNum(d.coal_use_10k_ton)+' 萬噸'+(d.emergency_coal_cap_10k_ton?'（緊備測試≤'+d.emergency_coal_cap_10k_ton+'萬噸）':'');
        co2V = fmtNum(d.co2e_10k_ton)+' 萬噸';
        ruleText = '<b>機組組合：</b>'+esc(d.unit_summary)+'<br><b>過渡與調度：</b>'+esc(d.transition_max_note);
        badgeHtml = '<span class="badge b-contract">二期商轉階段（表 7.1.2-10～11）</span>';
      }

      document.getElementById('trStageDetail').innerHTML =
        '<div class="stage-detail-head"><h3>'+esc(d.label)+' · '+esc(d.phase_tag)+'</h3>'+badgeHtml+'</div>'
        + '<div class="stage-rule">'+(item.kind==='p1'?esc(ruleText):ruleText)+'</div>'
        + '<div class="stage-metrics">'
        + '<div class="sm-box"><div class="k">粒狀污染物 (PM)</div><div class="v">'+fmtNum(pmV)+' 噸</div><div class="d">較 107 年 '+pctVsBase(pmV,trData.baseline_107.pm)+'</div></div>'
        + '<div class="sm-box"><div class="k">硫氧化物 (SOx)</div><div class="v">'+fmtNum(soxV)+' 噸</div><div class="d">較 107 年 '+pctVsBase(soxV,trData.baseline_107.sox)+'</div></div>'
        + '<div class="sm-box"><div class="k">氮氧化物 (NOx)</div><div class="v">'+fmtNum(noxV)+' 噸</div><div class="d">較 107 年 '+pctVsBase(noxV,trData.baseline_107.nox)+'</div></div>'
        + '<div class="sm-box"><div class="k">三項空污合計</div><div class="v">'+fmtNum(totV)+' 噸</div><div class="d">較 107 年 '+pctVsBase(totV,trData.baseline_107.total)+'</div></div>'
        + '<div class="sm-box"><div class="k">常態用煤量</div><div class="v" style="font-size:14px">'+esc(coalV)+'</div></div>'
        + '<div class="sm-box"><div class="k">全廠溫室氣體</div><div class="v" style="font-size:14px">'+esc(co2V)+'</div></div>'
        + '</div>'
        + '<div class="stage-src">明確來源：'+esc(d.source_ref)+'</div>';
    }

    function updateHoverBar(infoHtml){
      document.getElementById('trHoverBar').innerHTML = infoHtml;
    }

    function renderChart(){
      // 控制列顯示切換
      const isEm = chartMode==='emissions';
      document.getElementById('trPollutantSeg').hidden = !isEm;
      document.getElementById('trScenarioSeg').hidden = (chartMode==='coal');
      document.getElementById('trOverlayWrap').hidden = !isEm;

      if(chartMode==='emissions') renderEmissionsChart();
      else if(chartMode==='coal') renderCoalChart();
      else renderCo2eChart();
    }

    function renderEmissionsChart(){
      const W = 980, H = 370, padL = 72, padR = 56, padT = 36, padB = 64;
      const plotW = W - padL - padR, plotH = H - padT - padB;
      const N = timeline.length;
      const baseVal = getBase(polKey);

      const pts = timeline.map((t,idx)=>{
        if(t.kind==='p1'){
          const v = getP1Val(t.raw, p1Scen, polKey);
          return {
            idx, kind:'p1', label:t.short, fullLabel:t.label,
            coal:v.coal, gas:v.gas||0, total:v.total,
            coalUnits:t.raw.coal_active_max, gasUnits:t.raw.gas_active,
            info:'<b>'+esc(t.label)+'</b>（一期'+(p1Scen==='worst'?'最劣':'常態')+'）｜燃煤 <b>'+fmtNum(v.coal)+'</b> ＋ 燃氣 <b>'+fmtDash(v.gas)+'</b> ＝ 全廠 <b>'+fmtNum(v.total)+'</b> 噸（較 107 年 '+pctVsBase(v.total,baseVal)+'）｜機組：'+t.raw.coal_active_max+' 煤 + '+t.raw.gas_active+' 氣'
          };
        } else {
          const v = polKey==='total' ? t.raw.total : t.raw[polKey];
          return {
            idx, kind:'p2', label:t.short, fullLabel:t.label,
            coal:0, gas:0, total:v,
            coalUnits:t.raw.coal_active, gasUnits:t.raw.gas_active,
            info:'<b>'+esc(t.label)+'</b>（二期表 7.1.2-11）｜全廠推估 <b>'+fmtNum(v)+'</b> 噸（較 107 年 '+pctVsBase(v,baseVal)+'）｜常態：'+t.raw.coal_active+' 煤 + '+t.raw.gas_active+' 氣（緊備 '+t.raw.coal_emergency+' 煤）'
          };
        }
      });

      const maxV = Math.max(...pts.map(p=>p.total), 1) * 1.16;
      const colW = plotW / N;
      const xCenter = i => padL + colW * i + colW / 2;
      const yVal = v => padT + plotH - (v / maxV) * plotH;
      const yUnit = u => padT + plotH - (u / 10) * plotH;

      let svg = '<svg viewBox="0 0 '+W+' '+H+'" role="img" aria-label="台中電廠全廠空污排放與機組數連動圖">';
      // Y 軸網格
      for(let i=0;i<=4;i++){
        const v = (maxV/4)*i, y = yVal(v);
        svg += '<line x1="'+padL+'" y1="'+y.toFixed(1)+'" x2="'+(W-padR)+'" y2="'+y.toFixed(1)+'" stroke="#e2e7e6" stroke-width="1"/>';
        svg += '<text x="'+(padL-8)+'" y="'+(y+4).toFixed(1)+'" text-anchor="end" font-size="11" fill="#536270">'+Math.round(v).toLocaleString('en-US')+'</text>';
      }
      svg += '<text x="'+padL+'" y="18" font-size="11.5" font-weight="800" fill="#203440">'+esc(POL_NAMES[polKey])+'（噸/年）</text>';

      // 右軸：機組數 0~10 部
      if(overlayUnits){
        for(let u=0;u<=10;u+=2){
          const yu = yUnit(u);
          svg += '<text x="'+(W-padR+8)+'" y="'+(yu+4).toFixed(1)+'" text-anchor="start" font-size="10.5" fill="#536270">'+u+' 部</text>';
        }
        svg += '<text x="'+(W-padR)+'" y="18" text-anchor="end" font-size="11" font-weight="700" fill="#0f7a6e">常態機組數（部）</text>';
      }

      // 一期／二期分隔虛線
      const splitX = padL + colW * trData.phase1_yearly.length;
      svg += '<line x1="'+splitX.toFixed(1)+'" y1="'+(padT-4)+'" x2="'+splitX.toFixed(1)+'" y2="'+(H-padB+10)+'" stroke="#9b5426" stroke-width="1.5" stroke-dasharray="5,4"/>';
      svg += '<text x="'+(splitX-8).toFixed(1)+'" y="'+(padT+10)+'" text-anchor="end" font-size="10.5" font-weight="700" fill="#536270">← 一期逐年（煤+氣拆分）</text>';
      svg += '<text x="'+(splitX+8).toFixed(1)+'" y="'+(padT+10)+'" text-anchor="start" font-size="10.5" font-weight="700" fill="#0c5c52">二期商轉階段（全廠合計）→</text>';

      // 柱狀或折線
      const barW = Math.min(36, colW * 0.54);
      if(chartType==='bar'){
        pts.forEach((p,i)=>{
          const cx = xCenter(i), bx = cx - barW/2;
          svg += '<g class="tr-svg-col'+(i===selIdx?' is-sel':'')+'" data-idx="'+i+'">';
          svg += '<rect class="col-bg" x="'+(padL+colW*i+2).toFixed(1)+'" y="'+padT+'" width="'+(colW-4).toFixed(1)+'" height="'+plotH+'" fill="transparent" rx="4"/>';
          if(p.kind==='p1'){
            const yCoal = yVal(p.coal), hCoal = (padT+plotH) - yCoal;
            svg += '<rect x="'+bx.toFixed(1)+'" y="'+yCoal.toFixed(1)+'" width="'+barW.toFixed(1)+'" height="'+hCoal.toFixed(1)+'" fill="#485a68" rx="2"/>';
            if(p.gas>0){
              const yTot = yVal(p.total), hGas = yCoal - yTot;
              svg += '<rect x="'+bx.toFixed(1)+'" y="'+yTot.toFixed(1)+'" width="'+barW.toFixed(1)+'" height="'+Math.max(hGas,2).toFixed(1)+'" fill="#0f7a6e" rx="2"/>';
            }
          } else {
            const yTot = yVal(p.total), hTot = (padT+plotH) - yTot;
            svg += '<rect x="'+bx.toFixed(1)+'" y="'+yTot.toFixed(1)+'" width="'+barW.toFixed(1)+'" height="'+hTot.toFixed(1)+'" fill="#2f6f8f" rx="3"/>';
          }
          svg += '<text x="'+cx.toFixed(1)+'" y="'+(yVal(p.total)-6).toFixed(1)+'" text-anchor="middle" font-size="10.5" font-weight="800" fill="#17232d">'+p.total.toLocaleString('en-US')+'</text>';
          svg += '<text x="'+cx.toFixed(1)+'" y="'+(H-padB+18)+'" text-anchor="middle" font-size="11" font-weight="700" fill="#203440">'+esc(p.label)+'</text>';
          const pct = pctVsBase(p.total, baseVal);
          if(pct && i>0) svg += '<text x="'+cx.toFixed(1)+'" y="'+(H-padB+34)+'" text-anchor="middle" font-size="10" fill="#0f6e54">'+pct+'</text>';
          svg += '</g>';
        });
      } else {
        // 折線圖（一期與二期分兩段連線，虛線銜接）
        const p1Pts = pts.filter(p=>p.kind==='p1');
        const p2Pts = pts.filter(p=>p.kind==='p2');
        svg += '<polyline fill="none" stroke="#374957" stroke-width="2.8" points="'+p1Pts.map(p=>xCenter(p.idx).toFixed(1)+','+yVal(p.total).toFixed(1)).join(' ')+'"/>';
        svg += '<line x1="'+xCenter(p1Pts[p1Pts.length-1].idx).toFixed(1)+'" y1="'+yVal(p1Pts[p1Pts.length-1].total).toFixed(1)+'" x2="'+xCenter(p2Pts[0].idx).toFixed(1)+'" y2="'+yVal(p2Pts[0].total).toFixed(1)+'" stroke="#9b5426" stroke-width="2" stroke-dasharray="4,4"/>';
        svg += '<polyline fill="none" stroke="#2f6f8f" stroke-width="2.8" points="'+p2Pts.map(p=>xCenter(p.idx).toFixed(1)+','+yVal(p.total).toFixed(1)).join(' ')+'"/>';
        pts.forEach((p,i)=>{
          const cx = xCenter(i), cy = yVal(p.total);
          svg += '<g class="tr-svg-col'+(i===selIdx?' is-sel':'')+'" data-idx="'+i+'">';
          svg += '<rect class="col-bg" x="'+(padL+colW*i+2).toFixed(1)+'" y="'+padT+'" width="'+(colW-4).toFixed(1)+'" height="'+plotH+'" fill="transparent" rx="4"/>';
          svg += '<circle cx="'+cx.toFixed(1)+'" cy="'+cy.toFixed(1)+'" r="5.5" fill="'+(p.kind==='p1'?'#374957':'#2f6f8f')+'" stroke="#fff" stroke-width="2"/>';
          svg += '<text x="'+cx.toFixed(1)+'" y="'+(cy-10).toFixed(1)+'" text-anchor="middle" font-size="10.5" font-weight="800" fill="#17232d">'+p.total.toLocaleString('en-US')+'</text>';
          svg += '<text x="'+cx.toFixed(1)+'" y="'+(H-padB+18)+'" text-anchor="middle" font-size="11" font-weight="700" fill="#203440">'+esc(p.label)+'</text>';
          const pct = pctVsBase(p.total, baseVal);
          if(pct && i>0) svg += '<text x="'+cx.toFixed(1)+'" y="'+(H-padB+34)+'" text-anchor="middle" font-size="10" fill="#0f6e54">'+pct+'</text>';
          svg += '</g>';
        });
      }

      // 疊加機組數折線（燃煤常態 / 燃氣商轉）
      if(overlayUnits){
        svg += '<polyline fill="none" stroke="#c8551b" stroke-width="2" stroke-dasharray="6,3" pointer-events="none" points="'+pts.map(p=>xCenter(p.idx).toFixed(1)+','+yUnit(p.coalUnits).toFixed(1)).join(' ')+'"/>';
        svg += '<polyline fill="none" stroke="#0f7a6e" stroke-width="2.4" pointer-events="none" points="'+pts.map(p=>xCenter(p.idx).toFixed(1)+','+yUnit(p.gasUnits).toFixed(1)).join(' ')+'"/>';
        pts.forEach(p=>{
          svg += '<circle cx="'+xCenter(p.idx).toFixed(1)+'" cy="'+yUnit(p.coalUnits).toFixed(1)+'" r="3.5" fill="#c8551b" pointer-events="none"/>';
          svg += '<circle cx="'+xCenter(p.idx).toFixed(1)+'" cy="'+yUnit(p.gasUnits).toFixed(1)+'" r="4" fill="#0f7a6e" pointer-events="none"/>';
        });
      }
      svg += '</svg>';

      const stage = document.getElementById('trChartStage');
      stage.innerHTML = svg;
      stage.querySelectorAll('.tr-svg-col').forEach(g=>{
        const idx = Number(g.dataset.idx);
        g.addEventListener('mouseenter',()=>updateHoverBar(pts[idx].info));
        g.addEventListener('click',()=>selectNode(idx));
      });
      updateHoverBar(pts[selIdx].info);

      document.getElementById('trChartLegend').innerHTML =
        '<span><i style="background:#485a68;height:10px;border-radius:2px"></i>一期燃煤排放量 (A)</span>'
        + '<span><i style="background:#0f7a6e;height:10px;border-radius:2px"></i>一期燃氣排放量 (B)</span>'
        + '<span><i style="background:#2f6f8f;height:10px;border-radius:2px"></i>二期全廠推估合計（表 7.1.2-11）</span>'
        + (overlayUnits ? '<span><i style="background:#c8551b;border-top:2px dashed #c8551b;height:0"></i>常態燃煤機組數（右軸）</span><span><i style="background:#0f7a6e"></i>商轉燃氣機組數（右軸）</span>' : '');
    }

    function renderCoalChart(){
      // 107 年實際 1,597.16 → 現況(一期施工) 1,260 → 二期 5 階段 (1,100, 900, 600, 300, 0)
      const coalPts = [
        {label:'107 實際', coal:1597.16, em:29700, idx:0, note:'107 年生煤實際用量（一期表 7.1.3-4）'},
        {label:'現況(一期施工)', coal:1260, em:null, idx:5, note:'二期圖 7.1.2-5 載明一期施工現況最大用煤量 1,260 萬噸'},
        ...trData.phase2_stages.map((s,j)=>({
          label:s.short_label, coal:s.coal_use_10k_ton, em:s.total,
          idx:trData.phase1_yearly.length + j,
          note:s.coal_use_note
        }))
      ];
      const W = 960, H = 360, padL = 72, padR = 68, padT = 36, padB = 64;
      const plotW = W - padL - padR, plotH = H - padT - padB;
      const N = coalPts.length, colW = plotW / N;
      const xCenter = i => padL + colW*i + colW/2;
      const maxCoal = 1800, maxEm = 38000;
      const yCoal = v => padT + plotH - (v/maxCoal)*plotH;
      const yEm = v => padT + plotH - (v/maxEm)*plotH;

      let svg = '<svg viewBox="0 0 '+W+' '+H+'" role="img" aria-label="台中電廠用煤量與空污總量連動圖">';
      for(let i=0;i<=4;i++){
        const v = (maxCoal/4)*i, y = yCoal(v);
        svg += '<line x1="'+padL+'" y1="'+y.toFixed(1)+'" x2="'+(W-padR)+'" y2="'+y.toFixed(1)+'" stroke="#e2e7e6" stroke-width="1"/>';
        svg += '<text x="'+(padL-8)+'" y="'+(y+4).toFixed(1)+'" text-anchor="end" font-size="11" fill="#536270">'+Math.round(v).toLocaleString('en-US')+'</text>';
        const ev = (maxEm/4)*i;
        svg += '<text x="'+(W-padR+8)+'" y="'+(y+4).toFixed(1)+'" text-anchor="start" font-size="10.5" fill="#0f7a6e">'+Math.round(ev).toLocaleString('en-US')+'</text>';
      }
      svg += '<text x="'+padL+'" y="18" font-size="11.5" font-weight="800" fill="#203440">常態燃煤用量（萬噸/年）</text>';
      svg += '<text x="'+(W-padR)+'" y="18" text-anchor="end" font-size="11" font-weight="700" fill="#0f7a6e">全廠空污三項合計（噸/年）</text>';

      // 緊急備用 10 萬噸上限提示線
      const yCap = yCoal(10);
      svg += '<line x1="'+padL+'" y1="'+yCap.toFixed(1)+'" x2="'+(W-padR)+'" y2="'+yCap.toFixed(1)+'" stroke="#c44a6a" stroke-width="1.4" stroke-dasharray="4,3"/>';
      svg += '<text x="'+(W-padR-4)+'" y="'+(yCap-5).toFixed(1)+'" text-anchor="end" font-size="10.5" font-weight="700" fill="#c44a6a">緊急備用測試用煤上限：10 萬噸/年</text>';

      const barW = Math.min(48, colW * 0.5);
      if(chartType==='bar'){
        coalPts.forEach((p,i)=>{
          const cx = xCenter(i), bx = cx - barW/2, yc = yCoal(p.coal), hc = (padT+plotH) - yc;
          svg += '<g class="tr-svg-col'+(p.idx===selIdx?' is-sel':'')+'" data-cidx="'+i+'">';
          svg += '<rect class="col-bg" x="'+(padL+colW*i+2).toFixed(1)+'" y="'+padT+'" width="'+(colW-4).toFixed(1)+'" height="'+plotH+'" fill="transparent" rx="4"/>';
          if(p.coal>0){
            svg += '<rect x="'+bx.toFixed(1)+'" y="'+yc.toFixed(1)+'" width="'+barW.toFixed(1)+'" height="'+hc.toFixed(1)+'" fill="'+(i<2?'#5c6f7e':'#374957')+'" rx="3"/>';
          }
          svg += '<text x="'+cx.toFixed(1)+'" y="'+(yc-7).toFixed(1)+'" text-anchor="middle" font-size="11" font-weight="800" fill="#17232d">'+(p.coal===0?'0（無煤化）':p.coal.toLocaleString('en-US'))+'</text>';
          svg += '<text x="'+cx.toFixed(1)+'" y="'+(H-padB+18)+'" text-anchor="middle" font-size="11" font-weight="700" fill="#203440">'+esc(p.label)+'</text>';
          svg += '</g>';
        });
      } else {
        svg += '<polyline fill="none" stroke="#374957" stroke-width="2.8" points="'+coalPts.map((p,i)=>xCenter(i).toFixed(1)+','+yCoal(p.coal).toFixed(1)).join(' ')+'"/>';
        coalPts.forEach((p,i)=>{
          const cx = xCenter(i), yc = yCoal(p.coal);
          svg += '<g class="tr-svg-col'+(p.idx===selIdx?' is-sel':'')+'" data-cidx="'+i+'">';
          svg += '<rect class="col-bg" x="'+(padL+colW*i+2).toFixed(1)+'" y="'+padT+'" width="'+(colW-4).toFixed(1)+'" height="'+plotH+'" fill="transparent" rx="4"/>';
          svg += '<circle cx="'+cx.toFixed(1)+'" cy="'+yc.toFixed(1)+'" r="5.5" fill="#374957" stroke="#fff" stroke-width="2"/>';
          svg += '<text x="'+cx.toFixed(1)+'" y="'+(yc-10).toFixed(1)+'" text-anchor="middle" font-size="11" font-weight="800" fill="#17232d">'+(p.coal===0?'0（無煤化）':p.coal.toLocaleString('en-US'))+'</text>';
          svg += '<text x="'+cx.toFixed(1)+'" y="'+(H-padB+18)+'" text-anchor="middle" font-size="11" font-weight="700" fill="#203440">'+esc(p.label)+'</text>';
          svg += '</g>';
        });
      }

      // 疊加空污三項合計折線（有數值之點）
      const emPts = coalPts.map((p,i)=>({...p, ci:i})).filter(p=>p.em!=null);
      svg += '<polyline fill="none" stroke="#0f7a6e" stroke-width="2.5" pointer-events="none" points="'+emPts.map(p=>xCenter(p.ci).toFixed(1)+','+yEm(p.em).toFixed(1)).join(' ')+'"/>';
      emPts.forEach(p=>{
        svg += '<circle cx="'+xCenter(p.ci).toFixed(1)+'" cy="'+yEm(p.em).toFixed(1)+'" r="4.5" fill="#0f7a6e" stroke="#fff" stroke-width="1.5" pointer-events="none"/>';
      });
      svg += '</svg>';

      const stage = document.getElementById('trChartStage');
      stage.innerHTML = svg;
      stage.querySelectorAll('.tr-svg-col').forEach(g=>{
        const p = coalPts[Number(g.dataset.cidx)];
        const info = '<b>'+esc(p.label)+'</b>｜常態用煤 <b>'+fmtNum(p.coal)+'</b> 萬噸/年'+(p.em!=null?'｜全廠空污合計 <b>'+fmtNum(p.em)+'</b> 噸/年':'')+'｜'+esc(p.note);
        g.addEventListener('mouseenter',()=>updateHoverBar(info));
        g.addEventListener('click',()=>selectNode(p.idx));
      });
      updateHoverBar('用煤量由 107 年實際 <b>1,597.16 萬噸</b> → 一期施工上限 <b>1,260 萬噸</b> → 二期逐步減至終期 <b>0 萬噸（發電無煤化）</b>，緊急備用測試上限 <b>10 萬噸/年</b>。');
      document.getElementById('trChartLegend').innerHTML =
        '<span><i style="background:#374957;height:10px;border-radius:2px"></i>常態燃煤用量（左軸，萬噸/年）</span>'
        + '<span><i style="background:#0f7a6e"></i>全廠空污三項合計（右軸，噸/年）</span>'
        + '<span><i style="background:#c44a6a;border-top:2px dashed #c44a6a;height:0"></i>緊急備用測試用煤上限（10 萬噸/年）</span>';
    }

    function renderCo2eChart(){
      const y114 = trData.phase1_yearly[trData.phase1_yearly.length-1];
      const co2Pts = [
        {label:'107 基準', val:3414.73, idx:0, note:'107 年燃煤實際碳排推估（一期表 7.1.3-4）'},
        {label:'114 一期終期', val:(p1Scen==='worst'?y114.co2e_worst_10k_ton:y114.co2e_normal_10k_ton), idx:7,
          note:'一期 114 年'+(p1Scen==='worst'?'最劣（煤 2,693.88＋氣 662.45）':'常態（煤 2,533.80＋氣 662.45）')},
        ...trData.phase2_stages.map((s,j)=>({
          label:s.short_label, val:s.co2e_10k_ton, idx:trData.phase1_yearly.length+j,
          note:'二期表 7.1.3-3 各階段溫室氣體推估'
        }))
      ];
      const W = 960, H = 350, padL = 72, padR = 32, padT = 36, padB = 64;
      const plotW = W - padL - padR, plotH = H - padT - padB;
      const N = co2Pts.length, colW = plotW / N;
      const xCenter = i => padL + colW*i + colW/2;
      const maxV = 3800;
      const yV = v => padT + plotH - (v/maxV)*plotH;

      let svg = '<svg viewBox="0 0 '+W+' '+H+'" role="img" aria-label="台中電廠全廠溫室氣體演變圖">';
      for(let i=0;i<=4;i++){
        const v = (maxV/4)*i, y = yV(v);
        svg += '<line x1="'+padL+'" y1="'+y.toFixed(1)+'" x2="'+(W-padR)+'" y2="'+y.toFixed(1)+'" stroke="#e2e7e6" stroke-width="1"/>';
        svg += '<text x="'+(padL-8)+'" y="'+(y+4).toFixed(1)+'" text-anchor="end" font-size="11" fill="#536270">'+Math.round(v).toLocaleString('en-US')+'</text>';
      }
      svg += '<text x="'+padL+'" y="18" font-size="11.5" font-weight="800" fill="#203440">全廠溫室氣體排放量（萬公噸 CO₂e/年）</text>';

      const barW = Math.min(48, colW * 0.5);
      if(chartType==='bar'){
        co2Pts.forEach((p,i)=>{
          const cx = xCenter(i), bx = cx - barW/2, y = yV(p.val), h = (padT+plotH) - y;
          svg += '<g class="tr-svg-col'+(p.idx===selIdx?' is-sel':'')+'" data-gidx="'+i+'">';
          svg += '<rect class="col-bg" x="'+(padL+colW*i+2).toFixed(1)+'" y="'+padT+'" width="'+(colW-4).toFixed(1)+'" height="'+plotH+'" fill="transparent" rx="4"/>';
          svg += '<rect x="'+bx.toFixed(1)+'" y="'+y.toFixed(1)+'" width="'+barW.toFixed(1)+'" height="'+h.toFixed(1)+'" fill="'+(i<2?'#485a68':'#0f7a6e')+'" rx="3"/>';
          svg += '<text x="'+cx.toFixed(1)+'" y="'+(y-7).toFixed(1)+'" text-anchor="middle" font-size="11" font-weight="800" fill="#17232d">'+p.val.toLocaleString('en-US')+'</text>';
          svg += '<text x="'+cx.toFixed(1)+'" y="'+(H-padB+18)+'" text-anchor="middle" font-size="11" font-weight="700" fill="#203440">'+esc(p.label)+'</text>';
          const pct = pctVsBase(p.val, 3414.73);
          if(i>0) svg += '<text x="'+cx.toFixed(1)+'" y="'+(H-padB+34)+'" text-anchor="middle" font-size="10" fill="#0f6e54">'+pct+'</text>';
          svg += '</g>';
        });
      } else {
        svg += '<polyline fill="none" stroke="#0f7a6e" stroke-width="2.8" points="'+co2Pts.map((p,i)=>xCenter(i).toFixed(1)+','+yV(p.val).toFixed(1)).join(' ')+'"/>';
        co2Pts.forEach((p,i)=>{
          const cx = xCenter(i), y = yV(p.val);
          svg += '<g class="tr-svg-col'+(p.idx===selIdx?' is-sel':'')+'" data-gidx="'+i+'">';
          svg += '<rect class="col-bg" x="'+(padL+colW*i+2).toFixed(1)+'" y="'+padT+'" width="'+(colW-4).toFixed(1)+'" height="'+plotH+'" fill="transparent" rx="4"/>';
          svg += '<circle cx="'+cx.toFixed(1)+'" cy="'+y.toFixed(1)+'" r="5.5" fill="#0f7a6e" stroke="#fff" stroke-width="2"/>';
          svg += '<text x="'+cx.toFixed(1)+'" y="'+(y-10).toFixed(1)+'" text-anchor="middle" font-size="11" font-weight="800" fill="#17232d">'+p.val.toLocaleString('en-US')+'</text>';
          svg += '<text x="'+cx.toFixed(1)+'" y="'+(H-padB+18)+'" text-anchor="middle" font-size="11" font-weight="700" fill="#203440">'+esc(p.label)+'</text>';
          const pct = pctVsBase(p.val, 3414.73);
          if(i>0) svg += '<text x="'+cx.toFixed(1)+'" y="'+(H-padB+34)+'" text-anchor="middle" font-size="10" fill="#0f6e54">'+pct+'</text>';
          svg += '</g>';
        });
      }
      svg += '</svg>';

      const stage = document.getElementById('trChartStage');
      stage.innerHTML = svg;
      stage.querySelectorAll('.tr-svg-col').forEach(g=>{
        const p = co2Pts[Number(g.dataset.gidx)];
        const info = '<b>'+esc(p.label)+'</b>｜溫室氣體 <b>'+fmtNum(p.val)+'</b> 萬公噸 CO₂e/年（較 107 年 '+pctVsBase(p.val,3414.73)+'）｜'+esc(p.note);
        g.addEventListener('mouseenter',()=>updateHoverBar(info));
        g.addEventListener('click',()=>selectNode(p.idx));
      });
      updateHoverBar('全廠溫室氣體由 107 年 <b>3,414.73 萬噸</b> → 一期常態終期 <b>3,196.25 萬噸</b> → 二期終期 <b>2,116 萬噸 CO₂e/年</b>（二期淨減碳約 <b>1,080 萬噸/年</b>）。');
      document.getElementById('trChartLegend').innerHTML =
        '<span><i style="background:#485a68;height:10px;border-radius:2px"></i>一期基準與終期（表 7.1.3-4）</span>'
        + '<span><i style="background:#0f7a6e;height:10px;border-radius:2px"></i>二期各商轉階段（表 7.1.3-3）</span>';
    }

    function renderTables(){
      const scenTitle = p1Scen==='worst' ? '表 7.1.2-13（最劣情境）' : '表 7.1.2-14（常態情境）';
      document.getElementById('trP1TableTitle').textContent = '三、台中一期全廠逐年空污排放量及減量效益推估｜' + scenTitle;

      const groups = [
        ['pm','粒狀污染物'],
        ['sox','硫氧化物 (SOx)'],
        ['nox','氮氧化物 (NOx)']
      ];
      let html1 = '<table class="db-table tr-table-click"><thead><tr>'
        + '<th>污染物</th><th>年度</th><th>機組數（煤／氣）</th><th style="text-align:right">燃煤排放量 (A)</th><th style="text-align:right">燃氣排放量 (B)</th><th style="text-align:right">全廠推估 (C=A+B)</th><th style="text-align:right">較 107 年減量 (D)</th><th style="text-align:right">減量率</th>'
        + '</tr></thead><tbody>';
      groups.forEach(([gk, glabel])=>{
        trData.phase1_yearly.forEach((d,i)=>{
          const row = d[p1Scen][gk];
          const selCls = i===selIdx ? ' class="tr-table-row-sel"' : '';
          html1 += '<tr'+selCls+' data-idx="'+i+'">'
            + (i===0 ? '<td rowspan="'+trData.phase1_yearly.length+'" style="font-weight:800;background:#f5f8f7;border-right:1px solid var(--line)">'+esc(glabel)+'</td>' : '')
            + '<td class="num">'+esc(d.label)+'</td>'
            + '<td>'+d.coal_active_max+' 煤'+(d.coal_standby?'+'+d.coal_standby+'備':'')+' ／ '+d.gas_active+' 氣</td>'
            + '<td class="num" style="text-align:right">'+fmtDash(row.coal)+'</td>'
            + '<td class="num" style="text-align:right">'+fmtDash(row.gas)+'</td>'
            + '<td class="num" style="text-align:right">'+fmtDash(row.total)+'</td>'
            + '<td class="num" style="text-align:right;color:'+(row.delta!=null?'#0f6e54':'#7a8895')+'">'+fmtDash(row.delta)+'</td>'
            + '<td class="num" style="text-align:right;color:#0f6e54">'+(row.delta!=null?pctVsBase(row.total,trData.baseline_107[gk]):'-')+'</td>'
            + '</tr>';
        });
      });
      html1 += '</tbody></table>';
      const p1Wrap = document.getElementById('trP1TableWrap');
      p1Wrap.innerHTML = html1;
      p1Wrap.querySelectorAll('tbody tr').forEach(tr=>tr.addEventListener('click',()=>selectNode(Number(tr.dataset.idx))));

      const offset = trData.phase1_yearly.length;
      let html2 = '<table class="db-table tr-table-click"><thead><tr>'
        + '<th>商轉階段</th><th>常態運轉機組</th><th>除役與緊急備用</th><th style="text-align:right">PM (噸)</th><th style="text-align:right">SOx (噸)</th><th style="text-align:right">NOx (噸)</th><th style="text-align:right">三項合計</th><th style="text-align:right">較 107 年</th><th style="text-align:right">常態用煤 (萬噸)</th><th style="text-align:right">溫室氣體 (萬噸)</th>'
        + '</tr></thead><tbody>';
      trData.phase2_stages.forEach((s,j)=>{
        const idx = offset + j;
        const selCls = idx===selIdx ? ' class="tr-table-row-sel"' : '';
        const decommTxt = '除役 '+s.coal_decommissioned+' 煤'+(s.coal_standby?'；備用 '+s.coal_standby+' 煤':'')+(s.coal_emergency?'；緊急備用 '+s.coal_emergency+' 煤':'');
        html2 += '<tr'+selCls+' data-idx="'+idx+'">'
          + '<td><b>'+esc(s.label)+'</b></td>'
          + '<td>'+s.gas_active+' 氣 ＋ '+s.coal_active+' 煤</td>'
          + '<td>'+esc(decommTxt)+'</td>'
          + '<td class="num" style="text-align:right">'+fmtNum(s.pm)+'</td>'
          + '<td class="num" style="text-align:right">'+fmtNum(s.sox)+'</td>'
          + '<td class="num" style="text-align:right">'+fmtNum(s.nox)+'</td>'
          + '<td class="num" style="text-align:right">'+fmtNum(s.total)+'</td>'
          + '<td class="num" style="text-align:right;color:#0f6e54">'+pctVsBase(s.total,trData.baseline_107.total)+'</td>'
          + '<td class="num" style="text-align:right">'+fmtNum(s.coal_use_10k_ton)+(s.emergency_coal_cap_10k_ton?' <span class="m-meta">(緊備≤10)</span>':'')+'</td>'
          + '<td class="num" style="text-align:right">'+fmtNum(s.co2e_10k_ton)+'</td>'
          + '</tr>';
      });
      html2 += '</tbody></table>';
      const p2Wrap = document.getElementById('trP2TableWrap');
      p2Wrap.innerHTML = html2;
      p2Wrap.querySelectorAll('tbody tr').forEach(tr=>tr.addEventListener('click',()=>selectNode(Number(tr.dataset.idx))));
    }

    function selectNode(idx){
      selIdx = Math.max(0, Math.min(timeline.length-1, idx));
      renderNodeBar();
      renderUnitBoardAndDetail();
      renderChart();
      renderTables();
    }

    // 綁定控制事件
    document.querySelectorAll('#trChartModeTabs button').forEach(b=>{
      b.addEventListener('click',()=>{
        chartMode = b.dataset.mode;
        document.querySelectorAll('#trChartModeTabs button').forEach(x=>{
          const on = x===b; x.classList.toggle('on',on); x.setAttribute('aria-selected',on?'true':'false'); x.tabIndex=on?0:-1;
        });
        renderChart();
      });
    });
    document.querySelectorAll('#trPollutantSeg button').forEach(b=>{
      b.addEventListener('click',()=>{
        polKey = b.dataset.pol;
        document.querySelectorAll('#trPollutantSeg button').forEach(x=>x.classList.toggle('on',x===b));
        renderChart();
      });
    });
    document.querySelectorAll('#trScenarioSeg button').forEach(b=>{
      b.addEventListener('click',()=>{
        p1Scen = b.dataset.scen;
        document.querySelectorAll('#trScenarioSeg button').forEach(x=>x.classList.toggle('on',x===b));
        renderUnitBoardAndDetail();
        renderChart();
        renderTables();
      });
    });
    document.querySelectorAll('#trChartTypeSeg button').forEach(b=>{
      b.addEventListener('click',()=>{
        chartType = b.dataset.ctype;
        document.querySelectorAll('#trChartTypeSeg button').forEach(x=>x.classList.toggle('on',x===b));
        renderChart();
      });
    });
    document.getElementById('trOverlayUnits').addEventListener('change',e=>{
      overlayUnits = e.target.checked;
      renderChart();
    });

    selectNode(selIdx);
  })();
"""
