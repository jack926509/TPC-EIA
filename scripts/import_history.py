#!/usr/bin/env python3
"""歷年資料匯入：將台電內部 Excel 報表萃取為 history_catalog / historical_emissions / historical_fuels。

來源檔（放在同一資料夾，以 --source-dir 或環境變數 TPC_HISTORY_SOURCE_DIR 指定）：
  - 98-113年 排放濃度與排放量.xlsx            （各年「XX全實 (2)」工作表：NOx 不乘 0.69）
  - 114年 排放濃度與排放量.xlsx               （「114全實」）
  - 115年空氣污染物排放濃度及總排放量第3季報表(累計).xlsx （「115全實」，1–9 月累計）
  - 104~115年用煤量資料(發-燃)更新預估用量1151019.xlsx
  - 104~115年天然氣用量資料(發-燃)更新預估用量1151019.xlsx
  - _發電處：各電廠，103-114年-...xlsx（僅供交叉核對，不寫入）

規則：
  - 只寫入實績；115 年預估、院核版等推估欄位一律不匯入。
  - 缺值、#DIV/0!、未運轉之濃度／強度一律 value_numeric=null，不填 0。
  - 98-113 年刻意採用「(2)」版本（NOx 未乘 0.69），與發電處總表及 114 年報表一致。

用法：
  python3 scripts/import_history.py --source-dir <資料夾> [--report <核對報告.md>]
"""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
import os
import re
import sys
from pathlib import Path

import openpyxl

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"

F_EMIS_98_113 = "98-113年 排放濃度與排放量.xlsx"
F_EMIS_114 = "114年 排放濃度與排放量.xlsx"
F_EMIS_115 = "115年空氣污染物排放濃度及總排放量第3季報表(累計).xlsx"
F_COAL = "104~115年用煤量資料(發-燃)更新預估用量1151019.xlsx"
F_GAS = "104~115年天然氣用量資料(發-燃)更新預估用量1151019.xlsx"
F_GEN_PREFIX = "_發電處"

# 電廠主檔：簡稱 -> (id, 全名, 區域)
PLANTS = {
    "林口": ("linkou", "林口發電廠", "北部"),
    "大潭": ("datan", "大潭發電廠", "北部"),
    "協和": ("hsiehho", "協和發電廠", "北部"),
    "核二": ("kuosheng", "第二核能發電廠（備用燃氣渦輪機組）", "北部"),
    "通霄": ("tunghsiao", "通霄發電廠", "中部"),
    "台中": ("taichung", "台中發電廠", "中部"),
    "興達": ("hsingta", "興達發電廠", "南部"),
    "南部": ("nanpu", "南部發電廠", "南部"),
    "大林": ("dalin", "大林發電廠", "南部"),
    "核三": ("maanshan", "第三核能發電廠（備用燃氣渦輪機組）", "南部"),
    "塔山": ("tashan", "塔山發電廠", "離島"),
    "夏興": ("xiaxing", "夏興發電廠", "離島"),
    "麒麟": ("qilin", "塔山發電廠麒麟分廠", "離島"),
    "珠山": ("zhushan", "珠山發電廠", "離島"),
    "東引": ("dongyin", "東引發電廠", "離島"),
    "莒光": ("juguang", "莒光發電廠", "離島"),
    "尖山": ("chienshan", "尖山發電廠", "離島"),
    "虎井": ("hujing", "虎井發電廠", "離島"),
    "望安": ("wangan", "望安發電廠", "離島"),
    "七美": ("qimei", "七美發電廠", "離島"),
    "綠島": ("lyudao", "綠島發電廠", "離島"),
    "蘭嶼": ("lanyu", "蘭嶼發電廠", "離島"),
}
PLANT_ORDER = list(PLANTS)

# 離島電廠所在地區（本島電廠沿用北／中／南部）
AREAS = {
    "塔山": "金門", "夏興": "金門", "麒麟": "金門",
    "珠山": "馬祖", "東引": "馬祖", "莒光": "馬祖",
    "尖山": "澎湖", "虎井": "澎湖", "望安": "澎湖", "七美": "澎湖",
    "綠島": "臺東", "蘭嶼": "臺東",
}

