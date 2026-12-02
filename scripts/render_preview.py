#!/usr/bin/env python3
"""使用 Playwright (Chromium) 批量渲染 out/figma/*.svg 为 1920×1080 预览 PNG，并生成总览拼图。

用法：
  python3 scripts/render_preview.py                              # 默认渲染 out/figma/*.svg → out/preview/
  python3 scripts/render_preview.py out/lofi out/preview_lofi    # 渲染指定输入目录到指定输出目录
"""
from __future__ import annotations

import math
import os
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_IN = ROOT / "out" / "figma"
DEFAULT_OUT = ROOT / "out" / "preview"


def make_contact_sheet(pngs: list[Path], dest: Path, cols: int = 3) -> None:
    try:
        from PIL import Image  # type: ignore
    except ImportError:
        print("未安装 Pillow，跳过总览拼图生成（pip install pillow 可开启）。")
        return
    if not pngs:
        return

    tw, th = 640, 360
    pad = 24
    use_cols = min(cols, len(pngs))
    rows = math.ceil(len(pngs) / use_cols)
    canvas = Image.new(
        "RGB",
        (use_cols * tw + (use_cols + 1) * pad, rows * th + (rows + 1) * pad),
        (24, 24, 26),
    )
    for i, p in enumerate(pngs):
        r, c = divmod(i, use_cols)
        with Image.open(p) as im:
            thumb = im.convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
        canvas.paste(thumb, (pad + c * (tw + pad), pad + r * (th + pad)))
    canvas.save(dest, "JPEG", quality=90)
    print(f"已生成总览图：{dest}")


def main() -> int:
    in_dir = Path(sys.argv[1]) if len(sys.argv) >= 2 else DEFAULT_IN
    out_dir = Path(sys.argv[2]) if len(sys.argv) >= 3 else DEFAULT_OUT

    svgs = sorted(in_dir.glob("*.svg")) if in_dir.is_dir() else ([in_dir] if in_dir.is_file() else [])
    if not svgs:
        print(f"未找到可渲染的 SVG：{in_dir}")
        return 0

    try:
        from playwright.sync_api import sync_playwright  # type: ignore
    except ImportError:
        print("请先安装 Playwright：pip install playwright && playwright install chromium")
        return 1

    out_dir.mkdir(parents=True, exist_ok=True)
    rendered: list[Path] = []

    launch_kwargs: dict[str, object] = {}
    custom_bin = os.environ.get("CHROMIUM_BIN")
    if custom_bin and Path(custom_bin).exists():
        launch_kwargs["executable_path"] = custom_bin

    with sync_playwright() as p:
        browser = p.chromium.launch(**launch_kwargs)
        page = browser.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=1)
        for svg_path in svgs:
            html_path = out_dir / f".tmp_{svg_path.stem}.html"
            svg_text = svg_path.read_text(encoding="utf-8")
            html_path.write_text(
                "<!doctype html><html><head><meta charset='utf-8'>"
                "<style>html,body{margin:0;padding:0;width:1920px;height:1080px;overflow:hidden;background:#fff;}"
                "svg{display:block;width:1920px;height:1080px;}</style></head>"
                f"<body>{svg_text}</body></html>",
                encoding="utf-8",
            )
            try:
                page.goto(html_path.resolve().as_uri(), wait_until="networkidle")
                page.evaluate("() => document.fonts.ready")
                png_path = out_dir / f"{svg_path.stem}.png"
                page.screenshot(path=str(png_path), full_page=False)
                rendered.append(png_path)
                print(f"已渲染：{png_path.name}")
            finally:
                if html_path.exists():
                    html_path.unlink()
        browser.close()

    make_contact_sheet(rendered, out_dir / "总览.jpg")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
