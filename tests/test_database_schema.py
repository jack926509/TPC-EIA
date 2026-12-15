import json
from pathlib import Path
import tempfile
import unittest

from scripts.validate_db import DatabaseValidationError, load_and_validate_db, validate_database


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"


class DatabaseSchemaTests(unittest.TestCase):
    def test_committed_database_passes_validation(self):
        report, bundle = validate_database(DATA_DIR)
        self.assertTrue(report.ok, f"資料庫驗證失敗：\n" + "\n".join(report.errors))
        self.assertEqual(report.counts["plants"], 5)
        self.assertEqual(report.counts["projects"], 7)
        self.assertGreaterEqual(report.counts["eia_records"], 70)
        self.assertEqual(report.counts["transition_plants"], 1)
        self.assertIsInstance(bundle["historical_emissions"], list)
        self.assertIsInstance(bundle["historical_fuels"], list)
        self.assertEqual(len(bundle["unit_transitions"][0]["phase1_yearly"]), 8)
        self.assertEqual(len(bundle["unit_transitions"][0]["phase2_stages"]), 5)

    def test_all_seven_projects_have_fuel_air_nh3_and_hcho_records(self):
        bundle = load_and_validate_db(DATA_DIR)
        records = bundle["eia_records"]
        expected_projects = {
            "taichung-p1",
            "taichung-p2",
            "hsiehho",
            "dalin",
            "hsingta-p1",
            "hsingta-p2",
            "tunghsiao-p2",
        }
        actual_projects = {r["project_id"] for r in records}
        self.assertEqual(actual_projects, expected_projects)

        for project_id in expected_projects:
            proj_recs = [r for r in records if r["project_id"] == project_id]
            items = {r["item_id"] for r in proj_recs}
            with self.subTest(project_id=project_id):
                self.assertIn("lng", items, f"{project_id} 缺少天然氣需求紀錄")
                self.assertIn("nox", items, f"{project_id} 缺少 NOx 紀錄")
                self.assertIn("nh3", items, f"{project_id} 缺少氨氣／溢氨紀錄")
                self.assertIn("hcho", items, f"{project_id} 缺少甲醛紀錄")
                self.assertIn("co2e", items, f"{project_id} 缺少溫室氣體紀錄")

    def test_validator_rejects_zero_for_not_listed_values(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            for name in ("catalog.json", "eia_records.json", "historical_emissions.json", "historical_fuels.json", "unit_transitions.json"):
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

    def test_validator_validates_historical_emissions_and_fuels_when_populated(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            for name in ("catalog.json", "eia_records.json", "unit_transitions.json"):
                (tmp_dir / name).write_text((DATA_DIR / name).read_text(encoding="utf-8"), encoding="utf-8")

            (tmp_dir / "historical_emissions.json").write_text(
                json.dumps(
                    {
                        "schema_version": "1.0",
                        "records": [
                            {
                                "id": "em-2024-taichung-all-nox-ton",
                                "year_ad": 2024,
                                "period_type": "year",
                                "period_value": None,
                                "plant_id": "taichung",
                                "unit_id": "ALL",
                                "scope_level": "plant",
                                "pollutant_id": "nox",
                                "metric": "emission_ton",
                                "value_numeric": 5120.5,
                                "value_display": "5,120.5",
                                "unit": "公噸/年",
                                "value_status": "exact",
                                "basis": "cems",
                                "conditions": "全廠年度彙總",
                                "source_id": "tc1-c05",
                                "source_ref": "測試來源",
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
                                "id": "fuel-2024-taichung-p1-lng",
                                "year_ad": 2024,
                                "period_type": "month",
                                "period_value": 12,
                                "plant_id": "taichung",
                                "unit_id": "taichung-p1-ccgt",
                                "scope_level": "phase",
                                "fuel_id": "lng",
                                "value_numeric": 125000,
                                "value_display": "125,000",
                                "unit": "公噸",
                                "value_status": "exact",
                                "generation_mwh": 850000,
                                "capacity_factor_pct": 82.5,
                                "basis": "internal_report",
                                "source_id": "tc1-c05",
                                "source_ref": "測試月報",
                                "notes": "",
                            }
                        ],
                    },
                    ensure_ascii=False,
                ),
                encoding="utf-8",
            )
            report, _ = validate_database(tmp_dir)
            self.assertTrue(report.ok, f"有效歷年資料應通過驗證：{report.errors}")
            self.assertEqual(report.counts["historical_emissions"], 1)
            self.assertEqual(report.counts["historical_fuels"], 1)


if __name__ == "__main__":
    unittest.main()