# 電廠層級判讀說明（顯示於「收錄電廠」頁）
PLANT_NOTES = {
    "林口": "報表以相同編號（#1、#2）記載更新改建前後之機組，跨年度比較時請留意；98 年另列 #7、#8。",
    "大潭": "111 年以前報表記為 #1～#7，112 年起改記 #1C～#9C；新舊編號是否為同一機組尚待確認，目前分列。",
    "通霄": "111 年以前報表記為 #1～#6，112 年起改記 #1C～#9C（#4C、#5C 已除役）；新舊編號對應尚待確認，目前分列。",
    "台中": "114 年起另列燃油 GT#1～#4 與燃氣複循環機組；全廠合計含燃油機組，另有「合計（不含燃油機組）」群組。",
    "興達": "114 年報表之新#1C（試運轉）整列空白，故 114 年全廠合計未含新機組試運轉期間排放。",
    "大林": "#3、#4 為燃油機組，資料至 106 年。",
    "核二": "僅收錄備用燃氣渦輪機組（GAS#1、#2），自 114 年報表起列載。",
    "核三": "僅收錄備用燃氣渦輪機組（GT#1、#2），自 114 年報表起列載。",
    "尖山": "111 年以前以機組群組（#1～#4、#5～#8、#9～#12）列報，112 年起改為個別機組。",
    "塔山": "98–99 年原表註明「原負責人員退休無資料」，以缺值呈現；部分年度以機組群組列報。",
    "麒麟": "塔山發電廠麒麟分廠。",
}

# 原表未標燃料別、但可由同廠群組判定者
UNIT_FUEL_OVERRIDES = {("大林", "#3"): "oil", ("大林", "#4"): "oil"}
OIL_FAMILY = {"oil", "heavy_oil", "diesel"}

# 同一實體機組在不同年度的寫法差異
UNIT_ALIASES = {
    ("大林", "#5"): "#5C",
    ("大林", "#6"): "#6C",
}

POLLUTANTS = {"PM": "pm", "SOx": "sox", "NOx": "nox", "NO2": "nox"}
POL_UNITS = {
    "concentration": {"pm": "mg/Nm³", "sox": "ppm", "nox": "ppm"},
    "emission_ton": {"pm": "公噸", "sox": "公噸", "nox": "公噸"},
    "intensity": {"pm": "公斤/百萬度", "sox": "公斤/百萬度", "nox": "公斤/百萬度"},
}
GROUP_TO_METRIC = {"平均排放濃度": "concentration", "總排放量": "emission_ton", "單位排放量": "intensity"}

FUEL_UNIT_BY_KIND = {"coal": "萬公噸", "oil": "千公秉", "heavy_oil": "千公秉", "diesel": "千公秉", "lng": "百萬立方公尺"}


# ---------------------------------------------------------------- helpers
def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


class Recalc(float):
    """由原表公式重算之數值（原檔公式無快取結果）。"""


_REF = re.compile(r"\$?([A-Z]{1,3})\$?(\d+)")


def _col_idx(letters: str) -> int:
    n = 0
    for ch in letters:
        n = n * 26 + (ord(ch) - 64)
    return n - 1


def _grid(path: Path, sheet: str, data_only: bool):
    wb = openpyxl.load_workbook(path, read_only=True, data_only=data_only)
    name = next((s for s in wb.sheetnames if s.strip() == sheet.strip()), sheet)
    ws = wb[name]
    ws.reset_dimensions()  # 部分檔案 dimension 標記錯誤，不重設會截斷
    return [list(r) for r in ws.iter_rows(values_only=True)]


