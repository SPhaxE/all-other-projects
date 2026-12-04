#!/usr/bin/env python3
"""生成 P02 · 视觉传达精选（定稿方案 A2 · 中轴纪念碑剧场，1920×1080，100% Figma 安全 SVG）。

空间与视觉体系：
- 前中后三景 + 严格 6:3:1：曜石黑剧场与 P01 形成连续暗调画廊双联收尾，
  后景居中压印超大暗钢灰 FUTURE 建筑巨字 + 左右对称退景《DUNE》与《ARRIVAL》垂幕海报
  → 中景正中 60% 聚光主舞台（封面+封底精装双书 + 四通道绿幕/粉页 VFX 4× 超清摊开跨页）
  → 前景左下高反差《GET OUT》电影横幅破框切入
  → 10% 亮柠檬黄 #E8F458 与电蓝 #7FB5FF 对称封面/封底负形结构引导线。
- 全部素材直接读取仓库 assets/，零括号、零 AI 味套话、零个人信息、全部 <text> 左对齐实测宽度。
"""
from __future__ import annotations

import base64
import html
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets" / "visual_communication"
OUT_FIGMA = ROOT / "out" / "variants"
OUT_IMG = ROOT / "out" / "img" / "V01_视觉传达精选"


def bake_theater_bg(dest: Path) -> Path:
    """烘焙 1920×1080 深影剧场中心聚光底图（顺滑柔光无噪点，与 P01 暗调一脉相承）。"""
    w, h = 1920, 1080
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    arr = np.zeros((h, w, 3), dtype=np.float32)
    arr[:, :] = np.array([10.0, 11.0, 15.0], dtype=np.float32)

    glows = [
        (960.0, 520.0, 680.0, 460.0, (24.0, 34.0, 60.0), 0.80),
        (960.0, 140.0, 480.0, 260.0, (22.0, 28.0, 46.0), 0.45),
    ]
    for gx, gy, rx, ry, col, strength in glows:
        d2 = ((xx - gx) / rx) ** 2 + ((yy - gy) / ry) ** 2
        g = np.exp(-np.clip(d2, 0.0, 5.5) * 1.15) * strength
        arr = arr * (1.0 - g[:, :, None]) + np.array(col, dtype=np.float32)[None, None, :] * g[:, :, None]

    Image.fromarray(np.clip(arr, 0, 255).round().astype(np.uint8), mode="RGB").save(dest, optimize=True)
    return dest


def bake_poster_plate(
    src: Path,
    dest: Path,
    tw: int,
    th: int,
    *,
    radius: int = 4,
    pad: int = 26,
    sh_dx: int = 0,
    sh_dy: int = 18,
    sh_blur: int = 26,
    sh_alpha: int = 175,
    border_rgba: tuple[int, int, int, int] = (255, 255, 255, 24),
    brightness: float = 1.0,
    scale: int = 2,
) -> tuple[Path, int, int]:
    im = Image.open(src).convert("RGBA")
    rw, rh = tw * scale, th * scale
    sr, dr = im.width / im.height, rw / rh
    if abs(sr - dr) > 0.012:
        if sr > dr:
            nw = int(round(im.height * dr))
            x0 = (im.width - nw) // 2
            im = im.crop((x0, 0, x0 + nw, im.height))
        else:
            nh = int(round(im.width / dr))
            y0 = (im.height - nh) // 2
            im = im.crop((0, y0, im.width, y0 + nh))
    im = im.resize((rw, rh), Image.Resampling.LANCZOS)
    if brightness != 1.0:
        im = ImageEnhance.Brightness(im).enhance(brightness)

    sp = pad * scale
    sr_px = radius * scale
    cw, ch = rw + sp * 2, rh + sp * 2
    canvas = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))

    sh = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle(
        [sp + sh_dx * scale, sp + sh_dy * scale, sp + rw + sh_dx * scale, sp + rh + sh_dy * scale],
        radius=sr_px,
        fill=(0, 0, 0, sh_alpha),
    )
    sh = sh.filter(ImageFilter.GaussianBlur(sh_blur * scale))
    canvas.alpha_composite(sh)

    mask = Image.new("L", (rw, rh), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, rw - 1, rh - 1], radius=sr_px, fill=255)
    im_r = Image.new("RGBA", (rw, rh), (0, 0, 0, 0))
    im_r.paste(im, (0, 0), mask)
    canvas.alpha_composite(im_r, (sp, sp))

    if border_rgba[3] > 0:
        bd = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        ImageDraw.Draw(bd).rounded_rectangle(
            [sp, sp, sp + rw - 1, sp + rh - 1],
            radius=sr_px,
            outline=border_rgba,
            width=max(1, scale // 2),
        )
        canvas.alpha_composite(bd)

    canvas.save(dest, optimize=True)
    return dest, tw + pad * 2, th + pad * 2


def bake_book_cutout(
    src: Path,
    dest: Path,
    tw: int,
    *,
    pad: int = 34,
    sh_dy: int = 24,
    sh_blur: int = 30,
    sh_alpha: int = 205,
    scale: int = 2,
) -> tuple[Path, int, int, int, int]:
    """为透明底精装双书与四通道 VFX 展开书烘焙真实剧场接触投影。"""
    im_orig = Image.open(src).convert("RGBA")
    th = int(round(tw * im_orig.height / im_orig.width))
    rw, rh = tw * scale, th * scale
    im = im_orig.resize((rw, rh), Image.Resampling.LANCZOS)

    sp = pad * scale
    cw, ch = rw + sp * 2, rh + sp * 2
    canvas = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))

    a_ch = im.split()[3]
    sh_layer = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    solid = Image.new("RGBA", (rw, rh), (0, 0, 0, 255))
    solid.putalpha(a_ch.point(lambda v: int(v * (sh_alpha / 255.0))))
    sh_layer.paste(solid, (sp, sp + sh_dy * scale))
    sh_layer = sh_layer.filter(ImageFilter.GaussianBlur(sh_blur * scale))
    canvas.alpha_composite(sh_layer)

    canvas.alpha_composite(im, (sp, sp))
    canvas.save(dest, optimize=True)
    return dest, tw + pad * 2, th + pad * 2, tw, th


