from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]
INDEX = (ROOT / "index.html").read_text(encoding="utf-8")
PLANTS = ("taichung", "hsiehho", "dalin", "hsingta", "hsingta2", "tunghsiao")


def panel_html(slug: str) -> str:
    match = re.search(
        rf'<section class="plant-panel" id="plant-{slug}".*?>(.*?)'
        rf'(?=<section class="plant-panel"|</section>\s*</main>)',
        INDEX,
        re.S,
    )
    if not match:
        raise AssertionError(f"找不到 {slug} 面板")
    return match.group(1)


class UnifiedUxUiTests(unittest.TestCase):
    def test_every_plant_has_one_shared_hero_and_four_stats(self):
        self.assertEqual(INDEX.count('class="plant-hero"'), 6)
        self.assertEqual(INDEX.count('class="hero-stat"'), 24)
        for slug in PLANTS:
            with self.subTest(slug=slug):
                panel = panel_html(slug)
                self.assertEqual(panel.count('class="plant-hero"'), 1)
                self.assertEqual(panel.count('class="hero-stat"'), 4)

    def test_shared_toolbar_and_component_contract(self):
        self.assertIn('class="site-toolbar"', INDEX)
        self.assertIn(".plant-hero{", INDEX)
        self.assertIn(".hero-stats{", INDEX)
        self.assertIn(".phase-panel>section,.plant-panel>section{", INDEX)
        for slug in PLANTS:
            with self.subTest(slug=slug):
                self.assertIn(f'body[data-theme="{slug}"]', INDEX)

    def test_visual_system_contains_no_gradients(self):
        self.assertNotIn("linear-gradient", INDEX)
        self.assertNotIn("radial-gradient", INDEX)

    def test_mobile_tabs_are_single_row_scroll_and_touch_safe(self):
        self.assertRegex(
            INDEX,
            re.compile(
                r"@media\(max-width:880px\).*?\.plant-tabs\{[^}]*display:flex;"
                r"[^}]*flex-wrap:nowrap;[^}]*overflow-x:auto",
                re.S,
            ),
        )
        self.assertRegex(INDEX, r"\.plant-tabs button\{[^}]*min-height:44px")
        self.assertIn("safe-area-inset-top", INDEX)

    def test_selected_mobile_plant_tab_is_kept_in_view(self):
        self.assertIn("function keepPlantTabVisible()", INDEX)
        self.assertIn(
            "scrollIntoView({behavior:'auto',block:'nearest',inline:'center'})",
            INDEX,
        )
        self.assertIn("window.addEventListener('resize',keepPlantTabVisible", INDEX)

    def test_mobile_drawer_has_an_accessible_close_path(self):
        self.assertIn('id="navClose"', INDEX)
        self.assertIn('aria-label="關閉章節導覽"', INDEX)
        self.assertIn("navClose.onclick=()=>setNavOpen(false)", INDEX)
        self.assertIn("if(e.key==='Escape'", INDEX)

    def test_verified_eia_values_remain_present(self):
        for value in ("1,935.2", "872.2", "2,501", "1,735", "1,061", "1,326"):
            with self.subTest(value=value):
                self.assertIn(value, INDEX)


if __name__ == "__main__":
    unittest.main()