def _eval_formula(expr: str, get):
    """僅支援報表實際使用之 SUM／AVERAGE、儲存格參照與四則運算；無法處理時回傳 None。"""
    import ast
    import operator

    def rng(a, b):
        (c1, r1), (c2, r2) = _REF.fullmatch(a).groups(), _REF.fullmatch(b).groups()
        vals = []
        for r in range(int(r1), int(r2) + 1):
            for c in range(_col_idx(c1), _col_idx(c2) + 1):
                v = get(r - 1, c)
                if is_num(v):
                    vals.append(float(v))
        return vals

    def fn(m):
        name, a, b = m.group(1).upper(), m.group(2), m.group(3)
        vals = rng(a, b)
        if not vals:
            raise ValueError("empty range")
        return repr(sum(vals) if name == "SUM" else sum(vals) / len(vals))

    body = expr.lstrip("=")
    body = re.sub(r"(SUM|AVERAGE)\((\$?[A-Z]+\$?\d+):(\$?[A-Z]+\$?\d+)\)", fn, body, flags=re.I)

    def ref(m):
        v = get(int(m.group(2)) - 1, _col_idx(m.group(1)))
        if not is_num(v):
            raise ValueError("non-numeric ref")
        return repr(float(v))

    body = _REF.sub(ref, body)
    ops = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv}

    def ev(n):
        if isinstance(n, ast.Expression):
            return ev(n.body)
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)):
            return n.value
        if isinstance(n, ast.BinOp) and type(n.op) in ops:
            return ops[type(n.op)](ev(n.left), ev(n.right))
        if isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.USub):
            return -ev(n.operand)
        raise ValueError("unsupported")

    return ev(ast.parse(body, mode="eval"))


def sheet_rows(path: Path, sheet: str):
    values = _grid(path, sheet, True)
    formulas = None
    cache = {}

    def get(r, c):
        if r >= len(values) or c >= len(values[r]):
            return None
        v = values[r][c]
        if v is not None:
            return v
        nonlocal formulas
        if formulas is None:
            formulas = _grid(path, sheet, False)
        f = formulas[r][c] if r < len(formulas) and c < len(formulas[r]) else None
        if not (isinstance(f, str) and f.startswith("=")):
            return None
        if (r, c) not in cache:
            cache[(r, c)] = None
            try:
                cache[(r, c)] = Recalc(_eval_formula(f, get))
            except (ValueError, ZeroDivisionError, SyntaxError, AttributeError):
                cache[(r, c)] = None
        return cache[(r, c)]

    return [[get(r, c) for c in range(len(row))] for r, row in enumerate(values)]


def clean(s) -> str:
    return re.sub(r"\s+", "", str(s)) if s is not None else ""


def is_num(v) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def fmt(v: float) -> str:
    if v == 0:
        return "0"
    a = abs(v)
    dec = 1 if a >= 1000 else 2 if a >= 1 else 3 if a >= 0.01 else 4
    s = f"{v:,.{dec}f}"
    if "." in s:
        s = s.rstrip("0").rstrip(".")
    return s


def rnd(v: float) -> float:
    return float(f"{v:.6g}") if v else 0.0


def norm_unit(plant: str, raw: str) -> str:
    u = clean(raw)
    u = re.sub(r"#0+(\d)", r"#\1", u)
    u = re.sub(r"~#?0*(\d)", r"~#\1", u)
    return UNIT_ALIASES.get((plant, u), u)


def unit_slug(label: str) -> str:
    s = label
    s = s.replace("(租賃)", "-lease").replace("新#", "new").replace("複#", "cc").replace("GAS#", "gas").replace("GT#", "gt")
    s = s.replace("~#", "-").replace("#", "u")
    return re.sub(r"[^0-9a-zA-Z-]", "", s).lower()


def unit_display(label: str) -> str:
    return label.replace("複#", "複循環#").replace("(租賃)", "（租賃）")


def fuel_kind(raw) -> str | None:
    t = clean(raw)
    if not t:
        return None
    if "煤" in t:
        return "coal"
    if "氣" in t:
        return "lng"
    if "重油" in t:
        return "heavy_oil"
    if "柴油" in t or "輕油" in t:
        return "diesel"
    if "油" in t:
        return "oil"
    return None


def roc_to_ad(y: int) -> int:
    return y + 1911


# ---------------------------------------------------------------- emission reports
def header_map(rows):
    """回傳 {col: (group, sub)}，依第 2~3 列表頭（group 向右延伸）。"""
    r2, r3 = rows[1], rows[2]
    cols = {}
    group = None
    for i in range(max(len(r2), len(r3))):
        g = clean(r2[i]) if i < len(r2) else ""
        if g:
            group = g
        sub = clean(r3[i]) if i < len(r3) else ""
        cols[i] = (group, sub)
    return cols


