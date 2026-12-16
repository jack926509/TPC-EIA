#!/usr/bin/env python3
"""將白名單內的 4 份最終 HTML 產物同步至 .cf-dist/，供 Cloudflare Workers Builds 自動部署。"""

from __future__ import annotations

from pathlib import Path
import shutil
import sys

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from validate_db import load_and_validate_db  # noqa: E402

ALLOWLIST = (
    "index.html",
    "hsingta/index.html",
    "hsingta2/index.html",
    "tunghsiao/index.html",
)


def stage_cf_dist(repo_root: Path = REPO_ROOT, dist_dir: Path | None = None) -> list[Path]:
    load_and_validate_db(repo_root / "data")
    target_dir = dist_dir if dist_dir is not None else (repo_root / ".cf-dist")
    if target_dir.exists():
        shutil.rmtree(target_dir)
    target_dir.mkdir(parents=True, exist_ok=True)

    staged: list[Path] = []
    for rel in ALLOWLIST:
        src = repo_root / rel
        if not src.is_file() or src.stat().st_size == 0:
            raise FileNotFoundError(f"缺少或為空的部署檔案：{src}")
        dst = target_dir / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        staged.append(dst)
        print(f"STAGED {rel} ({dst.stat().st_size} bytes)")
    return staged


def main() -> int:
    stage_cf_dist()
    print("Cloudflare Workers Builds 靜態資產準備完成（4 份白名單 HTML）。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