def data_uri_png(path: Path) -> str:
    return "data:image/png;base64," + base64.b64encode(path.read_bytes()).decode("ascii")


def measure_widths(items: list[dict[str, object]]) -> dict[str, float]:
    js = json.dumps(items, ensure_ascii=False)
    probe = f"""<!doctype html><html><head><meta charset="utf-8"></head><body>
    <svg id="s" width="1920" height="200" xmlns="http://www.w3.org/2000/svg"></svg>
    <script>
    window._m = () => {{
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
      return res;
    }};
    </script></body></html>"""
    tmp = OUT_IMG / "_probe.html"
    tmp.parent.mkdir(parents=True, exist_ok=True)
    tmp.write_text(probe, encoding="utf-8")
    try:
        with sync_playwright() as p:
            b = p.chromium.launch()
            pg = b.new_page(viewport={"width": 1920, "height": 200})
            pg.goto(tmp.resolve().as_uri(), wait_until="networkidle")
            pg.evaluate("() => document.fonts.ready")
            res = pg.evaluate("() => window._m()")
            b.close()
            return res
    finally:
        if tmp.exists():
            tmp.unlink()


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


def callout_dot(x: float, y: float, color: str) -> list[str]:
    return [
        f'  <circle cx="{x:.1f}" cy="{y:.1f}" r="5.5" fill="#0A0B0F" stroke="{color}" stroke-width="1.6" />',
        f'  <circle cx="{x:.1f}" cy="{y:.1f}" r="2.2" fill="{color}" />',
    ]