def locate(cols):
    loc = {"metrics": {}, "gen": None, "cf": None, "fuel_use": None, "fuel": None, "remark": None, "cap": None}
    for i, (g, sub) in cols.items():
        if g in GROUP_TO_METRIC and sub in POLLUTANTS:
            loc["metrics"][(GROUP_TO_METRIC[g], POLLUTANTS[sub])] = i
        elif g == "毛發電量" and loc["gen"] is None:
            loc["gen"] = i
        elif g in ("容量", "容量因數") and loc["cf"] is None:
            loc["cf"] = i
        elif g == "燃料使用量" and loc["fuel_use"] is None:
            loc["fuel_use"] = i
        elif g == "備註" and loc["remark"] is None:
            loc["remark"] = i
        elif (g in ("裝置", "裝置容量")) and loc["cap"] is None:
            loc["cap"] = i
        if sub == "燃料" or g in ("燃料", "主要燃料"):
            loc["fuel"] = i if loc["fuel"] is None else loc["fuel"]
    loc["fuel"] = 2 if loc["fuel"] is None else loc["fuel"]
    assert len(loc["metrics"]) == 9, f"表頭解析失敗：{loc['metrics']}"
    assert loc["gen"] is not None
    return loc


def parse_report(rows, roc_year):
    """回傳 [(plant, unit_label, scope, rowdict)]，rowdict 含原始值。"""
    loc = locate(header_map(rows))
    out = []
    plant = None
    block = []
    for r in rows[4:]:
        r = r + [None] * 40
        c0 = clean(r[0])
        if "總計" in c0 or "總計" in clean(r[1]):
            break
        if c0:
            plant = c0
        if r[1] is None or plant is None or not clean(r[1]):
            continue
        if plant not in PLANTS:
            raise SystemExit(f"{roc_year} 年：未知電廠「{plant}」，請補 PLANTS 對照")
        label = norm_unit(plant, r[1])
        if label in ("合計", "合計(2)"):
            scope = "plant"
        elif "合計" in label:
            scope = "unit_group"
        else:
            scope = "unit"
        rec = {
            "fuel_raw": r[loc["fuel"]],
            "gen": r[loc["gen"]],
            "cf": r[loc["cf"]] if loc["cf"] is not None else None,
            "cap": r[loc["cap"]] if loc["cap"] is not None else None,
            "fuel_use": r[loc["fuel_use"]] if loc["fuel_use"] is not None else None,
            "remark": clean(r[loc["remark"]]) if loc["remark"] is not None else "",
            "vals": {k: r[i] for k, i in loc["metrics"].items()},
        }
        out.append([plant, label, scope, rec])
    # 若同電廠任一列備註「無資料」，整個電廠區塊視為缺值
    nodata = {p for p, _, _, rec in out if "無資料" in rec["remark"]}
    for item in out:
        item[3]["nodata"] = item[0] in nodata
    return out


GROUP_NAMES = {
    "燃煤合計": ("grp-coal", "燃煤機組合計"),
    "燃油合計": ("grp-oil", "燃油機組合計"),
    "燃氣合計": ("grp-gas", "燃氣機組合計"),
    "合計(1)": ("grp-excl-oil", "合計（不含燃油機組）"),
}


