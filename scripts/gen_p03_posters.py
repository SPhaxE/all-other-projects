#!/usr/bin/env python3
"""生成 P03 · 视觉传达 · 概念海报展墙（1920×1080 Figma 安全 SVG + 预览图）。

极简展览策展风（95% 画面 + 5% 建筑感字体索引），零长段文字、零卡片框、100% Figma 安全。
"""
from __future__ import annotations

import base64
import html
import json
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets" / "visual_communication"
OUT_FIGMA = ROOT / "out" / "figma"
OUT_IMG = ROOT / "out" / "img" / "P03_视觉传达_概念海报"
OUT_PREVIEW = ROOT / "out" / "preview"
CHROME_BIN = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def bake_gallery_bg(dest: Path) -> Path:
    """深炭黑展厅墙底（中心偏上极微弱展厅顶光，无黑停点渐变发灰风险）。"""
    w, h = 1920, 1080
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    nx = (xx - 1060.0) / 960.0
    ny = (yy - 360.0) / 760.0
    glow = np.exp(-np.clip(nx * nx * 0.65 + ny * ny * 0.85, 0.0, 2.0) * 1.1)
    r = np.clip(13.0 + 11.0 * glow, 0, 255).astype(np.uint8)
    g = np.clip(14.0 + 12.0 * glow, 0, 255).astype(np.uint8)
    b = np.clip(17.0 + 13.0 * glow, 0, 255).astype(np.uint8)
    Image.fromarray(np.stack([r, g, b], axis=2)).save(dest, optimize=True)
    return dest


def bake_poster_plate(
    src: Path,
    dest: Path,
    target_w: int,
    target_h: int,
    radius: int = 4,
    pad: int = 28,
    shadow_alpha: int = 145,
    shadow_dy: int = 14,
    shadow_blur: int = 20,
    border_rgba: tuple[int, int, int, int] = (255, 255, 255, 28),
    scale: int = 2,
) -> tuple[Path, int, int]:
    im = Image.open(src).convert("RGBA")
    rw, rh = target_w * scale, target_h * scale
    src_ratio = im.width / im.height
    dst_ratio = rw / rh
    if abs(src_ratio - dst_ratio) > 0.015:
        if src_ratio > dst_ratio:
            nw = int(round(im.height * dst_ratio))
            x0 = (im.width - nw) // 2
            im = im.crop((x0, 0, x0 + nw, im.height))
        else:
            nh = int(round(im.width / dst_ratio))
            y0 = (im.height - nh) // 2
            im = im.crop((0, y0, im.width, y0 + nh))
    im = im.resize((rw, rh), Image.Resampling.LANCZOS)

    sp = pad * scale
    sr = radius * scale
    cw, ch = rw + sp * 2, rh + sp * 2
    canvas = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))

    sh = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle(
        [sp, sp + shadow_dy * scale, sp + rw, sp + rh + shadow_dy * scale],
        radius=sr,
        fill=(0, 0, 0, shadow_alpha),
    )
    sh = sh.filter(ImageFilter.GaussianBlur(shadow_blur * scale))
    canvas.alpha_composite(sh)

    mask = Image.new("L", (rw, rh), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, rw - 1, rh - 1], radius=sr, fill=255)
    im_r = Image.new("RGBA", (rw, rh), (0, 0, 0, 0))
    im_r.paste(im, (0, 0), mask)
    canvas.alpha_composite(im_r, (sp, sp))

    if border_rgba[3] > 0:
        bd = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        ImageDraw.Draw(bd).rounded_rectangle(
            [sp, sp, sp + rw - 1, sp + rh - 1], radius=sr, outline=border_rgba, width=scale
        )
        canvas.alpha_composite(bd)

    canvas.save(dest, optimize=True)
    return dest, target_w + pad * 2, target_h + pad * 2


def data_uri_png(path: Path) -> str:
    return "data:image/png;base64," + base64.b64encode(path.read_bytes()).decode("ascii")


def measure_widths(items: list[dict[str, object]]) -> dict[str, float]:
    js = json.dumps(items, ensure_ascii=False)
    probe = f"""<!doctype html><html><head><meta charset="utf-8"></head><body>
    <svg id="s" width="1920" height="200" xmlns="http://www.w3.org/2000/svg"></svg><pre id="o"></pre>
    <script>
    const items={js}, ns="http://www.w3.org/2000/svg", svg=document.getElementById("s"), res={{}};
    for (const it of items) {{
      const t=document.createElementNS(ns,"text");
      t.setAttribute("x","0"); t.setAttribute("y","120");
      t.setAttribute("font-family", it.font); t.setAttribute("font-size", String(it.size));
      t.setAttribute("font-weight", String(it.weight||400));
      if (it.ls) t.setAttribute("letter-spacing", String(it.ls));
      t.textContent=it.text; svg.appendChild(t);
      res[it.key]=Math.ceil(t.getComputedTextLength()*10)/10;
    }}
    document.getElementById("o").textContent="M:"+JSON.stringify(res);
    </script></body></html>"""
    tmp = ROOT / "assets" / "extracted" / "_m_p03p.html"
    tmp.parent.mkdir(parents=True, exist_ok=True)
    tmp.write_text(probe, encoding="utf-8")
    try:
        out = subprocess.check_output(
            [CHROME_BIN, "--headless=new", "--disable-gpu", "--dump-dom", tmp.resolve().as_uri()],
            stderr=subprocess.DEVNULL,
            text=True,
        )
        i = out.find("M:")
        if i != -1:
            return json.loads(out[i + 2 : out.find("</pre>", i)])
    finally:
        if tmp.exists():
            tmp.unlink()
    return {}


