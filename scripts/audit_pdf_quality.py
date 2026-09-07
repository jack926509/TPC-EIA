#!/usr/bin/env python3
"""稽核五廠環評 PDF 的原生文字、OCR 候選頁與 Markdown 逐頁品質。"""

from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass
from datetime import date
import hashlib
import json
import os
from pathlib import Path
import re
from typing import Tuple

from pypdf import PdfReader

if __package__:
    from scripts.verify_eia_sources import SOURCE_PAIRS, metadata_value
else:
    from verify_eia_sources import SOURCE_PAIRS, metadata_value


@dataclass(frozen=True)
class QualityResult:
    plant: str
    chapter: str
    pdf_path: Path
    markdown_path: Path
    pdf_pages: int
    native_pages: int
    ocr_candidate_pages: Tuple[int, ...]
    blank_native_pages: Tuple[int, ...]
    unresolved_markdown_pages: Tuple[int, ...]
    lowest_native_text_page: int
    lowest_native_text_characters: int
    declared_extraction_method: str
    errors: Tuple[str, ...]
    reviewed_markdown_pages: Tuple[int, ...] = ()

    @property
    def ok(self) -> bool:
        return not self.errors

    @property
    def inferred_ocr_pages(self) -> int:
        return len(self.ocr_candidate_pages)


@dataclass(frozen=True)
class QualityAuditReport:
    results: Tuple[QualityResult, ...]

    @property
    def ok(self) -> bool:
        return all(result.ok for result in self.results)

    @property
    def pair_count(self) -> int:
        return len(self.results)

    @property
    def total_pages(self) -> int:
        return sum(result.pdf_pages for result in self.results)

    @property
    def total_native_pages(self) -> int:
        return sum(result.native_pages for result in self.results)

    @property
    def total_ocr_candidate_pages(self) -> int:
        return sum(result.inferred_ocr_pages for result in self.results)

    @property
    def errors(self) -> Tuple[str, ...]:
        return tuple(
            f"{result.plant} {result.chapter}: {error}"
            for result in self.results
            for error in result.errors
        )


def compact_character_count(text: str) -> int:
    return len(re.sub(r"\s+", "", text or ""))


def needs_ocr(text: str, minimum_characters: int = 50) -> bool:
    compact = re.sub(r"\s+", "", text or "")
    if len(compact) < minimum_characters:
        return True
    return compact.count("\ufffd") / len(compact) > 0.02


def markdown_pages(markdown: str) -> Tuple[Tuple[int, str], ...]:
    parts = re.split(r"<!-- PDF_PAGE: (\d+) -->", markdown)
    return tuple(
        (int(parts[index]), parts[index + 1].strip())
        for index in range(1, len(parts), 2)
    )


def expected_extraction_method(candidate_count: int, page_count: int) -> str:
    if candidate_count == 0:
        return "原生文字"
    if candidate_count == page_count:
        return "OCR"
    return "混合式"


