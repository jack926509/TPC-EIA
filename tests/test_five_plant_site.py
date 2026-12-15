from html.parser import HTMLParser
from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]
INDEX = (ROOT / "index.html").read_text(encoding="utf-8")


class _SiteParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.attrs_by_id = {}

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        element_id = values.get("id")
        if element_id:
            self.attrs_by_id[element_id] = {"tag": tag, **values}


class FivePlantSiteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parser = _SiteParser()
        cls.parser.feed(INDEX)

    def test_all_five_tabs_are_bound_to_matching_panels(self):
        for slug in ("taichung", "hsiehho", "dalin", "hsingta", "tunghsiao"):
            with self.subTest(slug=slug):
                self.assertIn(f"ptab-{slug}", self.parser.attrs_by_id)
                self.assertIn(f"plant-{slug}", self.parser.attrs_by_id)
                tab = self.parser.attrs_by_id[f"ptab-{slug}"]
                panel = self.parser.attrs_by_id[f"plant-{slug}"]
                self.assertEqual(tab["role"], "tab")
                self.assertEqual(tab["onclick"], f"selectPlant('{slug}')")
                self.assertEqual(panel["role"], "tabpanel")
                self.assertEqual(panel["aria-labelledby"], f"ptab-{slug}")

    def test_route_and_brand_include_tunghsiao(self):
        self.assertIn("<title>台電環保與發電業務資料庫", INDEX)
        self.assertNotIn("台電五大電廠", INDEX)
        self.assertIn(
            "const PLANTS=['taichung','hsiehho','dalin','hsingta','hsingta2','tunghsiao'];",
            INDEX,
        )
        self.assertIn(
            "tunghsiao:['通霄電廠燃氣計畫 · 環說書摘要'",
            INDEX,
        )

    def test_tunghsiao_deploy_page_contains_traceable_sections(self):
        deploy_path = ROOT / "tunghsiao" / "index.html"
        self.assertTrue(deploy_path.is_file(), "缺少通霄獨立部署頁")
        page = deploy_path.read_text(encoding="utf-8")
        self.assertIn("通霄電廠第二期更新改建計畫", page)
        self.assertIn("環評承諾", page)
        self.assertIn("文件推估", page)
        self.assertIn("PDF 第", page)
        rows = re.findall(r"<tr>(.*?)</tr>", page, re.S)
        data_rows = [row for row in rows if "<td" in row]
        self.assertGreater(len(data_rows), 0)
        for row in data_rows:
            cells = re.findall(r"<td[^>]*>(.*?)</td>", row, re.S)
            self.assertIn("PDF 第", cells[-1])

    def test_mobile_tabs_use_single_row_horizontal_scroll(self):
        self.assertRegex(
            INDEX,
            re.compile(
                r"@media\(max-width:880px\).*?\.plant-tabs\{[^}]*display:flex;"
                r"[^}]*flex-wrap:nowrap;[^}]*overflow-x:auto",
                re.S,
            ),
        )

    def test_tunghsiao_tables_keep_their_own_mobile_scroll_surface(self):
        self.assertRegex(
            INDEX,
            re.compile(
                r"#plant-tunghsiao table\{[^}]*min-width:760px",
                re.S,
            ),
        )

    def test_hsingta_sources_link_to_the_verified_drive_pdfs(self):
        for file_id in (
            "1jj1Z5FZROa5dy8cpa4xWhvnxpnb8zwqP",
            "1Q_u32T8BSv8x5igjRVSPnbWcf182Z6PO",
            "1fKrq59JMTYWBx3AgrEKT2ijWfL25WXcV",
        ):
            with self.subTest(file_id=file_id):
                self.assertIn(
                    f'href="https://drive.google.com/file/d/{file_id}/view"',
                    INDEX,
                )

    def test_existing_routes_remain_bound_to_their_tabs(self):
        for slug in ("taichung", "hsiehho", "dalin", "hsingta"):
            with self.subTest(slug=slug):
                tab = self.parser.attrs_by_id[f"ptab-{slug}"]
                self.assertEqual(tab["onclick"], f"selectPlant('{slug}')")
                self.assertIn(f"id=\"plant-{slug}\"", INDEX)


if __name__ == "__main__":
    unittest.main()
