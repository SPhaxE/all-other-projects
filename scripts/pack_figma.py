#!/usr/bin/env python3
"""将 out/figma/ 下的 SVG 按规则打成扁平 zip 包（单包原始 ≤ 13.5 MB，只放 SVG，供直接拖入 Figma）。

用法：
  python3 scripts/pack_figma.py                       # 打包 out/figma/*.svg → out/zip/
  python3 scripts/pack_figma.py out/figma/P01_*.svg   # 只打包指定页面
"""
from __future__ import annotations

import sys
import zipfile
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_IN = ROOT / "out" / "figma"
OUT_ZIP_DIR = ROOT / "out" / "zip"
MAX_RAW_BYTES = int(13.5 * 1024 * 1024)


def main() -> int:
    if len(sys.argv) > 1:
        files = sorted(Path(a) for a in sys.argv[1:] if Path(a).is_file() and a.endswith(".svg"))
    else:
        files = sorted(DEFAULT_IN.glob("*.svg")) if DEFAULT_IN.exists() else []

    if not files:
        print("未找到可打包的 SVG（默认目录：out/figma/）。")
        return 0

    OUT_ZIP_DIR.mkdir(parents=True, exist_ok=True)
    for old_zip in OUT_ZIP_DIR.glob("all-other-projects-figma-SVG*.zip"):
        old_zip.unlink()

    batches: list[list[Path]] = []
    cur: list[Path] = []
    cur_size = 0
    for f in files:
        sz = f.stat().st_size
        if cur and cur_size + sz > MAX_RAW_BYTES:
            batches.append(cur)
            cur = [f]
            cur_size = sz
        else:
            cur.append(f)
            cur_size += sz
    if cur:
        batches.append(cur)

    total = len(batches)
    for idx, batch in enumerate(batches, 1):
        suffix = f"_{idx}of{total}" if total > 1 else ""
        zip_path = OUT_ZIP_DIR / f"all-other-projects-figma-SVG{suffix}.zip"
        with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            for f in batch:
                zf.write(f, arcname=f.name)
        print(
            f"已打包：{zip_path.relative_to(ROOT).as_posix()} "
            f"（{len(batch)} 页，压缩后 {zip_path.stat().st_size / (1024 * 1024):.2f} MB）"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
