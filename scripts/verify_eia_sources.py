#!/usr/bin/env python3
"""驗證五廠環評 PDF 與逐頁 Markdown 的可追溯性。"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
import hashlib
import json
import os
from pathlib import Path
import re
from typing import Sequence, Tuple

import fitz


@dataclass(frozen=True)
class PairSpec:
    plant: str
    chapter: str
    pdf_relative: str
    markdown_relative: str


@dataclass(frozen=True)
class PairResult:
    plant: str
    chapter: str
    pdf_path: Path
    markdown_path: Path
    pdf_pages: int
    marker_count: int
    sha256: str
    source_url: str
    errors: Tuple[str, ...]

    @property
    def ok(self) -> bool:
        return not self.errors


@dataclass(frozen=True)
class AuditReport:
    results: Tuple[PairResult, ...]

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
    def errors(self) -> Tuple[str, ...]:
        return tuple(
            f"{result.plant} {result.chapter}: {error}"
            for result in self.results
            for error in result.errors
        )


SOURCE_PAIRS: Sequence[PairSpec] = (
    PairSpec("台中", "一期第五章", "台中燃氣計劃/台中一期_C05.pdf", "台中燃氣計劃/台中發電廠新建燃氣機組計畫_第5章.md"),
    PairSpec("台中", "一期第七章", "台中燃氣計劃/台中一期_C07.pdf", "台中燃氣計劃/台中發電廠新建燃氣機組計畫_第7章.md"),
    PairSpec("台中", "二期第五章", "台中燃氣計劃/台中二期_C05.pdf", "台中燃氣計劃/台中電廠第二期新建燃氣機組計畫_第5章.md"),
    PairSpec("台中", "二期第七章", "台中燃氣計劃/台中二期_C07.pdf", "台中燃氣計劃/台中電廠第二期新建燃氣機組計畫_第7章.md"),
    PairSpec("協和", "第五章", "協和/C05.pdf", "協和/協和發電廠更新改建計畫_第5章.md"),
    PairSpec("協和", "第七章", "協和/C07.pdf", "協和/協和發電廠更新改建計畫_第7章.md"),
    PairSpec("大林", "第五章", "大林/C05.pdf", "大林/大林發電廠燃氣機組更新改建計畫_第5章.md"),
    PairSpec("大林", "第七章", "大林/C07.pdf", "大林/大林發電廠燃氣機組更新改建計畫_第7章.md"),
    PairSpec("大林", "第八章", "大林/C08.pdf", "大林/大林發電廠燃氣機組更新改建計畫_第8章.md"),
    PairSpec("大林", "第十章", "大林/C10.pdf", "大林/大林發電廠燃氣機組更新改建計畫_第10章.md"),
    PairSpec("興達", "第五章", "興達/C05.pdf", "興達/興達電廠燃氣機組更新改建計畫_第5章.md"),
    PairSpec("興達", "第七章", "興達/C07.pdf", "興達/興達電廠燃氣機組更新改建計畫_第7章.md"),
    PairSpec("興達", "第八章", "興達/C08.pdf", "興達/興達電廠燃氣機組更新改建計畫_第8章.md"),
    PairSpec("通霄", "第五章", "通霄/C05.pdf", "通霄/通霄電廠第二期更新改建計畫_第5章.md"),
    PairSpec("通霄", "第七章", "通霄/C07.pdf", "通霄/通霄電廠第二期更新改建計畫_第7章.md"),
)


def metadata_value(markdown: str, label: str) -> str:
    match = re.search(rf"^- {re.escape(label)}：(.+)$", markdown, re.MULTILINE)
    return match.group(1).strip() if match else ""


def audit_pair(pdf_path: Path, markdown_path: Path, plant: str = "", chapter: str = "") -> PairResult:
    errors = []
    pdf_pages = 0
    marker_count = 0
    digest = ""
    source_url = ""

    if not pdf_path.is_file():
        errors.append("PDF 不存在")
    if not markdown_path.is_file():
        errors.append("Markdown 不存在")
    if errors:
        return PairResult(plant, chapter, pdf_path, markdown_path, 0, 0, "", "", tuple(errors))

    raw = pdf_path.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if not raw.startswith(b"%PDF-"):
        errors.append("PDF 檔頭無效")

    try:
        with fitz.open(pdf_path) as document:
            pdf_pages = document.page_count
    except Exception as exc:  # pragma: no cover - 只在檔案損壞時觸發
        errors.append(f"PDF 無法讀取：{exc}")

    try:
        markdown = markdown_path.read_text(encoding="utf-8")
    except UnicodeError as exc:  # pragma: no cover - 只在編碼損壞時觸發
        errors.append(f"Markdown 非有效 UTF-8：{exc}")
        markdown = ""

    markers = [int(value) for value in re.findall(r"<!-- PDF_PAGE: (\d+) -->", markdown)]
    marker_count = len(markers)
    if markers != list(range(1, pdf_pages + 1)):
        errors.append("頁碼標記不連續")
    if marker_count != pdf_pages:
        errors.append("頁碼標記數與 PDF 頁數不一致")
    declared_hashes = re.findall(r"^- SHA-256：([^\n]*)$", markdown, re.MULTILINE)
    declared_hash = declared_hashes[0].strip() if len(declared_hashes) == 1 else ""
    if re.fullmatch(r"`[0-9a-fA-F]{64}`", declared_hash):
        declared_hash = declared_hash[1:-1]
    if not re.fullmatch(r"[0-9a-fA-F]{64}", declared_hash) or declared_hash.lower() != digest:
        errors.append("Markdown 未記錄正確 SHA-256")

    if not re.search(r"^# \S.+$", markdown, re.MULTILINE):
        errors.append("Markdown 缺少正式文件標題")
    if not metadata_value(markdown, "開發單位"):
        errors.append("Markdown 缺少開發單位")

    source_url = metadata_value(markdown, "原始公開連結")
    if not source_url.startswith(("https://", "http://")) or "未提供" in source_url:
        errors.append("Markdown 缺少可開啟的原始公開連結")

    declared_filename = metadata_value(markdown, "原始 PDF 檔名")
    if declared_filename != pdf_path.name:
        errors.append("Markdown 記錄的原始 PDF 檔名不一致")

    declared_pages = metadata_value(markdown, "PDF 頁數")
    if declared_pages != str(pdf_pages):
        errors.append("Markdown 記錄的 PDF 頁數不一致")

    if not metadata_value(markdown, "擷取方式"):
        errors.append("Markdown 缺少擷取方式")
    converted_at = metadata_value(markdown, "轉換日期（Asia/Taipei）")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2} \+0800", converted_at):
        errors.append("Markdown 缺少有效的台北時間轉換日期")

    return PairResult(
        plant,
        chapter,
        pdf_path,
        markdown_path,
        pdf_pages,
        marker_count,
        digest,
        source_url,
        tuple(errors),
    )


def audit_sources(source_root: Path) -> AuditReport:
    results = tuple(
        audit_pair(
            source_root / spec.pdf_relative,
            source_root / spec.markdown_relative,
            spec.plant,
            spec.chapter,
        )
        for spec in SOURCE_PAIRS
    )
    return AuditReport(results)


def report_as_dict(report: AuditReport) -> dict:
    return {
        "ok": report.ok,
        "pair_count": report.pair_count,
        "total_pages": report.total_pages,
        "errors": list(report.errors),
        "files": [
            {
                "plant": result.plant,
                "chapter": result.chapter,
                "pdf": str(result.pdf_path),
                "markdown": str(result.markdown_path),
                "pdf_pages": result.pdf_pages,
                "marker_count": result.marker_count,
                "sha256": result.sha256,
                "source_url": result.source_url,
                "ok": result.ok,
                "errors": list(result.errors),
            }
            for result in report.results
        ],
    }


def main() -> int:
    default_root = Path(os.environ.get("TPC_EIA_DATA_DIR", Path(__file__).resolve().parents[1] / "source-data"))
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-root", type=Path, default=default_root)
    parser.add_argument("--json", action="store_true", help="輸出 JSON 驗證報告")
    args = parser.parse_args()

    report = audit_sources(args.source_root.resolve())
    if args.json:
        print(json.dumps(report_as_dict(report), ensure_ascii=False, indent=2))
    else:
        for result in report.results:
            status = "PASS" if result.ok else "FAIL"
            print(
                f"{status} {result.plant} {result.chapter}: "
                f"{result.pdf_pages} 頁 / {result.marker_count} 標記 / {result.sha256}"
            )
            for error in result.errors:
                print(f"  - {error}")
        print(
            f"總計：{report.pair_count} 組 PDF／Markdown，"
            f"{report.total_pages} 頁，狀態：{'PASS' if report.ok else 'FAIL'}"
        )
    return 0 if report.ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
