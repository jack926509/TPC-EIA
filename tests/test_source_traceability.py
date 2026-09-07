from pathlib import Path
import hashlib
import os
import tempfile
import unittest

import fitz

from scripts.verify_eia_sources import audit_pair, audit_sources


ROOT = Path(__file__).resolve().parents[1]
SOURCE_ROOT = Path(os.environ.get("TPC_EIA_DATA_DIR", ROOT / "source-data"))


class SourceTraceabilityTests(unittest.TestCase):
    def test_audit_pair_accepts_matching_pdf_and_markdown(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)
            pdf_path = temp / "C05.pdf"
            document = fitz.open()
            document.new_page().insert_text((72, 72), "page one")
            document.new_page().insert_text((72, 72), "page two")
            document.save(pdf_path)
            document.close()

            digest = hashlib.sha256(pdf_path.read_bytes()).hexdigest()
            md_path = temp / "chapter.md"
            md_path.write_text(
                "\n".join(
                    (
                        "# 測試環評文件｜第五章",
                        "- 開發單位：測試單位",
                        "- 原始公開連結：https://example.com/source.pdf",
                        "- 原始 PDF 檔名：C05.pdf",
                        "- PDF 頁數：2",
                        f"- SHA-256：`{digest}`",
                        "- 擷取方式：原生文字",
                        "- 轉換日期（Asia/Taipei）：2026-09-01 12:00:00 +0800",
                        "<!-- PDF_PAGE: 1 -->",
                        "page one",
                        "<!-- PDF_PAGE: 2 -->",
                        "page two",
                    )
                ),
                encoding="utf-8",
            )

            result = audit_pair(pdf_path, md_path)

            self.assertTrue(result.ok)
            self.assertEqual(result.pdf_pages, 2)
            self.assertEqual(result.marker_count, 2)
            self.assertEqual(result.sha256, digest)

            original = md_path.read_text(encoding="utf-8")
            for replacement in ("0" * 64, "invalid", "", digest + "00"):
                with self.subTest(sha=replacement):
                    md_path.write_text(original.replace(digest, replacement) + "\n" + digest,
                                       encoding="utf-8")
                    result = audit_pair(pdf_path, md_path)
                    self.assertFalse(result.ok)
                    self.assertIn("Markdown 未記錄正確 SHA-256", result.errors)
            md_path.write_text(original + f"\n- SHA-256：{digest}", encoding="utf-8")
            self.assertFalse(audit_pair(pdf_path, md_path).ok, "重複 SHA 欄位應被拒絕")
            md_path.write_text(original.replace(f"`{digest}`", digest.upper()), encoding="utf-8")
            self.assertTrue(audit_pair(pdf_path, md_path).ok)

    def test_audit_pair_rejects_non_continuous_page_markers(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)
            pdf_path = temp / "C07.pdf"
            document = fitz.open()
            document.new_page()
            document.new_page()
            document.save(pdf_path)
            document.close()

            digest = hashlib.sha256(pdf_path.read_bytes()).hexdigest()
            md_path = temp / "chapter.md"
            md_path.write_text(
                "\n".join(
                    (
                        "# 測試環評文件｜第七章",
                        "- 開發單位：測試單位",
                        "- 原始公開連結：https://example.com/source.pdf",
                        "- 原始 PDF 檔名：C07.pdf",
                        "- PDF 頁數：2",
                        f"- SHA-256：`{digest}`",
                        "- 擷取方式：原生文字",
                        "- 轉換日期（Asia/Taipei）：2026-09-01 12:00:00 +0800",
                        "<!-- PDF_PAGE: 1 -->",
                        "<!-- PDF_PAGE: 3 -->",
                    )
                ),
                encoding="utf-8",
            )

            result = audit_pair(pdf_path, md_path)

            self.assertFalse(result.ok)
            self.assertIn("頁碼標記不連續", result.errors)

    def test_audit_pair_rejects_incorrect_declared_file_and_page_count(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)
            pdf_path = temp / "C08.pdf"
            document = fitz.open()
            document.new_page()
            document.save(pdf_path)
            document.close()

            digest = hashlib.sha256(pdf_path.read_bytes()).hexdigest()
            md_path = temp / "chapter.md"
            md_path.write_text(
                "\n".join(
                    (
                        "# 測試環評文件｜第八章",
                        "- 開發單位：測試單位",
                        "- 原始公開連結：https://example.com/source.pdf",
                        "- 原始 PDF 檔名：wrong.pdf",
                        "- PDF 頁數：3",
                        f"- SHA-256：`{digest}`",
                        "- 擷取方式：原生文字",
                        "- 轉換日期（Asia/Taipei）：2026-09-01 12:00:00 +0800",
                        "<!-- PDF_PAGE: 1 -->",
                    )
                ),
                encoding="utf-8",
            )

            result = audit_pair(pdf_path, md_path)

            self.assertFalse(result.ok)
            self.assertIn("Markdown 記錄的原始 PDF 檔名不一致", result.errors)
            self.assertIn("Markdown 記錄的 PDF 頁數不一致", result.errors)

    @unittest.skipUnless(SOURCE_ROOT.is_dir() or os.environ.get("TPC_EIA_REQUIRE_SOURCES") == "1",
                         "本機未提供環評來源工作區；正式驗收需 TPC_EIA_REQUIRE_SOURCES=1")
    def test_current_five_plant_workspace_has_15_traceable_pairs(self):
        report = audit_sources(SOURCE_ROOT)

        self.assertTrue(report.ok, report.errors)
        self.assertEqual(report.pair_count, 15)
        self.assertEqual(report.total_pages, 1146)


if __name__ == "__main__":
    unittest.main()
