from html.parser import HTMLParser
import json
from pathlib import Path
import re
import unittest

from scripts.validate_db import load_and_validate_db


ROOT = Path(__file__).resolve().parents[1]
INDEX = (ROOT / "index.html").read_text(encoding="utf-8")


class _IdParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.by_id = {}

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if values.get("id"):
            self.by_id[values["id"]] = {"tag": tag, **values}


class DatabaseUiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parser = _IdParser()
        cls.parser.feed(INDEX)

    def test_four_primary_workspace_tabs_and_panels_are_bound(self):
        for ws in ("db", "emissions", "fuels", "eia"):
            with self.subTest(workspace=ws):
                tab = self.parser.by_id[f"wstab-{ws}"]
                panel = self.parser.by_id[f"ws-{ws}"]
                self.assertEqual(tab["role"], "tab")
                self.assertEqual(tab["aria-controls"], f"ws-{ws}")
                self.assertEqual(panel["role"], "tabpanel")
                self.assertEqual(panel["aria-labelledby"], f"wstab-{ws}")

    def test_transitions_workspace_lives_inside_taichung_p3_panel(self):
        self.assertNotIn("wstab-transitions", self.parser.by_id)
        p3_start = INDEX.index('id="panel-p3"')
        p3_end = INDEX.index('id="plant-hsiehho"')
        p3_html = INDEX[p3_start:p3_end]
        for elem_id in (
            "tc-tr-board",
            "tc-tr-chart",
            "tc-tr-tables",
            "trNodeBar",
            "trUnitBoard",
            "trStageDetail",
            "trChartModeTabs",
            "trPollutantSeg",
            "trScenarioSeg",
            "trChartTypeSeg",
            "trOverlayUnits",
            "trChartStage",
            "trP1TableWrap",
            "trP2TableWrap",
        ):
            with self.subTest(elem_id=elem_id):
                self.assertIn(f'id="{elem_id}"', p3_html)

    def test_database_subtabs_are_organized_by_domain_topics(self):
        for dbtab in ("matrix", "special", "fuel", "air", "water", "all"):
            with self.subTest(dbtab=dbtab):
                self.assertIn(f"dbtab-{dbtab}", self.parser.by_id)
                self.assertEqual(self.parser.by_id[f"dbtab-{dbtab}"]["role"], "tab")

    def test_embedded_json_is_valid_and_matches_data_files(self):
        match = re.search(r'<script id="tpcDbData" type="application/json">(.*?)</script>', INDEX, re.S)
        self.assertIsNotNone(match, "index.html 缺少內嵌資料庫 JSON")
        embedded = json.loads(match.group(1).replace("<\\/", "</"))
        source = load_and_validate_db(ROOT / "data")
        self.assertEqual(embedded, source)

    def test_hsingta2_panel_and_deploy_page_exist_with_under_review_status(self):
        self.assertIn("ptab-hsingta2", self.parser.by_id)
        self.assertIn("plant-hsingta2", self.parser.by_id)
        self.assertIn("審查中", INDEX)
        deploy_path = ROOT / "hsingta2" / "index.html"
        self.assertTrue(deploy_path.is_file(), "缺少興達二期獨立部署頁")
        page = deploy_path.read_text(encoding="utf-8")
        self.assertIn("興達電廠第二期更新改建計畫", page)
        self.assertIn("審查中", page)

    def test_self_contained_no_external_cdn_and_no_export_controls(self):
        self.assertNotRegex(INDEX, r'<script[^>]+src=["\']https?://')
        self.assertNotRegex(INDEX, r'<link[^>]+href=["\']https?://')
        self.assertNotIn("匯出 CSV", INDEX)
        self.assertNotIn("匯出 Excel", INDEX)
        self.assertNotIn("download=", INDEX)

    def test_visual_system_still_contains_no_gradients(self):
        self.assertNotIn("linear-gradient", INDEX)
        self.assertNotIn("radial-gradient", INDEX)


if __name__ == "__main__":
    unittest.main()