def text_el(
    x: float,
    y: float,
    content: str,
    *,
    font: str = "Noto Sans SC",
    size: int = 16,
    weight: int = 400,
    fill: str = "#F3F2EE",
    ls: float | None = None,
) -> str:
    attrs = [
        f'x="{x:.1f}"',
        f'y="{y:.1f}"',
        f'font-family="{font}"',
        f'font-size="{size}"',
        f'font-weight="{weight}"',
        f'fill="{fill}"',
    ]
    if ls is not None:
        attrs.append(f'letter-spacing="{ls}"')
    return f'  <text {" ".join(attrs)}>{html.escape(content)}</text>'


def build_svg() -> Path:
    OUT_FIGMA.mkdir(parents=True, exist_ok=True)
    OUT_IMG.mkdir(parents=True, exist_ok=True)
    OUT_PREVIEW.mkdir(parents=True, exist_ok=True)

    bg_png = bake_gallery_bg(OUT_IMG / "bg_dark_wall.png")
    PAD = 28

    go_png, go_w, go_h = bake_poster_plate(ASSETS / "poster_getout.png", OUT_IMG / "getout_plate.png", 784, 441, pad=PAD)
    du_png, du_w, du_h = bake_poster_plate(ASSETS / "poster_dune.png", OUT_IMG / "dune_plate.png", 456, 816, pad=PAD)
    ar_png, ar_w, ar_h = bake_poster_plate(ASSETS / "poster_arrival.png", OUT_IMG / "arrival_plate.png", 376, 560, pad=PAD)

    ws = measure_widths([
        {"key": "posters_word", "text": "POSTERS", "font": "Barlow Condensed", "size": 84, "weight": 700, "ls": 2.0},
        {"key": "r_top1", "text": "03 SELECTED WORKS", "font": "Outfit", "size": 14, "weight": 600, "ls": 2.2},
        {"key": "r_top2", "text": "电影与时尚概念海报", "font": "Noto Sans SC", "size": 14, "weight": 400, "ls": 0.6},
        {"key": "r_foot", "text": "01 / 02 · 视觉传达", "font": "Noto Sans SC", "size": 14, "weight": 400, "ls": 0.5},
        {"key": "t_go", "text": "GET OUT", "font": "Outfit", "size": 17, "weight": 700, "ls": 1.2},
        {"key": "t_du", "text": "DUNE", "font": "Outfit", "size": 17, "weight": 700, "ls": 1.4},
        {"key": "t_ar", "text": "ARRIVAL", "font": "Outfit", "size": 17, "weight": 700, "ls": 1.4},
    ])

    x_cn_title = 118.0 + ws.get("posters_word", 256.0) + 22.0
    x_r_top1 = 1800.0 - ws.get("r_top1", 170.0)
    x_r_top2 = 1800.0 - ws.get("r_top2", 140.0)
    x_r_foot = 1800.0 - ws.get("r_foot", 130.0)

    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" viewBox="0 0 1920 1080">',
        f'  <image x="0" y="0" width="1920" height="1080" href="{data_uri_png(bg_png)}" />',
        "",
        "  <!-- Architectural Exhibition Grid Rules -->",
        '  <rect x="920" y="68" width="1" height="908" fill="#1F222A" />',
        '  <rect x="1408" y="68" width="1" height="908" fill="#1F222A" />',
        '  <rect x="120" y="216" width="784" height="1" fill="#232730" />',
        '  <rect x="1424" y="216" width="376" height="1" fill="#232730" />',
        "",
        "  <!-- Sculptural Ghost Numeral Anchor (Bottom-Left) -->",
        text_el(110, 962, "04", font="Barlow Condensed", size=210, weight=700, fill="#181A21", ls=4.0),
        "",
        "  <!-- Top-Left Typographic Masthead -->",
        text_el(120, 84, "04 — A / VISUAL COMMUNICATION", font="Outfit", size=14, weight=600, fill="#7E8594", ls=2.6),
        text_el(118, 174, "POSTERS", font="Barlow Condensed", size=84, weight=700, fill="#F3F2EE", ls=2.0),
        text_el(x_cn_title, 172, "概念海报", font="Noto Sans SC", size=24, weight=600, fill="#DF9E4F", ls=2.0),
        "",
        "  <!-- Top-Right Micro Index -->",
        text_el(x_r_top1, 84, "03 SELECTED WORKS", font="Outfit", size=14, weight=600, fill="#7E8594", ls=2.2),
        text_el(x_r_top2, 112, "电影与时尚概念海报", font="Noto Sans SC", size=14, weight=400, fill="#6A717E", ls=0.6),
        "",
        "  <!-- 01 GET OUT (16:9 Cinema Hero) -->",
        f'  <image x="{120 - PAD}" y="{244 - PAD}" width="{go_w}" height="{go_h}" href="{data_uri_png(go_png)}" />',
        text_el(120, 726, "01", font="Outfit", size=15, weight=700, fill="#DF9E4F", ls=1.2),
        text_el(152, 726, "GET OUT", font="Outfit", size=17, weight=700, fill="#F3F2EE", ls=1.2),
        text_el(152 + ws.get("t_go", 84.0) + 14.0, 725, "逃出绝命镇 · 电影概念海报", font="Noto Sans SC", size=15, weight=400, fill="#8D94A1"),
        "",
        "  <!-- Minimal Colophon beside Ghost 04 -->",
        '  <rect x="372" y="886" width="38" height="2" fill="#DF9E4F" />',
        text_el(372, 918, "GRAPHIC METAPHOR · TYPOGRAPHY IN FRAME", font="Outfit", size=14, weight=500, fill="#7C8390", ls=1.8),
        text_el(372, 946, "图形隐喻 · 字体入画 · 个人平面视觉实验", font="Noto Sans SC", size=15, weight=400, fill="#A5ACB8"),
        "",
        "  <!-- 02 DUNE (9:16 Full-Height Monolith breaking top baseline) -->",
        f'  <image x="{936 - PAD}" y="{74 - PAD}" width="{du_w}" height="{du_h}" href="{data_uri_png(du_png)}" />',
        text_el(936, 946, "02", font="Outfit", size=15, weight=700, fill="#DF9E4F", ls=1.2),
        text_el(968, 946, "DUNE", font="Outfit", size=17, weight=700, fill="#F3F2EE", ls=1.4),
        text_el(968 + ws.get("t_du", 56.0) + 14.0, 945, "沙丘 · 科幻时尚概念海报", font="Noto Sans SC", size=15, weight=400, fill="#8D94A1"),
        "",
        "  <!-- 03 ARRIVAL (2:3 Offset Print) -->",
        f'  <image x="{1424 - PAD}" y="{244 - PAD}" width="{ar_w}" height="{ar_h}" href="{data_uri_png(ar_png)}" />',
        text_el(1424, 844, "03", font="Outfit", size=15, weight=700, fill="#DF9E4F", ls=1.2),
        text_el(1456, 844, "ARRIVAL", font="Outfit", size=17, weight=700, fill="#F3F2EE", ls=1.4),
        text_el(1456 + ws.get("t_ar", 84.0) + 14.0, 843, "降临 · 七肢桶墨迹海报", font="Noto Sans SC", size=15, weight=400, fill="#8D94A1"),
        "",
        "  <!-- Subtle Exhibition Footer -->",
        '  <rect x="120" y="998" width="1680" height="1" fill="#1D2027" />',
        text_el(120, 1030, "VISUAL COMMUNICATION · CONCEPT POSTER WALL", font="Outfit", size=14, weight=500, fill="#5F6572", ls=2.0),
        text_el(x_r_foot, 1030, "01 / 02 · 视觉传达", font="Noto Sans SC", size=14, weight=400, fill="#5F6572", ls=0.5),
        "</svg>",
        "",
    ]

    svg_path = OUT_FIGMA / "P03_视觉传达_概念海报.svg"
    svg_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"已生成：{svg_path} ({svg_path.stat().st_size / (1024*1024):.2f} MB)")
    return svg_path


def render_preview(svg_path: Path) -> Path:
    png_path = OUT_PREVIEW / f"{svg_path.stem}.png"
    html_tmp = OUT_PREVIEW / f".tmp_{svg_path.stem}.html"
    svg_txt = svg_path.read_text(encoding="utf-8")
    html_tmp.write_text(
        "<!doctype html><html><head><meta charset='utf-8'>"
        "<style>html,body{margin:0;padding:0;width:1920px;height:1080px;overflow:hidden;background:#0e0f12;}"
        "svg{display:block;width:1920px;height:1080px;}</style></head>"
        f"<body>{svg_txt}</body></html>",
        encoding="utf-8",
    )
    try:
        subprocess.run(
            [
                CHROME_BIN,
                "--headless=new",
                "--disable-gpu",
                "--hide-scrollbars",
                "--window-size=1920,1080",
                "--force-device-scale-factor=1",
                f"--screenshot={png_path.resolve()}",
                html_tmp.resolve().as_uri(),
            ],
            stderr=subprocess.DEVNULL,
            check=True,
        )
    finally:
        if html_tmp.exists():
            html_tmp.unlink()
    print(f"已渲染：{png_path}")
    return png_path


if __name__ == "__main__":
    p = build_svg()
    render_preview(p)
