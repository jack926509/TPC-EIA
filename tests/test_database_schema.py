import json
from pathlib import Path
import tempfile
import unittest

from scripts.validate_db import DatabaseValidationError, load_and_validate_db, validate_database


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
ALL_DATA_FILES = (
    "catalog.json",
    "eia_records.json",
    "unit_transitions.json",
    "history_catalog.json",
    "historical_emissions.json",
    "historical_fuels.json",
    "new_units_estimate.json",
)


class DatabaseSchemaTests(unittest.TestCase):
    def test_committed_database_passes_validation_with_decoupled_domains(self):
        report, bundle = validate_database(DATA_DIR)
        self.assertTrue(report.ok, "資料庫驗證失敗：\n" + "\n".join(report.errors))
        self.assertEqual(report.counts["eia_plants"], 5)
        self.assertEqual(report.counts["eia_projects"], 7)
        self.assertGreaterEqual(report.counts["eia_records"], 70)
        self.assertGreaterEqual(report.counts["history_plants"], 10)
        self.assertEqual(len(bundle["eia"]["unit_transitions"][0]["phase1_yearly"]), 8)
        self.assertEqual(len(bundle["eia"]["unit_transitions"][0]["phase2_stages"]), 5)
        # 歷年電廠主檔包含非環評電廠，確認與環評資料完全切割
        hist_plant_ids = {p["id"] for p in bundle["history"]["catalog"]["plants"]}
        eia_plant_ids = {p["id"] for p in bundle["eia"]["catalog"]["plants"]}
        self.assertTrue({"linkou", "datan", "nanpu"}.issubset(hist_plant_ids))
        self.assertFalse({"linkou", "datan", "nanpu"}.intersection(eia_plant_ids))

    def test_all_seven_projects_have_fuel_air_nh3_and_hcho_records(self):
        bundle = load_and_validate_db(DATA_DIR)
        records = bundle["eia"]["records"]
        expected_projects = {
            "taichung-p1",
            "taichung-p2",
            "hsiehho",
            "dalin",
            "hsingta-p1",
            "hsingta-p2",
            "tunghsiao-p2",
        }
        self.assertEqual({r["project_id"] for r in records}, expected_projects)
        for project_id in expected_projects:
            items = {r["item_id"] for r in records if r["project_id"] == project_id}
            with self.subTest(project_id=project_id):
                for req in ("lng", "nox", "nh3", "hcho", "co2e"):
                    self.assertIn(req, items)

    def test_validator_rejects_zero_for_not_listed_values(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            for name in ALL_DATA_FILES:
                (tmp_dir / name).write_text((DATA_DIR / name).read_text(encoding="utf-8"), encoding="utf-8")

            bad_eia = json.loads((tmp_dir / "eia_records.json").read_text(encoding="utf-8"))
            for rec in bad_eia["records"]:
                if rec["value_status"] == "not_listed":
                    rec["value_numeric"] = 0
                    break
            (tmp_dir / "eia_records.json").write_text(json.dumps(bad_eia, ensure_ascii=False), encoding="utf-8")

            with self.assertRaises(DatabaseValidationError) as ctx:
                load_and_validate_db(tmp_dir)
            self.assertTrue(any("value_numeric 必須為 null" in err for err in ctx.exception.errors))

    def test_history_records_support_non_eia_plants_independently(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            for name in ALL_DATA_FILES:
                (tmp_dir / name).write_text((DATA_DIR / name).read_text(encoding="utf-8"), encoding="utf-8")

            hist_cat = json.loads((tmp_dir / "history_catalog.json").read_text(encoding="utf-8"))
            hist_cat["units"].append({"id": "linkou-fixture-u1", "plant_id": "linkou", "name": "林口新1號機"})
            hist_cat["sources"].append({"id": "hist-2024", "title": "113年歷年排放與燃料統計"})
            (tmp_dir / "history_catalog.json").write_text(json.dumps(hist_cat, ensure_ascii=False), encoding="utf-8")

            (tmp_dir / "historical_emissions.json").write_text(
                json.dumps(
                    {
                        "schema_version": "1.0",
                        "records": [
                            {
                                "id": "em-2024-linkou-fixture-u1-nox",
                                "year_ad": 2024,
                                "period_type": "year",
                                "period_value": None,
                                "plant_id": "linkou",
                                "unit_id": "linkou-fixture-u1",
                                "scope_level": "unit",
                                "pollutant_id": "nox",
                                "metric": "emission_ton",
                                "value_numeric": 1240.5,
                                "value_display": "1,240.5",
                                "unit": "公噸/年",
                                "value_status": "exact",
                                "basis": "cems",
                                "conditions": "年度實績",
                                "source_id": "hist-2024",
                                "source_ref": "表1",
                                "notes": "",
                            }
                        ],
                    },
                    ensure_ascii=False,
                ),
                encoding="utf-8",
            )
            (tmp_dir / "historical_fuels.json").write_text(
                json.dumps(
                    {
                        "schema_version": "1.0",
                        "records": [
                            {
                                "id": "fuel-2024-datan-all-lng",
                                "year_ad": 2024,
                                "period_type": "year",
                                "period_value": None,
                                "plant_id": "datan",
                                "unit_id": "ALL",
                                "scope_level": "plant",
                                "fuel_id": "lng",
                                "value_numeric": 4200000,
                                "value_display": "4,200,000",
                                "unit": "公噸/年",
                                "value_status": "exact",
                                "generation_mwh": 28000000,
                                "capacity_factor_pct": 78.2,
                                "basis": "internal_report",
                                "source_id": "hist-2024",
                                "source_ref": "燃料表",
                                "notes": "",
                            }
                        ],
                    },
                    ensure_ascii=False,
                ),
                encoding="utf-8",
            )
            report, _ = validate_database(tmp_dir)
            self.assertTrue(report.ok, f"非環評電廠（林口、大潭）之歷年紀錄應通過驗證：{report.errors}")
            self.assertEqual(report.counts["historical_emissions"], 1)
            self.assertEqual(report.counts["historical_fuels"], 1)


    def test_new_units_estimate_is_separate_and_checked(self):
        bundle = load_and_validate_db(DATA_DIR)
        nu = bundle["history"]["new_units"]
        self.assertEqual({u["unit_id"] for u in nu["units"]},
                         {"hsingta-new1c", "hsingta-new2c", "hsingta-new3c", "taichung-cc1", "taichung-cc2"})
        self.assertTrue(all(c["ok"] for c in nu["checks"]))
        self.assertTrue(any(r["is_forecast"] for r in nu["records"]))
        # 預估值不得出現在歷年實績
        self.assertFalse(any("預估" in (r.get("notes") or "") and r["year_ad"] == 2026 and r.get("unit_id") in
                             {u["unit_id"] for u in nu["units"]} for r in bundle["history"]["emissions"]))

        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            for name in ALL_DATA_FILES:
                (tmp_dir / name).write_text((DATA_DIR / name).read_text(encoding="utf-8"), encoding="utf-8")
            bad = json.loads((tmp_dir / "new_units_estimate.json").read_text(encoding="utf-8"))
            bad["units"][0]["unit_id"] = "hsingta-not-exist"
            bad["records"][0]["declared_basis"] = "guess"
            (tmp_dir / "new_units_estimate.json").write_text(json.dumps(bad, ensure_ascii=False), encoding="utf-8")
            with self.assertRaises(DatabaseValidationError) as ctx:
                load_and_validate_db(tmp_dir)
            self.assertTrue(any("unit_id 不存在於 history_catalog" in e for e in ctx.exception.errors))
            self.assertTrue(any("declared_basis 未定義" in e for e in ctx.exception.errors))

if __name__ == "__main__":
    unittest.main()