class Builder:
    def __init__(self):
        self.units = collections.OrderedDict()  # id -> dict
        self.unit_years = collections.defaultdict(set)
        self.unit_fuels = collections.defaultdict(collections.Counter)
        self.emissions = []
        self.fuels = []
        self.findings = []
        self.sources = []
        self.recalc_count = 0

    def unit_id(self, plant, label, scope):
        pid = PLANTS[plant][0]
        if scope == "plant":
            return "ALL"
        if scope == "unit_group":
            slug, name = GROUP_NAMES.get(label, (unit_slug(label), label))
        else:
            slug, name = unit_slug(label), unit_display(label)
            if "~" in label:
                scope = "unit_group"
        uid = f"{pid}-{slug}"
        if uid not in self.units:
            self.units[uid] = {"id": uid, "plant_id": pid, "name": name, "scope_level": scope}
        return uid

    def add_report(self, rows, roc_year, source_id, sheet, period):
        year = roc_to_ad(roc_year)
        ptype, pval = period
        suffix = "" if ptype == "year" else f"-q{pval}"
        for plant, label, scope, rec in parse_report(rows, roc_year):
            uid = self.unit_id(plant, label, scope)
            pid = PLANTS[plant][0]
            real_scope = "plant" if uid == "ALL" else self.units[uid]["scope_level"]
            if uid != "ALL":
                self.unit_years[uid].add(year)
                fk = fuel_kind(rec["fuel_raw"])
                if fk:
                    self.unit_fuels[uid][fk] += 1
            gen = rec["gen"]
            running = is_num(gen) and gen > 0
            notes = []
            if ptype == "quarter":
                notes.append(f"{roc_year} 年 1–{pval * 3} 月累計")
            if rec["remark"]:
                notes.append("原表備註：" + rec["remark"])
            for (metric, pol), raw in rec["vals"].items():
                status, num, disp = "exact", None, ""
                if (raw is None or (isinstance(raw, str) and not raw.strip())) and not rec["nodata"]:
                    continue  # 空白欄位＝原表未列（如 98–111 年機組列未填單位排放量），不建立紀錄
                if rec["nodata"]:
                    status = "missing"
                elif metric != "emission_ton" and not running:
                    status = "not_applicable" if is_num(gen) else "missing"
                elif is_num(raw):
                    num = rnd(raw)
                    disp = fmt(raw)
                else:
                    status = "missing"
                    t = clean(raw)
                    if t.startswith("#"):
                        self.findings.append(f"{roc_year} 年 {plant} {label} {metric}/{pol}：原表為 `{t}`，以缺值處理")
                if num is None:
                    disp = "—" if status == "missing" else "未運轉"
                rec_notes = list(notes)
                if isinstance(raw, Recalc) and num is not None:
                    rec_notes.append("原檔公式未存計算結果，依原表公式重算")
                    self.recalc_count += 1
                self.emissions.append({
                    "id": f"em-{year}{suffix}-{pid}-{uid.split('-', 1)[1] if uid != 'ALL' else 'all'}-{pol}-{metric}",
                    "year_ad": year, "period_type": ptype, "period_value": pval,
                    "plant_id": pid, "unit_id": uid, "scope_level": real_scope,
                    "pollutant_id": pol, "metric": metric,
                    "value_numeric": num, "value_display": disp,
                    "unit": POL_UNITS[metric][pol], "value_status": status,
                    "basis": "internal_report",
                    "source_id": source_id, "source_ref": f"工作表「{sheet.strip()}」",
                    **({"notes": "；".join(rec_notes)} if rec_notes else {}),
                })
            # 機組燃料使用量（僅 114 年起報表有此欄）
            fu = rec["fuel_use"]
            fk = fuel_kind(rec["fuel_raw"])
            if fu is not None and uid != "ALL" and fk and is_num(fu):
                fid = "oil" if fk == "oil" else fk
                self.fuels.append({
                    "id": f"fuel-{year}{suffix}-{uid}-{fid}",
                    "year_ad": year, "period_type": ptype, "period_value": pval,
                    "plant_id": pid, "unit_id": uid, "scope_level": self.units[uid]["scope_level"],
                    "fuel_id": fid, "value_numeric": rnd(fu), "value_display": fmt(fu),
                    "unit": FUEL_UNIT_BY_KIND[fk], "value_status": "exact",
                    "generation_mwh": rnd(gen * 1000) if is_num(gen) else None,
                    "capacity_factor_pct": rnd(rec["cf"]) if is_num(rec["cf"]) else None,
                    "basis": "internal_report", "source_id": source_id,
                    "source_ref": f"工作表「{sheet.strip()}」燃料使用量欄",
                    "notes": "；".join(filter(None, [f"原表燃料別：{clean(rec['fuel_raw'])}", *notes])),
                })

    # ------------------------------------------------------------ fuel files
    def add_fuel_file(self, rows, fuel_id, source_id, sheet, plant_map, unit_label, basis_notes):
        hdr = rows[1]
        cols = []
        for i, h in enumerate(hdr):
            t = clean(h)
            m = re.match(r"^(\d{3})年?實績$", t)
            if m:
                cols.append((i, int(m.group(1)), "year", None))
            elif re.match(r"^115年?1-9月$", t):
                cols.append((i, 115, "quarter", 3))
        for r in rows[2:]:
            r = r + [None] * 30
            name = clean(r[0])
            key = next((k for k in plant_map if name.startswith(k)), None)
            if not key:
                continue
            plant = plant_map[key]
            pid = PLANTS[plant][0]
            started = False
            for i, roc, ptype, pval in cols:
                v = r[i]
                if not is_num(v):
                    continue
                if v == 0 and not started:
                    continue  # 尚未有該燃料使用（如機組未商轉），不寫入 0
                started = True
                year = roc_to_ad(roc)
                notes = [basis_notes(plant, roc)] if basis_notes else []
                status = "exact"
                if fuel_id == "coal" and roc == 114:
                    status = "approx"
                    notes.append("原表註5：114 年全年用煤量以現有統計資料估算")
                if ptype == "quarter":
                    notes.append("115 年 1–9 月累計")
                suffix = "" if ptype == "year" else f"-q{pval}"
                self.fuels.append({
                    "id": f"fuel-{year}{suffix}-{pid}-all-{fuel_id}",
                    "year_ad": year, "period_type": ptype, "period_value": pval,
                    "plant_id": pid, "unit_id": "ALL", "scope_level": "plant",
                    "fuel_id": fuel_id, "value_numeric": rnd(v), "value_display": fmt(v),
                    "unit": unit_label, "value_status": status,
                    "generation_mwh": None, "capacity_factor_pct": None,
                    "basis": "internal_report", "source_id": source_id,
                    "source_ref": f"工作表「{sheet}」{name} 列",
                    "notes": "；".join(filter(None, notes)),
                })