def reviewed_pages(pdf_path: Path, markdown_path: Path, page_count: int) -> Tuple[int, ...]:
    """Accept explicit human reviews only for the exact PDF and Markdown bytes."""
    review_path = Path(str(markdown_path) + ".review.json")
    if not review_path.exists():
        return ()
    review = json.loads(review_path.read_text(encoding="utf-8"))
    if not isinstance(review, dict):
        raise ValueError("人工確認紀錄必須為 JSON 物件")
    for key, path in (("pdf_sha256", pdf_path), ("markdown_sha256", markdown_path)):
        if review.get(key) != hashlib.sha256(path.read_bytes()).hexdigest():
            raise ValueError(f"人工確認紀錄 {key} 不符，必須重新確認")
    if not isinstance(review.get("reviewed_by"), str) or not review["reviewed_by"].strip():
        raise ValueError("人工確認紀錄缺少確認人")
    reviewed_at = review.get("reviewed_at")
    if not isinstance(reviewed_at, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", reviewed_at):
        raise ValueError("人工確認日期必須為 YYYY-MM-DD")
    date.fromisoformat(reviewed_at)
    pages = review.get("pages")
    if not isinstance(pages, dict) or not pages:
        raise ValueError("人工確認紀錄缺少頁碼與原因")
    for number, reason in pages.items():
        if (not re.fullmatch(r"[1-9][0-9]*", number) or int(number) > page_count
                or not isinstance(reason, str) or not reason.strip()):
            raise ValueError("人工確認頁碼或原因無效")
    return tuple(sorted(int(number) for number in pages))


def analyze_pair(
    pdf_path: Path,
    markdown_path: Path,
    plant: str = "",
    chapter: str = "",
    minimum_characters: int = 50,
) -> QualityResult:
    errors = []
    if not pdf_path.is_file():
        errors.append("PDF 不存在")
    if not markdown_path.is_file():
        errors.append("Markdown 不存在")
    if errors:
        return QualityResult(
            plant, chapter, pdf_path, markdown_path, 0, 0, (), (), (), 0, 0, "", tuple(errors)
        )

    reader = PdfReader(str(pdf_path))
    native_texts = tuple(page.extract_text() or "" for page in reader.pages)
    page_count = len(native_texts)
    if page_count == 0:
        return QualityResult(
            plant, chapter, pdf_path, markdown_path, 0, 0, (), (), (), 0, 0, "",
            ("PDF 沒有頁面",),
        )
    native_counts = tuple(compact_character_count(text) for text in native_texts)
    candidate_pages = tuple(
        index
        for index, text in enumerate(native_texts, start=1)
        if needs_ocr(text, minimum_characters)
    )
    blank_pages = tuple(
        index for index, count in enumerate(native_counts, start=1) if count == 0
    )

    lowest_page = min(range(1, page_count + 1), key=lambda number: native_counts[number - 1])
    lowest_characters = native_counts[lowest_page - 1]

    markdown = markdown_path.read_text(encoding="utf-8")
    page_sections = markdown_pages(markdown)
    marker_numbers = tuple(number for number, _ in page_sections)
    if marker_numbers != tuple(range(1, page_count + 1)):
        errors.append("Markdown 頁碼標記與 PDF 頁數不一致")
    low_text_pages = tuple(
        number
        for number, text in page_sections
        if needs_ocr(text, minimum_characters)
    )
    accepted_pages = ()
    try:
        accepted_pages = reviewed_pages(pdf_path, markdown_path, page_count)
    except (OSError, ValueError, TypeError) as exc:
        errors.append(f"人工確認紀錄無效：{exc}")
    unresolved_pages = tuple(number for number in low_text_pages if number not in accepted_pages)
    if unresolved_pages:
        errors.append("Markdown 低文字量或異常頁尚未人工確認：" + page_list(unresolved_pages))

    declared_method = metadata_value(markdown, "擷取方式")
    expected_method = expected_extraction_method(len(candidate_pages), page_count)
    if declared_method != expected_method:
        errors.append("擷取方式與 OCR 候選頁不一致")
    if candidate_pages and metadata_value(markdown, "OCR 語言") != "chi_tra+eng":
        errors.append("OCR 候選頁存在但未記錄 chi_tra+eng")

    return QualityResult(
        plant=plant,
        chapter=chapter,
        pdf_path=pdf_path,
        markdown_path=markdown_path,
        pdf_pages=page_count,
        native_pages=page_count - len(candidate_pages),
        ocr_candidate_pages=candidate_pages,
        blank_native_pages=blank_pages,
        unresolved_markdown_pages=unresolved_pages,
        lowest_native_text_page=lowest_page,
        lowest_native_text_characters=lowest_characters,
        declared_extraction_method=declared_method,
        errors=tuple(errors),
        reviewed_markdown_pages=tuple(number for number in low_text_pages if number in accepted_pages),
    )


def audit_quality(source_root: Path, minimum_characters: int = 50) -> QualityAuditReport:
    return QualityAuditReport(
        tuple(
            analyze_pair(
                source_root / spec.pdf_relative,
                source_root / spec.markdown_relative,
                spec.plant,
                spec.chapter,
                minimum_characters,
            )
            for spec in SOURCE_PAIRS
        )
    )


def report_as_dict(report: QualityAuditReport) -> dict:
    return {
        "ok": report.ok,
        "pair_count": report.pair_count,
        "total_pages": report.total_pages,
        "total_native_pages": report.total_native_pages,
        "total_ocr_candidate_pages": report.total_ocr_candidate_pages,
        "errors": list(report.errors),
        "files": [
            {
                **asdict(result),
                "pdf_path": str(result.pdf_path),
                "markdown_path": str(result.markdown_path),
                "ocr_candidate_pages": list(result.ocr_candidate_pages),
                "blank_native_pages": list(result.blank_native_pages),
                "unresolved_markdown_pages": list(result.unresolved_markdown_pages),
                "errors": list(result.errors),
                "ok": result.ok,
            }
            for result in report.results
        ],
    }


def page_list(pages: Tuple[int, ...]) -> str:
    return "、".join(str(page) for page in pages) if pages else "無"


def main() -> int:
    default_root = Path(os.environ.get("TPC_EIA_DATA_DIR", Path(__file__).resolve().parents[1] / "source-data"))
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-root", type=Path, default=default_root)
    parser.add_argument("--minimum-characters", type=int, default=50)
    parser.add_argument("--json", action="store_true", help="輸出 JSON 品質報告")
    args = parser.parse_args()

    report = audit_quality(args.source_root.resolve(), args.minimum_characters)
    if args.json:
        print(json.dumps(report_as_dict(report), ensure_ascii=False, indent=2))
    else:
        for result in report.results:
            print(
                f"{'PASS' if result.ok else 'FAIL'} {result.plant} {result.chapter}: "
                f"{result.pdf_pages} 頁；原生 {result.native_pages}；"
                f"OCR 候選 {result.inferred_ocr_pages}（{page_list(result.ocr_candidate_pages)}）；"
                f"原生空白（{page_list(result.blank_native_pages)}）；"
                f"Markdown 異常（{page_list(result.unresolved_markdown_pages)}）；"
                f"最低文字量第 {result.lowest_native_text_page} 頁／"
                f"{result.lowest_native_text_characters} 字元"
            )
            for error in result.errors:
                print(f"  - {error}")
        print(
            f"總計：{report.pair_count} 組、{report.total_pages} 頁；"
            f"原生 {report.total_native_pages} 頁；"
            f"OCR 候選 {report.total_ocr_candidate_pages} 頁；"
            f"狀態：{'PASS' if report.ok else 'FAIL'}"
        )
    return 0 if report.ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