def build_svg() -> Path:
    OUT_FIGMA.mkdir(parents=True, exist_ok=True)
    OUT_IMG.mkdir(parents=True, exist_ok=True)
    for f in OUT_IMG.glob("*.png"):
        f.unlink()

    bg_png = bake_theater_bg(OUT_IMG / "bg_theater_dark.png")

    # Recessed Flanking Poster Curtains (Left DUNE & Right ARRIVAL, slight atmospheric recession)
    du_png, du_cw, du_ch = bake_poster_plate(
        ASSETS / "poster_dune.png",
        OUT_IMG / "poster_dune.png",
        316,
        564,
        radius=4,
        pad=26,
        sh_dy=18,
        sh_blur=26,
        sh_alpha=170,
        border_rgba=(255, 255, 255, 22),
        brightness=0.80,
        scale=2,
    )
    ar_png, ar_cw, ar_ch = bake_poster_plate(
        ASSETS / "poster_arrival.png",
        OUT_IMG / "poster_arrival.png",
        336,
        502,
        radius=4,
        pad=26,
        sh_dy=18,
        sh_blur=26,
        sh_alpha=170,
        border_rgba=(255, 255, 255, 22),
        brightness=0.82,
        scale=2,
    )

    # Center 60% Spotlight Book System (2x Hi-Fi dual covers + 4-channel VFX 2191x1108 open spread!)
    bc_png, bc_cw, bc_ch, bc_w, bc_h = bake_book_cutout(
        ASSETS / "book_covers_rgba.png",
        OUT_IMG / "book_covers_dual.png",
        790,
        pad=34,
        sh_dy=22,
        sh_blur=28,
        sh_alpha=200,
        scale=2,
    )
    bs_png, bs_cw, bs_ch, bs_w, bs_h = bake_book_cutout(
        ASSETS / "book_spread_chroma_rgba.png",
        OUT_IMG / "book_spread_open.png",
        936,
        pad=34,
        sh_dy=26,
        sh_blur=32,
        sh_alpha=215,
        scale=2,
    )

    # Foreground High-Contrast Hero Poster GET OUT stepping forward at lower-left
    go_png, go_cw, go_ch = bake_poster_plate(
        ASSETS / "poster_getout.png",
        OUT_IMG / "poster_getout.png",
        488,
        274,
        radius=5,
        pad=32,
        sh_dx=10,
        sh_dy=22,
        sh_blur=30,
        sh_alpha=225,
        border_rgba=(255, 255, 255, 58),
        scale=2,
    )

    BC_X, BC_Y = 565, 134
    BS_X, BS_Y = 492, 514

    def bc_pt(u: float, v: float) -> tuple[float, float]:
        return BC_X + bc_w * u, BC_Y + bc_h * v

    pt_m = bc_pt(0.312, 0.195)
    pt_s = bc_pt(0.200, 0.565)
    pt_v = bc_pt(0.736, 0.295)
    pt_p = bc_pt(0.892, 0.700)

    ws = measure_widths([
        {"key": "hdr_en", "text": "VISUAL COMMUNICATION", "font": "Outfit", "size": 14, "weight": 600, "ls": 2.6},
        {"key": "hdr_r", "text": "视觉传达精选", "font": "Noto Sans SC", "size": 14, "weight": 600, "ls": 1.2},
        {"key": "bg_future", "text": "FUTURE", "font": "Barlow Condensed", "size": 360, "weight": 700, "ls": 18},
        {"key": "t_go", "text": "GET OUT · DUNE", "font": "Outfit", "size": 16, "weight": 700, "ls": 1.0},
        {"key": "t_bk", "text": "走向未来的视觉传达设计", "font": "Noto Sans SC", "size": 18, "weight": 700, "ls": 0.4},
    ])

    x_hdr_cn = 112.0 + ws["hdr_en"] + 20.0
    x_hdr_r = 1844.0 - ws["hdr_r"]
    x_bg_future = 960.0 - ws["bg_future"] / 2.0
    x_go_sub = 106.0 + ws["t_go"] + 16.0
    x_bk_sub = 794.0 + ws["t_bk"] + 16.0

    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" viewBox="0 0 1920 1080">',
        f'  <image x="0" y="0" width="1920" height="1080" href="{data_uri_png(bg_png)}" />',
        "",
        "  <!-- Background Monumental Centered Display Typography -->",
        text_el(x_bg_future, 470, "FUTURE", font="Barlow Condensed", size=360, weight=700, fill="#161B2A", ls=18),
        "",
        "  <!-- Unified Architectural Gallery Header (locked pixel-for-pixel with P01) -->",
        text_el(76, 52, "04", font="Outfit", size=14, weight=700, fill="#DF9E4F", ls=1.8),
        text_el(112, 52, "VISUAL COMMUNICATION", font="Outfit", size=14, weight=600, fill="#7E8594", ls=2.6),
        text_el(x_hdr_cn, 54, "视觉传达", font="Noto Sans SC", size=18, weight=600, fill="#F3F2EE", ls=1.4),
        text_el(x_hdr_r, 52, "视觉传达精选", font="Noto Sans SC", size=14, weight=600, fill="#8D94A1", ls=1.2),
        '  <rect x="76" y="66" width="1768" height="1" fill="#1E2230" />',
        "",
        "  <!-- Recessed Symmetrical Flanking Poster Curtains (Left DUNE & Right ARRIVAL) -->",
        f'  <image x="{76 - 26}" y="{134 - 26}" width="{du_cw}" height="{du_ch}" href="{data_uri_png(du_png)}" />',
        f'  <image x="{1508 - 26}" y="{156 - 26}" width="{ar_cw}" height="{ar_ch}" href="{data_uri_png(ar_png)}" />',
        "",
        "  <!-- CENTER 60% SPOTLIGHT BOOK SYSTEM (Dual Hardcovers + 4-Channel VFX Open Spread) -->",
        f'  <image x="{BC_X - 34}" y="{BC_Y - 34}" width="{bc_cw}" height="{bc_ch}" href="{data_uri_png(bc_png)}" />',
        f'  <image x="{BS_X - 34}" y="{BS_Y - 34}" width="{bs_cw}" height="{bs_ch}" href="{data_uri_png(bs_png)}" />',
        "",
        "  <!-- FOREGROUND: High-Contrast GET OUT Stepping Forward at Lower-Left -->",
        f'  <image x="{76 - 32}" y="{700 - 32}" width="{go_cw}" height="{go_ch}" href="{data_uri_png(go_png)}" />',
        "",
        "  <!-- 10% Symmetrical Luminous Callout Leader Lines Directly on Cover & Back Cover -->",
        f'  <polyline points="536,118 {pt_m[0]:.1f},118 {pt_m[0]:.1f},{pt_m[1]:.1f}" fill="none" stroke="#E8F458" stroke-width="1.3" stroke-opacity="0.92" />',
        *callout_dot(pt_m[0], pt_m[1], "#E8F458"),
        text_el(424, 122, "字内留空", font="Noto Sans SC", size=14, weight=600, fill="#E8F458"),
        text_el(424, 144, "衍生 8 组形象", font="Noto Sans SC", size=14, weight=400, fill="#B8BECA"),
        "",
        f'  <polyline points="536,{pt_s[1]:.1f} {pt_s[0]:.1f},{pt_s[1]:.1f}" fill="none" stroke="#7FB5FF" stroke-width="1.3" stroke-opacity="0.92" />',
        *callout_dot(pt_s[0], pt_s[1], "#7FB5FF"),
        text_el(424, pt_s[1] - 4, "视觉传达", font="Noto Sans SC", size=14, weight=600, fill="#7FB5FF"),
        text_el(424, pt_s[1] + 18, "四字外剪影", font="Noto Sans SC", size=14, weight=400, fill="#B8BECA"),
        "",
        f'  <polyline points="1384,118 {pt_v[0]:.1f},118 {pt_v[0]:.1f},{pt_v[1]:.1f}" fill="none" stroke="#7FB5FF" stroke-width="1.3" stroke-opacity="0.92" />',
        *callout_dot(pt_v[0], pt_v[1], "#7FB5FF"),
        text_el(1396, 122, "封底负形", font="Noto Sans SC", size=14, weight=600, fill="#7FB5FF"),
        text_el(1396, 144, "字间镂空", font="Noto Sans SC", size=14, weight=400, fill="#B8BECA"),
        "",
        f'  <polyline points="1384,{pt_p[1]:.1f} {pt_p[0]:.1f},{pt_p[1]:.1f}" fill="none" stroke="#E8F458" stroke-width="1.3" stroke-opacity="0.92" />',
        *callout_dot(pt_p[0], pt_p[1], "#E8F458"),
        text_el(1396, pt_p[1] - 4, "8 组剪影", font="Noto Sans SC", size=14, weight=600, fill="#E8F458"),
        text_el(1396, pt_p[1] + 18, "贯穿全书章节", font="Noto Sans SC", size=14, weight=400, fill="#B8BECA"),
        "",
        "  <!-- Clean Numbered Editorial Captions (01 / 02 / 03) -->",
        text_el(76, 1014, "01", font="Outfit", size=14, weight=700, fill="#DF9E4F", ls=1.2),
        text_el(106, 1014, "GET OUT · DUNE", font="Outfit", size=16, weight=700, fill="#F3F2EE", ls=1.0),
        text_el(x_go_sub, 1013, "电影与时尚概念海报", font="Noto Sans SC", size=14, weight=400, fill="#8D94A1"),
        "",
        text_el(764, 1014, "02", font="Outfit", size=14, weight=700, fill="#E8F458", ls=1.2),
        text_el(794, 1014, "走向未来的视觉传达设计", font="Noto Sans SC", size=18, weight=700, fill="#F3F2EE", ls=0.4),
        text_el(x_bk_sub, 1013, "书籍装帧与负形符号系统", font="Noto Sans SC", size=14, weight=400, fill="#8D94A1"),
        "",
        text_el(1508, 704, "03", font="Outfit", size=14, weight=700, fill="#DF9E4F", ls=1.2),
        text_el(1538, 704, "ARRIVAL", font="Outfit", size=16, weight=700, fill="#F3F2EE", ls=1.2),
        text_el(1508, 728, "七肢桶环形墨雾概念海报", font="Noto Sans SC", size=14, weight=400, fill="#8D94A1"),
        "</svg>",
        "",
    ]

    svg_path = OUT_FIGMA / "V01_视觉传达精选.svg"
    svg_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"已生成：{svg_path} ({svg_path.stat().st_size / (1024 * 1024):.2f} MB)")
    return svg_path


if __name__ == "__main__":
    build_svg()