def coal_basis(plant, roc):
    if plant == "台中":
        return "到達基（107 年起應臺中市政府要求改採）" if roc >= 107 else "固濕基"
    if plant == "大林":
        if roc >= 109:
            return "乾基"
        if roc == 108:
            return "1–9 月氣乾基、10–12 月乾基"
        return "氣乾基"
    if plant == "興達":
        return "氣乾基"
    if plant == "林口":
        return "乾基"
    return ""


def gas_basis(plant, roc):
    if roc <= 105:
        return "發電處換算數據"
    if roc <= 112:
        return "調度處彙整數據"
    return "參考中油統計資料"


# ---------------------------------------------------------------- cross-check
def crosscheck(b: Builder, gen_path: Path):
    """以發電處總表（103-114）核對各機組毛發電量與排放量。"""
    rows = sheet_rows(gen_path, "總表 ")
    hdr = rows[0]
    years = []
    for i, h in enumerate(hdr):
        m = re.match(r"^(\d{3})年", clean(h))
        if m:
            years.append((i, int(m.group(1))))
    idx = {}
    for e in b.emissions:
        if e["metric"] == "emission_ton" and e["period_type"] == "year" and e["value_numeric"] is not None:
            idx[(e["year_ad"], e["plant_id"], e["unit_id"], e["pollutant_id"])] = e["value_numeric"]
    plant = None
    checked = mism = 0
    lines = []
    for r in rows[4:]:
        r = r + [None] * 200
        if clean(r[0]):
            plant = clean(r[0])
        if plant not in PLANTS or r[1] is None:
            continue
        label = norm_unit(plant, r[1])
        pid = PLANTS[plant][0]
        if label in ("合計", "合計(2)"):
            uid = "ALL"
        else:
            slug = GROUP_NAMES.get(label, (unit_slug(label),))[0]
            uid = f"{pid}-{slug}"
        for i, roc in years:
            for k, pol in enumerate(("pm", "sox", "nox")):
                v = r[i + 4 + k] if i + 4 + k < len(r) else None
                mine = idx.get((roc_to_ad(roc), pid, uid, pol))
                if not is_num(v) or mine is None:
                    continue
                checked += 1
                if abs(v - mine) > max(0.01, abs(v) * 0.001):
                    mism += 1
                    lines.append(f"| {roc} | {plant} | {label} | {pol.upper()} | {fmt(mine)} | {fmt(v)} |")
    return checked, mism, lines


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source-dir", default=os.environ.get("TPC_HISTORY_SOURCE_DIR"))
    ap.add_argument("--report", help="輸出萃取與核對報告（Markdown）")
    args = ap.parse_args()
    if not args.source_dir:
        raise SystemExit("請以 --source-dir 或 TPC_HISTORY_SOURCE_DIR 指定來源 Excel 資料夾")
    src = Path(args.source_dir)

    b = Builder()

    def source(sid, fname, title, sheets, note=""):
        p = src / fname
        b.sources.append({
            "id": sid, "title": title, "file_name": fname, "sha256": sha256(p),
            "sheets_used": sheets, "provider": "台電公司內部統計報表", "note": note,
        })
        return p

    p = source("src-emis-98-113", F_EMIS_98_113, "98–113 年空氣污染物排放濃度與排放量", [],
               "採各年「全實 (2)」工作表（NOx 排放量與強度未乘 0.69）")
    wb = openpyxl.load_workbook(p, read_only=True, data_only=True)
    names = [s for s in wb.sheetnames if re.match(r"^\d{2,3}全實 \(2\)\s*$", s)]
    wb.close()
    for s in sorted(names, key=lambda s: int(re.match(r"\d+", s).group())):
        roc = int(re.match(r"\d+", s).group())
        b.add_report(sheet_rows(p, s), roc, "src-emis-98-113", s, ("year", None))
        b.sources[-1]["sheets_used"].append(s.strip())

    p = source("src-emis-114", F_EMIS_114, "114 年空氣污染物排放濃度及總排放量年報表（V1150226）", ["114全實"])
    b.add_report(sheet_rows(p, "114全實"), 114, "src-emis-114", "114全實", ("year", None))

    p = source("src-emis-115q3", F_EMIS_115, "115 年第 3 季空氣污染物排放濃度及總排放量報表（累計，V1151104）", ["115全實"])
    b.add_report(sheet_rows(p, "115全實"), 115, "src-emis-115q3", "115全實", ("quarter", 3))

    sheet = "104-115用煤量(發)"
    p = source("src-coal-104-115", F_COAL, "104~115 年用煤量資料（發-燃）", [sheet],
               "各廠依地方政府申報基準（到達基／乾基／氣乾基），與公司固濕基不同；原表註明僅供內參")
    b.add_fuel_file(sheet_rows(p, sheet), "coal", "src-coal-104-115", sheet,
                    {"興達": "興達", "林口": "林口", "台中": "台中", "大林": "大林"}, "萬公噸", coal_basis)

    sheet = "104-115用氣量"
    p = source("src-gas-104-115", F_GAS, "104~115 年天然氣用量資料（發-燃）", [sheet])
    b.add_fuel_file(sheet_rows(p, sheet), "lng", "src-gas-104-115", sheet,
                    {"大潭": "大潭", "通霄": "通霄", "興達燃氣": "興達", "南部": "南部", "大林": "大林", "台中燃氣": "台中"},
                    "萬公噸", gas_basis)

    # ---- catalog
    cat_path = DATA_DIR / "history_catalog.json"
    cat = json.loads(cat_path.read_text(encoding="utf-8"))
    used_plants = {e["plant_id"] for e in b.emissions} | {f["plant_id"] for f in b.fuels}
    short_of = {v[0]: k for k, v in PLANTS.items()}

    # 機組燃料別：原表有標示者取最常見值；未標示者依覆寫表或同廠單一燃料系推定
    unit_fuel = {}
    inferred = set()
    for uid, u in b.units.items():
        fk = b.unit_fuels[uid].most_common(1)
        unit_fuel[uid] = fk[0][0] if fk else None
    for uid, u in b.units.items():
        short = short_of[u["plant_id"]]
        label = uid.split("-", 1)[1]
        for (pl, lab), fuel in UNIT_FUEL_OVERRIDES.items():
            if pl == short and unit_slug(lab) == label:
                unit_fuel[uid] = fuel
        if unit_fuel[uid] is None and u["scope_level"] == "unit":
            known = {unit_fuel[x] for x, v in b.units.items() if v["plant_id"] == u["plant_id"] and unit_fuel[x]}
            fams = {"oil" if k in OIL_FAMILY else k for k in known}
            if len(fams) == 1:
                unit_fuel[uid] = known.pop() if len(known) == 1 else "oil"
                inferred.add(uid)

    plants = []
    for short in PLANT_ORDER:
        pid, name, region = PLANTS[short]
        if pid not in used_plants:
            continue
        kinds = {unit_fuel[u] for u in b.units if b.units[u]["plant_id"] == pid and unit_fuel[u]}
        kinds |= {f["fuel_id"] for f in b.fuels if f["plant_id"] == pid}
        fams = {"oil" if k in OIL_FAMILY else k for k in kinds}
        if len(fams) > 1:
            primary = "mixed"
        elif fams == {"oil"}:
            specific = kinds - {"oil"}
            primary = specific.pop() if len(specific) == 1 else "oil"
        else:
            primary = next(iter(fams)) if fams else None
        order = ["coal", "lng", "heavy_oil", "oil", "diesel"]
        plants.append({"id": pid, "name": name, "short_name": short, "region": region,
                       "area": AREAS.get(short, region), "fuel_primary": primary,
                       "fuels": [k for k in order if k in kinds],
                       **({"note": PLANT_NOTES[short]} if short in PLANT_NOTES else {})})
    units = []
    for uid, u in b.units.items():
        ys = sorted(b.unit_years[uid])
        units.append({**u, "fuel": unit_fuel[uid],
                      **({"fuel_inferred": True} if uid in inferred else {}),
                      "years_reported": f"{ys[0]}–{ys[-1]}" if ys else None})
    fuel_ids = {f["id"] for f in cat["fuels"]}
    if "oil" not in fuel_ids:
        cat["fuels"].insert(2, {"id": "oil", "name": "燃油（原表未區分重油／柴油）"})
    cat["plants"] = plants
    cat["units"] = units
    cat["sources"] = b.sources

    def dump(path, doc):
        path.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    dump(cat_path, cat)
    dump(DATA_DIR / "historical_emissions.json", {"schema_version": "1.0", "records": b.emissions})
    dump(DATA_DIR / "historical_fuels.json", {"schema_version": "1.0", "records": b.fuels})

    ids = collections.Counter(e["id"] for e in b.emissions) + collections.Counter(f["id"] for f in b.fuels)
    dup = [k for k, v in ids.items() if v > 1]
    status = collections.Counter(e["value_status"] for e in b.emissions)
    print(f"電廠 {len(plants)}、機組／群組 {len(units)}、排放紀錄 {len(b.emissions)}、燃料紀錄 {len(b.fuels)}")
    print("排放紀錄狀態：", dict(status))
    print("依原表公式重算之數值：", b.recalc_count)
    if dup:
        print("重複 id：", dup[:20])

    gen_file = next((f for f in src.iterdir() if f.name.startswith(F_GEN_PREFIX)), None)
    checked = mism = 0
    lines = []
    if gen_file:
        checked, mism, lines = crosscheck(b, gen_file)
        print(f"發電處總表交叉核對：比對 {checked} 個排放量數值，差異 {mism} 個")
    if args.report:
        rep = [f"# 歷年資料萃取報告\n",
               f"- 電廠 {len(plants)} 座、機組／群組 {len(units)} 筆",
               f"- 排放紀錄 {len(b.emissions)} 筆（{dict(status)}）",
               f"- 燃料紀錄 {len(b.fuels)} 筆",
               f"- 發電處總表（103–114）交叉核對：比對 {checked} 個排放量數值，差異 {mism} 個\n",
               "## 與發電處總表不一致之排放量（公噸）\n",
               "| 民國年 | 電廠 | 機組 | 污染物 | 年報表（已匯入） | 發電處總表 |", "|---|---|---|---|---|---|",
               *lines, "\n## 原表錯誤值（以缺值處理）\n", *[f"- {x}" for x in b.findings]]
        Path(args.report).write_text("\n".join(rep) + "\n", encoding="utf-8")
    return 1 if dup else 0


if __name__ == "__main__":
    sys.exit(main())
