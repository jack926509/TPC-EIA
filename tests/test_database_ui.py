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

    def test_two_independent_domains_separate_eia_from_history(self):
        for elem_id in ("dtab-eia", "dtab-history", "eiaSubnavRow", "historySubnavRow"):
            with self.subTest(elem_id=elem_id):
                self.assertIn(elem_id, self.parser.by_id)
        for elem_id in ("ptab-overview", "ws-eia-overview", "htab-emissions", "ws-history-emissions", "htab-fuels", "ws-history-fuels"):
            with self.subTest(elem_id=elem_id):
                self.assertIn(elem_id, self.parser.by_id)

    def test_database_subtabs_are_organized_by_domain_topics(self):
        for dbtab in ("matrix", "special", "fuel", "air", "water", "all"):
            with self.subTest(dbtab=dbtab):
                self.assertIn(f"dbtab-{dbtab}", self.parser.by_id)
                self.assertEqual(self.parser.by_id[f"dbtab-{dbtab}"]["role"], "tab")

    def test_embedded_json_is_valid_and_matches_data_files(self):
        match = re.search(r'<script id="tpcDbData" type="application/json">(.*?)</script>', INDEX, re.S)
        self.assertIsNotNone(match, "index.html 缺少內嵌資料庫 JSON")
        embedded = json.loads(match.group(1).replace("<\\/", "</"))
        # 歷年紀錄以欄式（cols/rows）內嵌：還原後須與資料檔逐欄一致（內嵌時省略未用之 id）
        for key in ("emissions", "fuels"):
            table = embedded["history"][key]
            embedded["history"][key] = [dict(zip(table["cols"], row)) for row in table["rows"]]
        source = load_and_validate_db(ROOT / "data")
        for key in ("emissions", "fuels"):
            cols = [r.keys() for r in embedded["history"][key][:1]]
            keep = set(cols[0]) if cols else set()
            source["history"][key] = [{c: rec.get(c) for c in keep} for rec in source["history"][key]]
            embedded["history"][key] = [{c: rec.get(c) for c in keep} for rec in embedded["history"][key]]
        self.assertEqual(embedded, source)

    def test_taichung_original_p3_untouched_and_projection_lives_in_p4(self):
        p3_start = INDEX.index('id="panel-p3"')
        p4_start = INDEX.index('id="panel-p4"')
        hh_start = INDEX.index('id="plant-hsiehho"')
        p3_html = INDEX[p3_start:p4_start]
        p4_html = INDEX[p4_start:hh_start]
        self.assertNotIn('id="tc-tr-board"', p3_html, "原始機組更替分頁（p3）不可被改動")
        for elem_id in ("tc-tr-board", "tc-tr-chart", "tc-tr-tables", "trUnitBoard", "trChartStage"):
            with self.subTest(elem_id=elem_id):
                self.assertIn(f'id="{elem_id}"', p4_html)

    def test_hsingta2_panel_and_deploy_page_exist_with_under_review_status(self):
        self.assertIn("ptab-hsingta2", self.parser.by_id)
        self.assertIn("plant-hsingta2", self.parser.by_id)
        self.assertIn("審查中", INDEX)
        deploy_path = ROOT / "hsingta2" / "index.html"
        self.assertTrue(deploy_path.is_file(), "缺少興達二期獨立部署頁")

    def test_self_contained_no_external_cdn_and_no_export_controls(self):
        self.assertNotRegex(INDEX, r'<script[^>]+src=["\']https?://')
        self.assertNotRegex(INDEX, r'<link[^>]+href=["\']https?://')
        self.assertNotIn("匯出 CSV", INDEX)
        self.assertNotIn("匯出 Excel", INDEX)
        self.assertNotIn("download=", INDEX)

    def test_visual_system_still_contains_no_gradients(self):
        self.assertNotIn("linear-gradient", INDEX)
        self.assertNotIn("radial-gradient", INDEX)

    def test_stage_cf_dist_only_copies_allowlisted_html_files(self):
        import tempfile
        from scripts.stage_cf_dist import ALLOWLIST, stage_cf_dist

        with tempfile.TemporaryDirectory() as tmp:
            dist = Path(tmp) / ".cf-dist"
            staged = stage_cf_dist(ROOT, dist)
            rel_files = sorted(str(p.relative_to(dist)) for p in dist.rglob("*") if p.is_file())
            self.assertEqual(len(staged), 4)
            self.assertEqual(rel_files, sorted(ALLOWLIST))


if __name__ == "__main__":
    unittest.main()
