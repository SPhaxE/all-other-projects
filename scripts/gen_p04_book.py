#!/usr/bin/env python3
"""生成 P04 · 视觉传达 · 书籍装帧全景展陈（1920×1080 Figma 安全 SVG + 预览图）。

完整展示封面、封底、书脊、内外折页、实体腰封、目录跨页、章节页、正文版式与 8 组字内负形衍生形象；
延续 P03 极简展览策展风格（极少文案 + 建筑感字体索引 + 克莱因蓝/荧光黄点睛），100% Figma 安全。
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
OUT_IMG = ROOT / "out" / "img" / "P04_视觉传达_书籍装帧"
OUT_PREVIEW = ROOT / "out" / "preview"
CHROME_BIN = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def bake_book_bg(dest: Path) -> Path:
    """深炭黑展厅墙底（与 P03 同体系，极微弱冷调展厅顶光）。"""
    w, h = 1920, 1080
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    nx = (xx - 1100.0) / 1000.0
    ny = (yy - 360.0) / 760.0
    glow = np.exp(-np.clip(nx * nx * 0.65 + ny * ny * 0.85, 0.0, 2.0) * 1.1)
    r = np.clip(13.0 + 10.0 * glow, 0, 255).astype(np.uint8)
    g = np.clip(14.0 + 12.0 * glow, 0, 255).astype(np.uint8)
    b = np.clip(18.0 + 15.0 * glow, 0, 255).astype(np.uint8)
    Image.fromarray(np.stack([r, g, b], axis=2)).save(dest, optimize=True)
    return dest


def bake_plate(
    src: Path,
    dest: Path,
    target_w: int,
    target_h: int,
    radius: int = 6,
    pad: int = 24,
    shadow_alpha: int = 135,
    shadow_dy: int = 12,
    shadow_blur: int = 18,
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
    tmp = ROOT / "assets" / "extracted" / "_m_p04b.html"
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

    bg_png = bake_book_bg(OUT_IMG / "bg_book_wall.png")
    PAD = 24
    PAD_S = 14

    # 3D Studio Photography Trio (exact 4:3)
    p1_png, p1_w, p1_h = bake_plate(ASSETS / "book_3d_mockup.png", OUT_IMG / "book_01_cover_chapters.png", 640, 478, pad=PAD)
    p2_png, p2_w, p2_h = bake_plate(ASSETS / "book_3d_back_obi.png", OUT_IMG / "book_02_back_obi.png", 480, 358, pad=PAD)
    p3_png, p3_w, p3_h = bake_plate(ASSETS / "book_3d_toc.png", OUT_IMG / "book_03_toc_spread.png", 480, 358, pad=PAD)

    # Flat Architectural Unfold + Body + Chapter 1 (exact row width = 572 + 20 + 186 + 20 + 186 = 984)
    uf_png, uf_w, uf_h = bake_plate(
        ASSETS / "book_jacket_unfold.png", OUT_IMG / "book_04_jacket_unfold.png", 572, 270, radius=4, pad=PAD_S, shadow_alpha=110, shadow_dy=8, shadow_blur=12
    )
    bd_png, bd_w, bd_h = bake_plate(
        ASSETS / "book_body_flat.png", OUT_IMG / "book_05_body_flat.png", 186, 270, radius=4, pad=PAD_S, shadow_alpha=110, shadow_dy=8, shadow_blur=12
    )
    ch_png, ch_w, ch_h = bake_plate(
        ASSETS / "book_ch1_flat.png", OUT_IMG / "book_06_ch1_flat.png", 186, 270, radius=4, pad=PAD_S, shadow_alpha=110, shadow_dy=8, shadow_blur=12
    )

    motifs_dst = OUT_IMG / "book_motifs_strip.png"
    Image.open(ASSETS / "book_motifs_strip.png").convert("RGBA").save(motifs_dst, optimize=True)

    ws = measure_widths([
        {"key": "book_word", "text": "BOOK", "font": "Barlow Condensed", "size": 84, "weight": 700, "ls": 2.0},
        {"key": "t01", "text": "COVER & CHAPTERS", "font": "Outfit", "size": 16, "weight": 700, "ls": 1.0},
        {"key": "t02", "text": "BACK & OBI", "font": "Outfit", "size": 16, "weight": 700, "ls": 1.0},
        {"key": "t03", "text": "CONTENTS", "font": "Outfit", "size": 16, "weight": 700, "ls": 1.0},
        {"key": "t04", "text": "JACKET UNFOLD & PAGES", "font": "Outfit", "size": 15, "weight": 700, "ls": 1.0},
        {"key": "t05", "text": "NEGATIVE-SPACE MOTIFS", "font": "Outfit", "size": 14, "weight": 700, "ls": 1.2},
        {"key": "r_foot", "text": "02 / 02 · 视觉传达", "font": "Noto Sans SC", "size": 14, "weight": 400, "ls": 0.5},
    ])

    x_cn_book = 118.0 + ws.get("book_word", 190.0) + 22.0
    x_r_foot = 1800.0 - ws.get("r_foot", 130.0)

    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" viewBox="0 0 1920 1080">',
        f'  <image x="0" y="0" width="1920" height="1080" href="{data_uri_png(bg_png)}" />',
        "",
        "  <!-- Architectural Exhibition Grid Rules -->",
        '  <rect x="788" y="68" width="1" height="908" fill="#1F222A" />',
        '  <rect x="120" y="216" width="640" height="1" fill="#232730" />',
        "",
        "  <!-- Top-Left Typographic Masthead -->",
        text_el(120, 84, "04 — B / VISUAL COMMUNICATION", font="Outfit", size=14, weight=600, fill="#7E8594", ls=2.6),
        text_el(118, 174, "BOOK", font="Barlow Condensed", size=84, weight=700, fill="#F3F2EE", ls=2.0),
        text_el(x_cn_book, 172, "书籍装帧", font="Noto Sans SC", size=24, weight=600, fill="#E8F458", ls=2.0),
        "",
        "  <!-- 01 Left Hero: 3D Front Cover + Open Chapters 1 & 2 -->",
        f'  <image x="{120 - PAD}" y="{244 - PAD}" width="{p1_w}" height="{p1_h}" href="{data_uri_png(p1_png)}" />',
        text_el(120, 754, "01", font="Outfit", size=15, weight=700, fill="#E8F458", ls=1.2),
        text_el(150, 754, "COVER & CHAPTERS", font="Outfit", size=16, weight=700, fill="#F3F2EE", ls=1.0),
        text_el(150 + ws.get("t01", 162.0) + 14.0, 753, "精装封面 · 章节页 01 / 02", font="Noto Sans SC", size=14, weight=400, fill="#8D94A1"),
        "",
        "  <!-- Bottom-Left Minimal Concept Signature (Klein Blue + Acid Yellow Identity Bar) -->",
        '  <rect x="120" y="806" width="4" height="146" fill="#0052C9" />',
        '  <rect x="120" y="806" width="4" height="30" fill="#E8F458" />',
        text_el(144, 834, "走向未来的视觉传达设计", font="Noto Sans SC", size=22, weight=700, fill="#F3F2EE"),
        text_el(144, 872, "封面与封底以「视觉传达」四字外剪影构成负形空间，", font="Noto Sans SC", size=16, weight=400, fill="#B9C0CC"),
        text_el(144, 900, "留空抽象为 8 组物件形象，作为全局符号贯穿全书。", font="Noto Sans SC", size=16, weight=400, fill="#B9C0CC"),
        text_el(144, 946, "护封展开 · 实体腰封 · 目录跨页 · 章节页 · 正文版式", font="Noto Sans SC", size=14, weight=400, fill="#6F7785"),
        "",
        "  <!-- 02 & 03 Top-Right Twin 3D Studio Photography (Breaking Top Baseline) -->",
        f'  <image x="{816 - PAD}" y="{74 - PAD}" width="{p2_w}" height="{p2_h}" href="{data_uri_png(p2_png)}" />',
        text_el(816, 462, "02", font="Outfit", size=15, weight=700, fill="#E8F458", ls=1.2),
        text_el(846, 462, "BACK & OBI", font="Outfit", size=16, weight=700, fill="#F3F2EE", ls=1.0),
        text_el(846 + ws.get("t02", 96.0) + 14.0, 461, "封底负形剪影 · 实体环绕腰封", font="Noto Sans SC", size=14, weight=400, fill="#8D94A1"),
        "",
        f'  <image x="{1320 - PAD}" y="{74 - PAD}" width="{p3_w}" height="{p3_h}" href="{data_uri_png(p3_png)}" />',
        text_el(1320, 462, "03", font="Outfit", size=15, weight=700, fill="#E8F458", ls=1.2),
        text_el(1350, 462, "CONTENTS", font="Outfit", size=16, weight=700, fill="#F3F2EE", ls=1.0),
        text_el(1350 + ws.get("t03", 92.0) + 14.0, 461, "目录跨页 01 — 05 章", font="Noto Sans SC", size=14, weight=400, fill="#8D94A1"),
        "",
        "  <!-- 04 Middle-Right Full Wrap-Around Jacket Unfold + Body & Chapter Flat Spreads -->",
        f'  <image x="{816 - PAD_S}" y="{492 - PAD_S}" width="{uf_w}" height="{uf_h}" href="{data_uri_png(uf_png)}" />',
        f'  <image x="{1408 - PAD_S}" y="{492 - PAD_S}" width="{bd_w}" height="{bd_h}" href="{data_uri_png(bd_png)}" />',
        f'  <image x="{1614 - PAD_S}" y="{492 - PAD_S}" width="{ch_w}" height="{ch_h}" href="{data_uri_png(ch_png)}" />',
        text_el(816, 792, "04", font="Outfit", size=15, weight=700, fill="#E8F458", ls=1.2),
        text_el(846, 792, "JACKET UNFOLD & PAGES", font="Outfit", size=15, weight=700, fill="#F3F2EE", ls=1.0),
        text_el(846 + ws.get("t04", 202.0) + 14.0, 791, "护封全展开（折页·封底·书脊·封面）· 正文与章节版式", font="Noto Sans SC", size=14, weight=400, fill="#8D94A1"),
        "",
        "  <!-- 05 Bottom-Right Signature 8 Negative-Space Motifs Band -->",
        '  <rect x="816" y="822" width="984" height="134" rx="8" fill="#1E2431" stroke="#313B4F" stroke-width="1" />',
        '  <rect x="816" y="822" width="6" height="134" rx="3" fill="#0052C9" />',
        text_el(842, 850, "05", font="Outfit", size=14, weight=700, fill="#E8F458", ls=1.2),
        text_el(870, 850, "NEGATIVE-SPACE MOTIFS", font="Outfit", size=14, weight=700, fill="#F3F2EE", ls=1.2),
        text_el(870 + ws.get("t05", 198.0) + 14.0, 849, "「视觉传达」字内留空衍生 · 8 组全局复用形象", font="Noto Sans SC", size=14, weight=400, fill="#9BA4B5"),
        f'  <image x="844" y="864" width="928" height="84" href="{data_uri_png(motifs_dst)}" />',
        "",
        "  <!-- Subtle Exhibition Footer -->",
        '  <rect x="120" y="998" width="1680" height="1" fill="#1D2027" />',
        text_el(120, 1030, "VISUAL COMMUNICATION · EDITORIAL BOOK SYSTEM", font="Outfit", size=14, weight=500, fill="#5F6572", ls=2.0),
        text_el(x_r_foot, 1030, "02 / 02 · 视觉传达", font="Noto Sans SC", size=14, weight=400, fill="#5F6572", ls=0.5),
        "</svg>",
        "",
    ]

    svg_path = OUT_FIGMA / "P04_视觉传达_书籍装帧.svg"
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
