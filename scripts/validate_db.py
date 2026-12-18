#!/usr/bin/env python3
"""驗證台電業務資料庫 data/*.json 的結構、外鍵參照與數值性質規則。

環評資料（catalog.json / eia_records.json / unit_transitions.json）與
歷年資料（history_catalog.json / historical_emissions.json / historical_fuels.json）
採完全獨立之主檔與驗證邊界，避免歷年多電廠資料受環評清單限制。
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
import json
from pathlib import Path
from typing import Any, Dict, List, Sequence, Tuple


SCOPE_LEVELS = frozenset({"plant", "phase", "unit_group", "unit"})
EIA_CATEGORIES = frozenset({"fuel", "air_criteria", "air_special", "ghg", "cap_control", "water"})
EIA_METRICS = frozenset({
    "concentration",
    "annual_emission",
    "emission_rate",
    "emission_intensity",
    "fuel_consumption",
    "fuel_rate",
    "cap_limit",
    "water_volume",
    "temperature",
    "other",
})
EIA_VALUE_STATUSES = frozenset({"exact", "approx", "range", "lt_dl", "not_listed", "not_applicable"})
HIST_VALUE_STATUSES = frozenset({"exact", "approx", "lt_dl", "missing", "not_applicable"})
NULL_ONLY_STATUSES = frozenset({"not_listed", "not_applicable", "missing"})
VALUE_NATURES = frozenset({
    "eia_commitment",
    "cap_limit",
    "eia_estimate",
    "contract_guarantee",
    "proposed_limit",
    "permit_limit",
    "alert_trigger",
    "design_assumption",
})
REVIEW_STATUSES = frozenset({"approved", "under_review"})
PERIOD_TYPES = frozenset({"year", "quarter", "month"})
EMISSION_METRICS = frozenset({"emission_ton", "concentration", "intensity"})
EMISSION_BASES = frozenset({
    "cems",
    "stack_test",
    "fee_declaration",
    "sustainability_report",
    "internal_report",
})
FUEL_BASES = frozenset({
    "sustainability_report",
    "energy_admin",
    "internal_report",
})
EXTRA_EIA_ITEMS = frozenset({"capacity", "water_intake", "thermal_discharge"})


class DatabaseValidationError(ValueError):
    """資料庫 JSON 驗證失敗時拋出的例外。"""

    def __init__(self, errors: Sequence[str]):
        self.errors = tuple(errors)
        super().__init__("\n".join(self.errors))


@dataclass(frozen=True)
class ValidationReport:
    ok: bool
    errors: Tuple[str, ...]
    counts: Dict[str, int]


def _load_json(path: Path, errors: List[str]) -> Dict[str, Any]:
    if not path.is_file():
        errors.append(f"缺少資料檔：{path.name}")
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (UnicodeError, json.JSONDecodeError) as exc:
        errors.append(f"{path.name} 解析失敗：{exc}")
        return {}
    if not isinstance(data, dict):
        errors.append(f"{path.name} 頂層必須為 JSON 物件")
        return {}
    if data.get("schema_version") != "1.0":
        errors.append(f"{path.name} schema_version 必須為 '1.0'")
    return data


def _collect_ids(items: Any, label: str, errors: List[str]) -> Dict[str, Dict[str, Any]]:
    by_id: Dict[str, Dict[str, Any]] = {}
    if not isinstance(items, list):
        errors.append(f"缺少陣列：{label}")
        return by_id
    for idx, item in enumerate(items):
        if not isinstance(item, dict) or not isinstance(item.get("id"), str) or not item["id"].strip():
            errors.append(f"{label}[{idx}] 缺少有效字串 id")
            continue
        item_id = item["id"]
        if item_id in by_id:
            errors.append(f"{label} 出現重複 id：{item_id}")
        by_id[item_id] = item
    return by_id


def _is_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _validate_period(rec: Dict[str, Any], prefix: str, errors: List[str]) -> None:
    year = rec.get("year_ad")
    if not isinstance(year, int) or isinstance(year, bool) or not (1950 <= year <= 2100):
        errors.append(f"{prefix}: year_ad 須為 1950～2100 整數")
    ptype = rec.get("period_type")
    pval = rec.get("period_value")
    if ptype not in PERIOD_TYPES:
        errors.append(f"{prefix}: period_type 無效 ({ptype})")
        return
    if ptype == "year":
        if pval is not None:
            errors.append(f"{prefix}: period_type='year' 時 period_value 須為 null")
    elif ptype == "quarter":
        if not isinstance(pval, int) or isinstance(pval, bool) or not (1 <= pval <= 4):
            errors.append(f"{prefix}: period_type='quarter' 時 period_value 須為 1～4")
    elif ptype == "month":
        if not isinstance(pval, int) or isinstance(pval, bool) or not (1 <= pval <= 12):
            errors.append(f"{prefix}: period_type='month' 時 period_value 須為 1～12")


def validate_database(data_dir: Path) -> Tuple[ValidationReport, Dict[str, Any]]:
    errors: List[str] = []

    # ---- 一、環評資料區塊（獨立主檔） ----
    eia_catalog = _load_json(data_dir / "catalog.json", errors)
    eia_doc = _load_json(data_dir / "eia_records.json", errors)
    trans_doc = _load_json(data_dir / "unit_transitions.json", errors)

    eia_plants = _collect_ids(eia_catalog.get("plants"), "catalog.plants", errors)
    eia_projects = _collect_ids(eia_catalog.get("projects"), "catalog.projects", errors)
    eia_units = _collect_ids(eia_catalog.get("units"), "catalog.units", errors)
    eia_pollutants = _collect_ids(eia_catalog.get("pollutants"), "catalog.pollutants", errors)
    eia_fuels = _collect_ids(eia_catalog.get("fuels"), "catalog.fuels", errors)
    eia_sources = _collect_ids(eia_catalog.get("sources"), "catalog.sources", errors)

    for pid, proj in eia_projects.items():
        if proj.get("plant_id") not in eia_plants:
            errors.append(f"catalog.projects[{pid}]: plant_id 不存在 ({proj.get('plant_id')})")
        if proj.get("review_status") not in REVIEW_STATUSES:
            errors.append(f"catalog.projects[{pid}]: review_status 無效 ({proj.get('review_status')})")

    for uid, unit in eia_units.items():
        if unit.get("plant_id") not in eia_plants:
            errors.append(f"catalog.units[{uid}]: plant_id 不存在 ({unit.get('plant_id')})")
        if unit.get("scope_level") not in SCOPE_LEVELS:
            errors.append(f"catalog.units[{uid}]: scope_level 無效 ({unit.get('scope_level')})")

    for sid, src in eia_sources.items():
        if src.get("plant_id") not in eia_plants:
            errors.append(f"catalog.sources[{sid}]: plant_id 不存在 ({src.get('plant_id')})")

    valid_eia_items = set(eia_pollutants) | set(eia_fuels) | EXTRA_EIA_ITEMS

    eia_records = eia_doc.get("records", [])
    if not isinstance(eia_records, list):
        errors.append("eia_records.json 的 records 須為陣列")
        eia_records = []
    seen_eia_ids = set()
    for idx, rec in enumerate(eia_records):
        rid = rec.get("id") if isinstance(rec, dict) else None
        prefix = f"eia_records[{rid or idx}]"
        if not isinstance(rec, dict) or not isinstance(rid, str) or not rid.strip():
            errors.append(f"{prefix}: 缺少有效字串 id")
            continue
        if rid in seen_eia_ids:
            errors.append(f"{prefix}: 重複 id")
        seen_eia_ids.add(rid)

        if rec.get("plant_id") not in eia_plants:
            errors.append(f"{prefix}: plant_id 不存在 ({rec.get('plant_id')})")
        if rec.get("project_id") not in eia_projects:
            errors.append(f"{prefix}: project_id 不存在 ({rec.get('project_id')})")
        elif eia_projects[rec["project_id"]].get("plant_id") != rec.get("plant_id"):
            errors.append(f"{prefix}: project_id 與 plant_id 不一致")
        uid = rec.get("unit_id")
        if uid != "ALL" and uid not in eia_units:
            errors.append(f"{prefix}: unit_id 不存在 ({uid})")
        if rec.get("scope_level") not in SCOPE_LEVELS:
            errors.append(f"{prefix}: scope_level 無效 ({rec.get('scope_level')})")
        if rec.get("category") not in EIA_CATEGORIES:
            errors.append(f"{prefix}: category 無效 ({rec.get('category')})")
        if rec.get("item_id") not in valid_eia_items:
            errors.append(f"{prefix}: item_id 未定義於字典 ({rec.get('item_id')})")
        if rec.get("metric") not in EIA_METRICS:
            errors.append(f"{prefix}: metric 無效 ({rec.get('metric')})")
        vstatus = rec.get("value_status")
        if vstatus not in EIA_VALUE_STATUSES:
            errors.append(f"{prefix}: value_status 無效 ({vstatus})")
        vnum = rec.get("value_numeric")
        if vnum is not None and not _is_number(vnum):
            errors.append(f"{prefix}: value_numeric 須為數值或 null")
        if vstatus in NULL_ONLY_STATUSES and vnum is not None:
            errors.append(f"{prefix}: value_status='{vstatus}' 時 value_numeric 必須為 null，不可填 {vnum}")
        if not isinstance(rec.get("value_display"), str) or not rec["value_display"].strip():
            errors.append(f"{prefix}: value_display 不可為空")
        if rec.get("value_nature") not in VALUE_NATURES:
            errors.append(f"{prefix}: value_nature 無效 ({rec.get('value_nature')})")
        if rec.get("source_id") not in eia_sources:
            errors.append(f"{prefix}: source_id 不存在 ({rec.get('source_id')})")
        if not isinstance(rec.get("source_ref"), str) or not rec["source_ref"].strip():
            errors.append(f"{prefix}: source_ref 不可為空")
        if rec.get("review_status") not in REVIEW_STATUSES:
            errors.append(f"{prefix}: review_status 無效 ({rec.get('review_status')})")

    trans_plants = trans_doc.get("plants", [])
    if not isinstance(trans_plants, list):
        errors.append("unit_transitions.json 的 plants 須為陣列")
        trans_plants = []
    for idx, tp in enumerate(trans_plants):
        pid = tp.get("plant_id") if isinstance(tp, dict) else None
        prefix = f"unit_transitions[{pid or idx}]"
        if not isinstance(tp, dict) or pid not in eia_plants:
            errors.append(f"{prefix}: plant_id 不存在 ({pid})")
            continue
        for p1_idx, yr in enumerate(tp.get("phase1_yearly", [])):
            yprefix = f"{prefix}.phase1_yearly[{yr.get('id', p1_idx)}]"
            if yr.get("source_id") not in eia_sources:
                errors.append(f"{yprefix}: source_id 不存在")
            for scen in ("worst", "normal"):
                sc = yr.get(scen, {})
                for pol_key in ("pm", "sox", "nox"):
                    entry = sc.get(pol_key, {})
                    coal_v = entry.get("coal") or 0
                    gas_v = entry.get("gas") or 0
                    if coal_v + gas_v != entry.get("total"):
                        errors.append(f"{yprefix}.{scen}.{pol_key}: coal+gas ({coal_v+gas_v}) != total ({entry.get('total')})")
        for p2_idx, st in enumerate(tp.get("phase2_stages", [])):
            sprefix = f"{prefix}.phase2_stages[{st.get('id', p2_idx)}]"
            if st.get("source_id") not in eia_sources:
                errors.append(f"{sprefix}: source_id 不存在")
            if st.get("pm", 0) + st.get("sox", 0) + st.get("nox", 0) != st.get("total"):
                errors.append(f"{sprefix}: pm+sox+nox != total")

    # ---- 二、歷年資料區塊（獨立於環評之多電廠主檔） ----
    hist_catalog = _load_json(data_dir / "history_catalog.json", errors)
    em_doc = _load_json(data_dir / "historical_emissions.json", errors)
    fuel_doc = _load_json(data_dir / "historical_fuels.json", errors)

    hist_plants = _collect_ids(hist_catalog.get("plants"), "history_catalog.plants", errors)
    hist_units = _collect_ids(hist_catalog.get("units"), "history_catalog.units", errors)
    hist_pollutants = _collect_ids(hist_catalog.get("pollutants"), "history_catalog.pollutants", errors)
    hist_fuels = _collect_ids(hist_catalog.get("fuels"), "history_catalog.fuels", errors)
    hist_sources = _collect_ids(hist_catalog.get("sources"), "history_catalog.sources", errors)

    for uid, unit in hist_units.items():
        if unit.get("plant_id") not in hist_plants:
            errors.append(f"history_catalog.units[{uid}]: plant_id 不存在 ({unit.get('plant_id')})")

    em_records = em_doc.get("records", [])
    if not isinstance(em_records, list):
        errors.append("historical_emissions.json 的 records 須為陣列")
        em_records = []
    seen_em_ids = set()
    for idx, rec in enumerate(em_records):
        rid = rec.get("id") if isinstance(rec, dict) else None
        prefix = f"historical_emissions[{rid or idx}]"
        if not isinstance(rec, dict) or not isinstance(rid, str) or not rid.strip():
            errors.append(f"{prefix}: 缺少有效字串 id")
            continue
        if rid in seen_em_ids:
            errors.append(f"{prefix}: 重複 id")
        seen_em_ids.add(rid)
        _validate_period(rec, prefix, errors)
        if rec.get("plant_id") not in hist_plants:
            errors.append(f"{prefix}: plant_id 不存在於 history_catalog ({rec.get('plant_id')})")
        uid = rec.get("unit_id")
        if uid != "ALL" and uid not in hist_units:
            errors.append(f"{prefix}: unit_id 不存在於 history_catalog ({uid})")
        if rec.get("scope_level") not in SCOPE_LEVELS:
            errors.append(f"{prefix}: scope_level 無效")
        if rec.get("pollutant_id") not in hist_pollutants:
            errors.append(f"{prefix}: pollutant_id 不存在於 history_catalog ({rec.get('pollutant_id')})")
        if rec.get("metric") not in EMISSION_METRICS:
            errors.append(f"{prefix}: metric 無效 ({rec.get('metric')})")
        vstatus = rec.get("value_status")
        if vstatus not in HIST_VALUE_STATUSES:
            errors.append(f"{prefix}: value_status 無效 ({vstatus})")
        vnum = rec.get("value_numeric")
        if vnum is not None and not _is_number(vnum):
            errors.append(f"{prefix}: value_numeric 須為數值或 null")
        if vstatus in NULL_ONLY_STATUSES and vnum is not None:
            errors.append(f"{prefix}: value_status='{vstatus}' 時 value_numeric 必須為 null")
        if rec.get("basis") not in EMISSION_BASES:
            errors.append(f"{prefix}: basis 無效 ({rec.get('basis')})")
        if rec.get("source_id") not in hist_sources:
            errors.append(f"{prefix}: source_id 不存在於 history_catalog ({rec.get('source_id')})")

    fuel_records = fuel_doc.get("records", [])
    if not isinstance(fuel_records, list):
        errors.append("historical_fuels.json 的 records 須為陣列")
        fuel_records = []
    seen_fuel_ids = set()
    for idx, rec in enumerate(fuel_records):
        rid = rec.get("id") if isinstance(rec, dict) else None
        prefix = f"historical_fuels[{rid or idx}]"
        if not isinstance(rec, dict) or not isinstance(rid, str) or not rid.strip():
            errors.append(f"{prefix}: 缺少有效字串 id")
            continue
        if rid in seen_fuel_ids:
            errors.append(f"{prefix}: 重複 id")
        seen_fuel_ids.add(rid)
        _validate_period(rec, prefix, errors)
        if rec.get("plant_id") not in hist_plants:
            errors.append(f"{prefix}: plant_id 不存在於 history_catalog ({rec.get('plant_id')})")
        uid = rec.get("unit_id")
        if uid != "ALL" and uid not in hist_units:
            errors.append(f"{prefix}: unit_id 不存在於 history_catalog ({uid})")
        if rec.get("scope_level") not in SCOPE_LEVELS:
            errors.append(f"{prefix}: scope_level 無效")
        if rec.get("fuel_id") not in hist_fuels:
            errors.append(f"{prefix}: fuel_id 不存在於 history_catalog ({rec.get('fuel_id')})")
        vstatus = rec.get("value_status")
        if vstatus not in HIST_VALUE_STATUSES:
            errors.append(f"{prefix}: value_status 無效 ({vstatus})")
        vnum = rec.get("value_numeric")
        if vnum is not None and not _is_number(vnum):
            errors.append(f"{prefix}: value_numeric 須為數值或 null")
        if vstatus in NULL_ONLY_STATUSES and vnum is not None:
            errors.append(f"{prefix}: value_status='{vstatus}' 時 value_numeric 必須為 null")
        if rec.get("basis") not in FUEL_BASES:
            errors.append(f"{prefix}: basis 無效 ({rec.get('basis')})")
        if rec.get("source_id") not in hist_sources:
            errors.append(f"{prefix}: source_id 不存在於 history_catalog ({rec.get('source_id')})")

    # ---- 三、新複循環機組季別估算（含預估值，獨立於歷年實績） ----
    new_units_doc: Dict[str, Any] = {}
    nu_path = data_dir / "new_units_estimate.json"
    if nu_path.exists():
        new_units_doc = _load_json(nu_path, errors)
        nu_units = _collect_ids(
            [{**u, "id": u.get("key")} for u in new_units_doc.get("units", [])], "new_units_estimate.units", errors
        )
        for key, unit in nu_units.items():
            if unit.get("plant_id") not in hist_plants:
                errors.append(f"new_units_estimate.units[{key}]: plant_id 不存在於 history_catalog ({unit.get('plant_id')})")
            if unit.get("unit_id") not in hist_units:
                errors.append(f"new_units_estimate.units[{key}]: unit_id 不存在於 history_catalog ({unit.get('unit_id')})")
        basis_labels = new_units_doc.get("basis_labels", {})
        seen_nu: set = set()
        for idx, rec in enumerate(new_units_doc.get("records", [])):
            prefix = f"new_units_estimate.records[{rec.get('id', idx)}]"
            if rec.get("id") in seen_nu:
                errors.append(f"{prefix}: id 重複")
            seen_nu.add(rec.get("id"))
            if rec.get("unit_key") not in nu_units:
                errors.append(f"{prefix}: unit_key 不存在 ({rec.get('unit_key')})")
            if rec.get("quarter") not in (1, 2, 3, 4):
                errors.append(f"{prefix}: quarter 必須為 1–4")
            if rec.get("declared_basis") not in basis_labels:
                errors.append(f"{prefix}: declared_basis 未定義 ({rec.get('declared_basis')})")
            for k in ("declared_pm_t", "declared_nox_t", "monitored_pm_t", "monitored_nox_t", "gas_knm3"):
                v = rec.get(k)
                if v is not None and (not _is_number(v) or v < 0):
                    errors.append(f"{prefix}: {k} 必須為非負數值")
        for chk in new_units_doc.get("checks", []):
            if not chk.get("ok"):
                errors.append(f"new_units_estimate.checks: {chk.get('unit')} {chk.get('item')} 四季加總與年合計不符")

    counts = {
        "eia_plants": len(eia_plants),
        "eia_projects": len(eia_projects),
        "eia_units": len(eia_units),
        "eia_sources": len(eia_sources),
        "eia_records": len(eia_records),
        "transition_plants": len(trans_plants),
        "history_plants": len(hist_plants),
        "history_units": len(hist_units),
        "historical_emissions": len(em_records),
        "historical_fuels": len(fuel_records),
        "new_units_records": len(new_units_doc.get("records", [])),
    }
    report = ValidationReport(ok=not errors, errors=tuple(errors), counts=counts)
    bundle = {
        "eia": {
            "catalog": eia_catalog,
            "records": eia_records,
            "unit_transitions": trans_plants,
        },
        "history": {
            "catalog": hist_catalog,
            "emissions": em_records,
            "fuels": fuel_records,
            "new_units": new_units_doc,
        },
    }
    return report, bundle


def load_and_validate_db(data_dir: Path) -> Dict[str, Any]:
    report, bundle = validate_database(data_dir)
    if not report.ok:
        raise DatabaseValidationError(report.errors)
    return bundle


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="驗證台電業務資料庫 JSON 結構與參照完整性")
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=Path(__file__).resolve().parents[1] / "data",
        help="data 目錄路徑",
    )
    parser.add_argument("--json", action="store_true", help="以 JSON 格式輸出結果")
    args = parser.parse_args(argv)

    report, _ = validate_database(args.data_dir.resolve())
    if args.json:
        print(json.dumps({"ok": report.ok, "counts": report.counts, "errors": list(report.errors)}, ensure_ascii=False, indent=2))
    else:
        status = "PASS" if report.ok else "FAIL"
        print(f"資料庫驗證狀態：{status}")
        print(
            f"[環評] 電廠 {report.counts['eia_plants']}、環評案 {report.counts['eia_projects']}、"
            f"來源 {report.counts['eia_sources']}、環評項目 {report.counts['eia_records']}"
        )
        print(
            f"[歷年] 電廠主檔 {report.counts['history_plants']}、機組 {report.counts['history_units']}、"
            f"排放實績 {report.counts['historical_emissions']}、燃料實績 {report.counts['historical_fuels']}"
        )
        print(f"[新複循環機組] 季別估算紀錄 {report.counts['new_units_records']}（含預估，不併入歷年實績）")
        for err in report.errors:
            print(f"  - {err}")
    return 0 if report.ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
