from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import fitz

from scripts.audit_pdf_quality import analyze_pair, audit_quality


ROOT = Path(__file__).resolve().parents[1]
SOURCE_ROOT = ROOT.parent


def write_markdown(path: Path, extraction_method: str) -> None:
    path.write_text(
        "\n".join(
            (
                "# 測試環評文件｜第五章",
                f"- 擷取方式：{extraction_method}",
                "- OCR 語言：chi_tra+eng",
                "<!-- PDF_PAGE: 1 -->",
                "native text " * 12,
                "<!-- PDF_PAGE: 2 -->",
                "OCR resolved text " * 12,
            )
        ),
        encoding="utf-8",
    )


class PdfQualityAuditTests(unittest.TestCase):
    def test_cli_can_run_directly_from_the_project_root(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "audit_pdf_quality.py"), "--help"],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )

        self.assertEqual(result.returncode, 0, result.stderr)

    def test_analyze_pair_counts_native_and_ocr_candidate_pages(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)
            pdf_path = temp / "C05.pdf"
            document = fitz.open()
            document.new_page().insert_text((72, 72), "native text " * 12)
            document.new_page()
            document.save(pdf_path)
            document.close()
            markdown_path = temp / "chapter.md"
            write_markdown(markdown_path, "混合式")

            result = analyze_pair(pdf_path, markdown_path)

            self.assertTrue(result.ok, result.errors)
            self.assertEqual(result.pdf_pages, 2)
            self.assertEqual(result.native_pages, 1)
            self.assertEqual(result.ocr_candidate_pages, (2,))
            self.assertEqual(result.blank_native_pages, (2,))
            self.assertEqual(result.unresolved_markdown_pages, ())
            self.assertEqual(result.lowest_native_text_page, 2)
            self.assertEqual(result.lowest_native_text_characters, 0)

    def test_analyze_pair_rejects_method_that_hides_an_ocr_candidate(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)
            pdf_path = temp / "C07.pdf"
            document = fitz.open()
            document.new_page().insert_text((72, 72), "native text " * 12)
            document.new_page()
            document.save(pdf_path)
            document.close()
            markdown_path = temp / "chapter.md"
            write_markdown(markdown_path, "原生文字")

            result = analyze_pair(pdf_path, markdown_path)

            self.assertFalse(result.ok)
            self.assertIn("擷取方式與 OCR 候選頁不一致", result.errors)

    @unittest.skipUnless((SOURCE_ROOT / "台中燃氣計劃").is_dir(), "本機未提供環評來源工作區")
    def test_current_workspace_quality_audit_covers_all_15_pairs(self):
        report = audit_quality(SOURCE_ROOT)

        self.assertTrue(report.ok, report.errors)
        self.assertEqual(report.pair_count, 15)
        self.assertEqual(report.total_pages, 1146)


if __name__ == "__main__":
    unittest.main()
