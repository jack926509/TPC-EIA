#!/usr/bin/env python3
"""匯入「115年預估排放量－興達&台中新複循環機組」試算表，產生 data/new_units_estimate.json。

本檔與歷年實績（historical_emissions.json）完全分開：
- 內容含 115 年第 4 季「預估」值，以及「以監(檢)測係數估算」之推估值，皆非正式申報實績；
- 歷年實績仍以年報表之申報值為準，本檔只供「新複循環機組」專頁對照使用。

用法：
  python3 scripts/import_new_units.py --source "<2026-12-11 115年預估排放量-興達&台中新複循環機組.xlsx>"
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path
from typing import Any, Dict, List, Optional

import openpyxl

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "new_units_estimate.json"

# 試算表機組標籤 → 歷年資料主檔機組 id 與許可／申報基準說明（依原表註1、註2）
UNITS: List[Dict[str, Any]] = [
    {
        "key": "hsingta-new1c", "plant_id": "hsingta", "unit_id": "hsingta-new1c",
        "label": "興達新CC#1", "detail_sheet": "興達", "detail_label": "新CC#1",
        "permit": "已取得操作許可",
        "permit_status": "permitted",
        "basis_note": "115 年 Q1–Q4 申報量皆以實際監(檢)測係數計算。",
    },
    {
        "key": "hsingta-new2c", "plant_id": "hsingta", "unit_id": "hsingta-new2c",
        "label": "興達新CC#2", "detail_sheet": "興達", "detail_label": "新CC#2",
        "permit": "尚未取得操作許可",
        "permit_status": "pending",
        "basis_note": "申報量以公告係數計算；另以新CC#1 實際監(檢)測係數估算貼近實際之排放量。",
    },
    {
        "key": "hsingta-new3c", "plant_id": "hsingta", "unit_id": "hsingta-new3c",
        "label": "興達新CC#3", "detail_sheet": "興達", "detail_label": "新CC#3",
        "permit": "尚未取得操作許可",
        "permit_status": "pending",
        "basis_note": "申報量以公告係數計算；另以新CC#1 實際監(檢)測係數估算貼近實際之排放量。",
    },
    {
        "key": "taichung-cc1", "plant_id": "taichung", "unit_id": "taichung-cc1",
        "label": "台中新CC#1", "detail_sheet": "台中", "detail_label": "CC#1",
        "permit": "115.09.19 取得操作許可",
        "permit_status": "permitted_mid_year",
        "basis_note": "115 年 Q1–Q3 申報量以公告係數計算（Q3 自 9/19 起改以 CEMS）；另以取得許可後實際監(檢)測係數估算；Q4 以實際監(檢)測係數計算。",
    },
    {
        "key": "taichung-cc2", "plant_id": "taichung", "unit_id": "taichung-cc2",
        "label": "台中新CC#2", "detail_sheet": "台中", "detail_label": "CC#2",
        "permit": "尚未取得操作許可",
        "permit_status": "pending",
        "basis_note": "申報量以公告係數計算；另以台中新CC#1 實際監(檢)測係數估算貼近實際之排放量。",
    },
]

# 各機組各期申報量所用之係數基準（依原表註記與明細表「係數」欄）
DECLARED_BASIS = {
    "hsingta-new1c": lambda y, q: "monitored",
    "hsingta-new2c": lambda y, q: "default",
    "hsingta-new3c": lambda y, q: "default",
    "taichung-cc1": lambda y, q: "monitored" if (y, q) == (2026, 4) else ("mixed" if (y, q) == (2026, 3) else "default"),
    "taichung-cc2": lambda y, q: "default",
}

PERIOD_RE = re.compile(r"^(\d{3})Q([1-4])")


def _num(v: Any) -> Optional[float]:
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        return float(v)
    return None


def _rows(ws) -> List[List[Any]]:
    ws.reset_dimensions()
    out = []
    for r in ws.iter_rows(values_only=True):
        r = list(r)
        out.append(r + [None] * (16 - len(r)))
    return out


def _sheet(wb, prefix: str):
    for ws in wb.worksheets:
        if ws.title.strip().startswith(prefix):
            return ws
    raise SystemExit(f"找不到以「{prefix}」開頭之工作表")


def parse_summary(ws) -> Dict[str, Dict[str, Any]]:
    """工作表1：各機組 115Q1–Q4 申報量與監測係數估算量（公噸），以及 115 年合計列。"""
    data: Dict[str, Dict[str, Any]] = {}
    cur = None
    notes = []
    for r in _rows(ws):
        label, period = r[1], r[2]
        if isinstance(label, str) and label.startswith("註"):
            notes.append(label.strip())
            continue
        if isinstance(label, str) and label.strip():
            cur = label.strip()
        if cur is None or not isinstance(period, str):
            continue
        p = period.strip()
        vals = [_num(x) for x in r[3:7]]
        if "~" in cur:  # 興達新CC#1~#3 等跨機組合計列
            data.setdefault("_group", {})[cur] = {"period": p, "values": vals}
            continue
        entry = data.setdefault(cur, {"quarters": {}, "year_total": None})
        m = PERIOD_RE.match(p)
        if m:
            entry["quarters"][int(m.group(2))] = {
                "year_roc": int(m.group(1)), "forecast": "預估" in p, "values": vals, "label": p,
            }
        elif p.endswith("年"):
            entry["year_total"] = vals
    data["_notes"] = notes
    return data


def parse_detail_blocks(ws) -> List[Dict[str, Any]]:
    """明細表：依「標題列（機組、PM…）」切出區塊，記錄所屬段落（申報／監測估算／核算量）。"""
    rows = _rows(ws)
    blocks = []
    section = "declared"
    i = 0
    while i < len(rows):
        r = rows[i]
        c0 = r[0].strip() if isinstance(r[0], str) else r[0]
        if isinstance(c0, str):
            if "以監(檢)測係數" in c0:
                section = "monitored"
            elif c0 == "核算量":
                section = "audit"
            elif c0 in ("申報排放量", "一、申報排放量"):
                section = "declared"
        c1 = r[1].strip() if isinstance(r[1], str) else r[1]
        if isinstance(c0, str) and isinstance(c1, str) and c1.startswith("PM"):
            header = [str(x).strip() if x is not None else "" for x in r]
            sub = rows[i + 1] if i + 1 < len(rows) else [None] * 16
            sub = [str(x).strip() if x is not None else "" for x in sub]
            gas_col = next((k for k, h in enumerate(header) if "天然氣用量" in h), None)
            # 公噸欄：標題列或下一列寫「PM(公噸)」「排放量(公噸)」
            def col_of(pol: str) -> Optional[int]:
                for k, h in enumerate(header):
                    if h == f"{pol}(公噸)":
                        return k
                start = next((k for k, h in enumerate(header) if h.startswith(pol)), None)
                if start is None:
                    return None
                for k in range(start, min(start + 3, len(sub))):
                    if sub[k] == "排放量(公噸)":
                        return k
                return None
            blk = {"label": c0, "section": section, "gas_col": gas_col,
                   "pm_col": col_of("PM"), "nox_col": col_of("NOx"), "rows": []}
            j = i + 1
            while j < len(rows):
                rr = rows[j]
                p = rr[0].strip() if isinstance(rr[0], str) else None
                if p and PERIOD_RE.match(p):
                    blk["rows"].append(rr)
                elif p in ("總計",) or (p is None and blk["rows"] and rr[1] is None and rr[2] is None):
                    break
                elif p and blk["rows"]:
                    break
                j += 1
            blocks.append(blk)
            i = j
            continue
        i += 1
    return blocks


def _period_rows(blk, year_roc: int, quarter: int) -> List[List[Any]]:
    out = []
    for rr in blk["rows"]:
        m = PERIOD_RE.match(rr[0].strip())
        if m and int(m.group(1)) == year_roc and int(m.group(2)) == quarter:
            out.append(rr)
    return out


def detail_lookup(blocks, label: str, section: str):
    for b in blocks:
        if b["label"] == label and b["section"] == section:
            return b
    return None


def build(source: Path) -> Dict[str, Any]:
    wb = openpyxl.load_workbook(source, read_only=True, data_only=True)
    summary = parse_summary(wb.worksheets[0])
    details = {"興達": parse_detail_blocks(_sheet(wb, "興達")), "台中": parse_detail_blocks(_sheet(wb, "台中"))}

    records: List[Dict[str, Any]] = []
    checks: List[Dict[str, Any]] = []
    for u in UNITS:
        s = summary.get(u["label"])
        if not s:
            raise SystemExit(f"工作表1 找不到 {u['label']}")
        blocks = details[u["detail_sheet"]]
        dec_blk = detail_lookup(blocks, u["detail_label"], "declared")
        mon_blk = detail_lookup(blocks, u["detail_label"], "monitored")

        def gas_for(year_roc: int, q: int) -> Optional[float]:
            for blk in (mon_blk, dec_blk):
                if blk and blk["gas_col"] is not None:
                    rows = _period_rows(blk, year_roc, q)
                    vals = [_num(rr[blk["gas_col"]]) for rr in rows]
                    vals = [v for v in vals if v is not None]
                    if vals:
                        # 台中 CC#1 申報表 Q3 拆兩列（9/18 前、9/19 後），監測估算表為合併值，優先採用後者
                        return round(sum(vals), 3)
            return None

        # 114 年（僅明細表有，例：台中新CC#1 試運轉期間）
        if dec_blk:
            for q in (1, 2, 3, 4):
                drows = _period_rows(dec_blk, 114, q)
                if not drows:
                    continue
                dpm = _num(drows[0][dec_blk["pm_col"]]) if dec_blk["pm_col"] is not None else None
                dnox = _num(drows[0][dec_blk["nox_col"]]) if dec_blk["nox_col"] is not None else None
                mrows = _period_rows(mon_blk, 114, q) if mon_blk else []
                mpm = _num(mrows[0][mon_blk["pm_col"]]) if mrows and mon_blk["pm_col"] is not None else None
                mnox = _num(mrows[0][mon_blk["nox_col"]]) if mrows and mon_blk["nox_col"] is not None else None
                if not any(v for v in (dpm, dnox, mpm, mnox)):
                    continue  # 未運轉之季別不列
                records.append(_rec(u, 2025, q, False, dpm, dnox, mpm, mnox, gas_for(114, q), "明細表"))

        for q in (1, 2, 3, 4):
            qd = s["quarters"].get(q)
            if not qd:
                continue
            dpm, dnox, mpm, mnox = qd["values"]
            records.append(_rec(u, 1911 + qd["year_roc"], q, qd["forecast"], dpm, dnox, mpm, mnox,
                                gas_for(qd["year_roc"], q), "工作表1"))

        # 檢核：工作表1 之「115年」列應等於四季加總
        if s["year_total"]:
            sums = [sum((s["quarters"][q]["values"][k] or 0) for q in s["quarters"]) for k in range(4)]
            for k, name in enumerate(["申報PM", "申報NOx", "估算PM", "估算NOx"]):
                tot = s["year_total"][k]
                ok = tot is not None and abs(sums[k] - tot) < 0.01
                checks.append({"unit": u["key"], "item": name, "sum_quarters": round(sums[k], 3),
                               "year_row": tot, "ok": ok})

    for rec in records:
        rec["declared_basis"] = DECLARED_BASIS[rec["unit_key"]](rec["year_ad"], rec["quarter"])

    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    m = re.match(r"(\d{4}-\d{2}-\d{2})", source.name)
    return {
        "schema_version": "1.0",
        "description": "興達、台中新燃氣複循環機組季別排放量：申報量與以監(檢)測係數估算量；含 115 年第 4 季預估值，不屬歷年實績。",
        "source": {
            "id": "src-newcc-est-115",
            "title": "115 年預估排放量－興達&台中新複循環機組",
            "file_name": source.name,
            "prepared_on": m.group(1) if m else None,
            "sha256": digest,
        },
        "basis_labels": {
            "default": "公告係數",
            "monitored": "實際監(檢)測係數",
            "mixed": "公告係數（9/18 前）＋CEMS（9/19 起）",
        },
        "coefficients": {
            "default": {"pm": 0.247, "nox": 7.401, "unit": "kg/千立方公尺天然氣", "note": "公告排放係數（原表明細）"},
            "monitored_hsingta": {"pm": 0.014, "nox": 0.221, "unit": "kg/千立方公尺天然氣", "note": "興達新CC#1 檢測／CEMS 換算係數，用於推估新CC#2、#3"},
        },
        "units": [{k: u[k] for k in ("key", "plant_id", "unit_id", "label", "permit", "permit_status", "basis_note")} for u in UNITS],
        "records": records,
        "notes": summary["_notes"] + [
            "第 4 季為預估：10、11 月為實績，12 月依計畫發電量或前月實績推估天然氣用量後計算（原表註）。",
            "興達新CC#1 115Q4 之 PM 係數採 2 次檢測報告平均（原表註）。",
            "台中新CC#2 115Q2 之燃料量仍由新CC#1 申報，故該季新CC#2 為 0（原表註）。",
        ],
        "checks": checks,
    }


def _rec(u, year_ad, q, forecast, dpm, dnox, mpm, mnox, gas, ref) -> Dict[str, Any]:
    r3 = lambda v: None if v is None else round(v, 3)
    return {
        "id": f"newcc-{u['key']}-{year_ad}q{q}",
        "unit_key": u["key"],
        "year_ad": year_ad,
        "quarter": q,
        "is_forecast": bool(forecast),
        "declared_pm_t": r3(dpm),
        "declared_nox_t": r3(dnox),
        "monitored_pm_t": r3(mpm),
        "monitored_nox_t": r3(mnox),
        "gas_knm3": gas,
        "source_ref": ref,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--source", type=Path, required=True)
    ap.add_argument("--out", type=Path, default=OUT)
    args = ap.parse_args()
    doc = build(args.source)
    bad = [c for c in doc["checks"] if not c["ok"]]
    args.out.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"寫出 {args.out.relative_to(ROOT) if args.out.is_relative_to(ROOT) else args.out}："
          f"{len(doc['units'])} 部機組、{len(doc['records'])} 筆季別紀錄；年合計檢核 {len(doc['checks']) - len(bad)}/{len(doc['checks'])} 通過")
    for c in bad:
        print("  檢核不符：", c)
    return 0 if not bad else 1


if __name__ == "__main__":
    raise SystemExit(main())
