#!/usr/bin/env python3
"""生成 P03 · 视觉传达精选（单页收束：3 张概念海报 + 书籍装帧双景与封面封底引导线）。

严格对齐作者 2026-12-02 反馈：
- 概念海报与书籍装帧合并为单页（全延展模块收束为 3 页）
- 书籍用 2 张高清晰度暗炭展台实拍（封面+封底同框 + 4x 锐利摊开内容跨页）同时呈现封面、封底与清晰内容页
- 不再单拎 8 组形象栏，改用极细建筑引导线直接在封面与封底上指明负形剪影与衍生形象
- 极简文字、零括号、零卡片框、100% Figma 安全 SVG
"""
from __future__ import annotations

import base64
import html
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets" / "visual_communication"
OUT_FIGMA = ROOT / "out" / "figma"
OUT_IMG = ROOT / "out" / "img" / "P03_视觉传达精选"
OUT_PREVIEW = ROOT / "out" / "preview"


def bake_gallery_bg(dest: Path) -> Path:
    """深炭黑展厅墙底（极克制中心展厅柔光，与两张实体书棚拍无缝融为一体）。"""
    w, h = 1920, 1080
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    nx = (xx - 1220.0) / 1080.0
    ny = (yy - 440.0) / 820.0
    glow = np.exp(-np.clip(nx * nx * 0.65 + ny * ny * 0.80, 0.0, 2.2) * 1.15)
    r = np.clip(13.0 + 9.0 * glow, 0, 255).astype(np.uint8)
    g = np.clip(14.0 + 10.0 * glow, 0, 255).astype(np.uint8)
    b = np.clip(17.0 + 11.0 * glow, 0, 255).astype(np.uint8)
    Image.fromarray(np.stack([r, g, b], axis=2)).save(dest, optimize=True)
    return dest


def bake_poster_plate(
    src: Path,
    dest: Path,
    target_w: int,
    target_h: int,
    radius: int = 4,
    pad: int = 24,
    shadow_alpha: int = 140,
    shadow_dy: int = 12,
    shadow_blur: int = 18,
    border_rgba: tuple[int, int, int, int] = (255, 255, 255, 26),
    scale: int = 2,
) -> tuple[Path, int, int]:
    """预烘焙海报阴影、圆角与极淡装裱边线为带透明通道的高清 PNG。"""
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


def bake_seamless_studio(
    src: Path,
    dest: Path,
    target_w: int,
    target_h: int,
    feather_x: float = 0.065,
    feather_y: float = 0.095,
    scale: int = 2,
) -> tuple[Path, int, int]:
    """将暗炭展台实体书棚拍边缘柔和羽化入透明 alpha，并平滑压平外围灰桌面反光，彻底零光晕无缝融入展厅墙底。"""
    im = Image.open(src).convert("RGB")
    rw, rh = target_w * scale, target_h * scale
    im = im.resize((rw, rh), Image.Resampling.LANCZOS)
    arr = np.array(im, dtype=np.float32)

    # Identify neutral dark studio desk pixels (low luminance < 58, low saturation < 16)
    # Exclude darker contact shadows (lum < 15) so real book shadows remain crisp and deep!
    lum = arr.mean(axis=2)
    sat = arr.max(axis=2) - arr.min(axis=2)
    is_desk_glare = (
        np.clip((62.0 - lum) / 14.0, 0.0, 1.0)
        * np.clip((lum - 14.0) / 10.0, 0.0, 1.0)
        * np.clip((18.0 - sat) / 8.0, 0.0, 1.0)
    )
    # Soften glare mask slightly so transition along book outer edge is silky smooth
    glare_soft = np.array(
        Image.fromarray((is_desk_glare * 255.0).astype(np.uint8)).filter(ImageFilter.GaussianBlur(4.0 * scale)),
        dtype=np.float32,
    ) / 255.0
    # Never alter pixels inside bright book pages or saturated blue covers
    glare_soft *= np.clip((66.0 - lum) / 12.0, 0.0, 1.0) * np.clip((20.0 - sat) / 8.0, 0.0, 1.0)

    # Pull neutral charcoal desk top-light gently down to match gallery wall (#111317 ~ RGB 17,18,22)
    target_bg = np.array([17.0, 18.0, 22.0], dtype=np.float32)
    arr = arr * (1.0 - 0.85 * glare_soft[:, :, None]) + target_bg * (0.85 * glare_soft[:, :, None])

    # Smoothstep alpha feather at outer perimeter
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    fx_px = max(rw * feather_x, 12.0)
    fy_px = max(rh * feather_y, 12.0)
    ax = np.clip(np.minimum(xx / fx_px, (rw - 1.0 - xx) / fx_px), 0.0, 1.0)
    ay = np.clip(np.minimum(yy / fy_px, (rh - 1.0 - yy) / fy_px), 0.0, 1.0)
    alpha = (ax * ax * (3.0 - 2.0 * ax)) * (ay * ay * (3.0 - 2.0 * ay))

    rgba = np.zeros((rh, rw, 4), dtype=np.uint8)
    rgba[:, :, :3] = np.clip(arr, 0, 255).astype(np.uint8)
    rgba[:, :, 3] = np.clip(alpha * 255.0, 0, 255).astype(np.uint8)
    Image.fromarray(rgba, mode="RGBA").save(dest, optimize=True)
    return dest, target_w, target_h


def data_uri_png(path: Path) -> str:
    return "data:image/png;base64," + base64.b64encode(path.read_bytes()).decode("ascii")


def measure_widths(items: list[dict[str, object]]) -> dict[str, float]:
    """用 Playwright Chromium 实测每段 SVG <text> 精确渲染宽度。"""
    js = json.dumps(items, ensure_ascii=False)
    probe = f"""<!doctype html><html><head><meta charset="utf-8"></head><body>
    <svg id="s" width="1920" height="200" xmlns="http://www.w3.org/2000/svg"></svg>
    <script>
    window._measure = () => {{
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
    tmp = OUT_IMG / "_measure_probe.html"
    tmp.parent.mkdir(parents=True, exist_ok=True)
    tmp.write_text(probe, encoding="utf-8")
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page(viewport={"width": 1920, "height": 200})
            page.goto(tmp.resolve().as_uri(), wait_until="networkidle")
            page.evaluate("() => document.fonts.ready")
            res = page.evaluate("() => window._measure()")
            browser.close()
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


def callout_dot(x: float, y: float, fill: str) -> list[str]:
    """在书封面上画一枚带暗环的精致圆点锚点，在深色/亮色图文上都清晰可读。"""
    return [
        f'  <circle cx="{x:.1f}" cy="{y:.1f}" r="5.5" fill="#0E0F12" fill-opacity="0.72" />',
        f'  <circle cx="{x:.1f}" cy="{y:.1f}" r="3.2" fill="{fill}" />',
    ]


def build_svg() -> Path:
    OUT_FIGMA.mkdir(parents=True, exist_ok=True)
    OUT_IMG.mkdir(parents=True, exist_ok=True)
    OUT_PREVIEW.mkdir(parents=True, exist_ok=True)

    bg_png = bake_gallery_bg(OUT_IMG / "bg_gallery_dark.png")
    PAD = 24

    # Left half: exact flush poster grid (x=96..708, W=612)
    go_png, go_w, go_h = bake_poster_plate(ASSETS / "poster_getout.png", OUT_IMG / "poster_getout.png", 612, 344, pad=PAD)
    du_png, du_w, du_h = bake_poster_plate(ASSETS / "poster_dune.png", OUT_IMG / "poster_dune.png", 264, 474, pad=PAD)
    ar_png, ar_w, ar_h = bake_poster_plate(ASSETS / "poster_arrival.png", OUT_IMG / "poster_arrival.png", 320, 474, pad=PAD)

    # Right half: seamless charcoal studio photography pair
    # Top: Front + Back hardcover pair (1752x880 -> 780x392, placed at x=924..1704, y=132..524)
    # Leaves clean ~130px annotation corridors on both left (794..924) and right (1704..1824)
    DUAL_X, DUAL_Y, DUAL_W, DUAL_H = 924, 134, 780, 392
    dual_png, dual_w, dual_h = bake_seamless_studio(
        ASSETS / "book_covers_dual_hq.png",
        OUT_IMG / "book_covers_dual.png",
        DUAL_W,
        DUAL_H,
        feather_x=0.055,
        feather_y=0.085,
    )

    # Bottom: 4x HQ open spread (1804x912 -> 868x438, placed at x=876..1744, y=542..980)
    SPR_X, SPR_Y, SPR_W, SPR_H = 876, 540, 868, 438
    spr_png, spr_w, spr_h = bake_seamless_studio(
        ASSETS / "book_spread_hq.png",
        OUT_IMG / "book_spread_open.png",
        SPR_W,
        SPR_H,
        feather_x=0.050,
        feather_y=0.075,
    )

    # Measure text widths for precise left-aligned coordinates (Figma safe)
    ws = measure_widths([
        {"key": "hdr_en", "text": "VISUAL COMMUNICATION", "font": "Outfit", "size": 14, "weight": 600, "ls": 2.6},
        {"key": "t_go", "text": "GET OUT", "font": "Outfit", "size": 16, "weight": 700, "ls": 1.2},
        {"key": "t_du", "text": "DUNE", "font": "Outfit", "size": 16, "weight": 700, "ls": 1.4},
        {"key": "t_ar", "text": "ARRIVAL", "font": "Outfit", "size": 16, "weight": 700, "ls": 1.4},
        {"key": "t_bk", "text": "走向未来的视觉传达设计", "font": "Noto Sans SC", "size": 16, "weight": 700, "ls": 0.4},
        {"key": "c_r1a", "text": "封底负形", "font": "Noto Sans SC", "size": 14, "weight": 600},
        {"key": "c_r1b", "text": "字间镂空", "font": "Noto Sans SC", "size": 14, "weight": 400},
        {"key": "c_r2a", "text": "8 组剪影", "font": "Noto Sans SC", "size": 14, "weight": 600},
        {"key": "c_r2b", "text": "贯穿全书章节", "font": "Noto Sans SC", "size": 14, "weight": 400},
    ])

    # Helper to convert source pixel (sx, sy) in book_covers_dual_hq.png (1752x880) to 1920x1080 canvas coords
    def dual_pt(sx: float, sy: float) -> tuple[float, float]:
        return (
            DUAL_X + sx * (DUAL_W / 1752.0),
            DUAL_Y + sy * (DUAL_H / 880.0),
        )

    # Exact calibrated anchor points from dual_hq_grid.png (1752x880):
    # 1) Front cover center-axis negative-space derived motifs (cheese/boot/whale at x=546, y=184)
    pt_motifs_top = dual_pt(552, 184)      # Cheese / boot / whale motif column top
    # 2) Front cover "视觉传达" outer blue silhouette (left wing of "传" at x=362, y=504)
    pt_front_sil = dual_pt(362, 504)       # Crisp blue outer silhouette stroke of 传
    # 3) Back cover "视觉传达" hollow negative space between 视 and 觉 (x=1278, y=268)
    pt_back_void = dual_pt(1278, 268)      # Deep-blue hollow negative void inside back silhouette
    # 4) Back cover lower-right pile of 8 cutout silhouette pieces (x=1538, y=612)
    pt_back_pile = dual_pt(1538, 612)      # Colorful stacked 8 cutout pieces

    x_hdr_cn = 132.0 + ws.get("hdr_en", 205.0) + 22.0
    x_bk_sub = 830.0 + ws.get("t_bk", 185.0) + 16.0

    # Right callout block x (left-aligned cleanly in right corridor, ending inside x=1824)
    x_rc = 1716.0

    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" viewBox="0 0 1920 1080">',
        f'  <image x="0" y="0" width="1920" height="1080" href="{data_uri_png(bg_png)}" />',
        "",
        "  <!-- Minimal Single-Line Gallery Header -->",
        text_el(96, 67, "04", font="Outfit", size=14, weight=700, fill="#DF9E4F", ls=1.6),
        text_el(132, 67, "VISUAL COMMUNICATION", font="Outfit", size=14, weight=600, fill="#7E8594", ls=2.6),
        text_el(x_hdr_cn, 69, "视觉传达", font="Noto Sans SC", size=20, weight=600, fill="#F3F2EE", ls=1.6),
        '  <rect x="96" y="88" width="1728" height="1" fill="#1E2129" />',
        "",
        "  <!-- Vertical Architectural Divider -->",
        '  <rect x="752" y="114" width="1" height="904" fill="#1F232C" />',
        "",
        "  <!-- Left Half: Flush 3-Poster Exhibition Matrix (x=96..708) -->",
        f'  <image x="{96 - PAD}" y="{116 - PAD}" width="{go_w}" height="{go_h}" href="{data_uri_png(go_png)}" />',
        text_el(96, 486, "01", font="Outfit", size=15, weight=700, fill="#DF9E4F", ls=1.2),
        text_el(126, 486, "GET OUT", font="Outfit", size=16, weight=700, fill="#F3F2EE", ls=1.2),
        text_el(126 + ws.get("t_go", 80.0) + 14.0, 485, "逃出绝命镇", font="Noto Sans SC", size=15, weight=400, fill="#8D94A1"),
        "",
        f'  <image x="{96 - PAD}" y="{514 - PAD}" width="{du_w}" height="{du_h}" href="{data_uri_png(du_png)}" />',
        text_el(96, 1014, "02", font="Outfit", size=15, weight=700, fill="#DF9E4F", ls=1.2),
        text_el(126, 1014, "DUNE", font="Outfit", size=16, weight=700, fill="#F3F2EE", ls=1.4),
        text_el(126 + ws.get("t_du", 54.0) + 14.0, 1013, "沙丘", font="Noto Sans SC", size=15, weight=400, fill="#8D94A1"),
        "",
        f'  <image x="{388 - PAD}" y="{514 - PAD}" width="{ar_w}" height="{ar_h}" href="{data_uri_png(ar_png)}" />',
        text_el(388, 1014, "03", font="Outfit", size=15, weight=700, fill="#DF9E4F", ls=1.2),
        text_el(418, 1014, "ARRIVAL", font="Outfit", size=16, weight=700, fill="#F3F2EE", ls=1.4),
        text_el(418 + ws.get("t_ar", 78.0) + 14.0, 1013, "降临", font="Noto Sans SC", size=15, weight=400, fill="#8D94A1"),
        "",
        "  <!-- Right Half: Book Design Studio Pair (Seamless on Dark Table) -->",
        f'  <image x="{DUAL_X}" y="{DUAL_Y}" width="{dual_w}" height="{dual_h}" href="{data_uri_png(dual_png)}" />',
        f'  <image x="{SPR_X}" y="{SPR_Y}" width="{spr_w}" height="{spr_h}" href="{data_uri_png(spr_png)}" />',
        "",
        "  <!-- Minimal Vector Callout Leader Lines Directly Pointing to Cover & Back Cover -->",
        # Callout L1 (Top-left -> Front cover center negative-space derived 8 motifs; travels cleanly above book top edge)
        f'  <polyline points="902,126 {pt_motifs_top[0]:.1f},126 {pt_motifs_top[0]:.1f},{pt_motifs_top[1]:.1f}" fill="none" stroke="#E8F458" stroke-width="1.2" stroke-opacity="0.88" />',
        *callout_dot(pt_motifs_top[0], pt_motifs_top[1], "#E8F458"),
        text_el(796, 130, "字内留空", font="Noto Sans SC", size=14, weight=600, fill="#E8F458", ls=0.4),
        text_el(796, 152, "衍生 8 组形象", font="Noto Sans SC", size=14, weight=400, fill="#B2B8C4"),
        "",
        # Callout L2 (Mid-left -> Front cover outer blue silhouette of 视觉传达)
        f'  <polyline points="902,{pt_front_sil[1]:.1f} {pt_front_sil[0]:.1f},{pt_front_sil[1]:.1f}" fill="none" stroke="#7FB5FF" stroke-width="1.2" stroke-opacity="0.88" />',
        *callout_dot(pt_front_sil[0], pt_front_sil[1], "#7FB5FF"),
        text_el(796, pt_front_sil[1] - 4, "视觉传达", font="Noto Sans SC", size=14, weight=600, fill="#7FB5FF", ls=0.4),
        text_el(796, pt_front_sil[1] + 18, "四字外剪影", font="Noto Sans SC", size=14, weight=400, fill="#B2B8C4"),
        "",
        # Callout R1 (Top-right -> Back cover hollow negative space between characters; enters from above-right)
        f'  <polyline points="1704,126 {pt_back_void[0]:.1f},126 {pt_back_void[0]:.1f},{pt_back_void[1]:.1f}" fill="none" stroke="#7FB5FF" stroke-width="1.2" stroke-opacity="0.88" />',
        *callout_dot(pt_back_void[0], pt_back_void[1], "#7FB5FF"),
        text_el(x_rc, 130, "封底负形", font="Noto Sans SC", size=14, weight=600, fill="#7FB5FF", ls=0.4),
        text_el(x_rc, 152, "字间镂空", font="Noto Sans SC", size=14, weight=400, fill="#B2B8C4"),
        "",
        # Callout R2 (Bottom-right -> Back cover stacked 8 cutout pieces)
        f'  <polyline points="1704,{pt_back_pile[1]:.1f} {pt_back_pile[0]:.1f},{pt_back_pile[1]:.1f}" fill="none" stroke="#E8F458" stroke-width="1.2" stroke-opacity="0.88" />',
        *callout_dot(pt_back_pile[0], pt_back_pile[1], "#E8F458"),
        text_el(x_rc, pt_back_pile[1] - 4, "8 组剪影", font="Noto Sans SC", size=14, weight=600, fill="#E8F458", ls=0.4),
        text_el(x_rc, pt_back_pile[1] + 18, "贯穿全书章节", font="Noto Sans SC", size=14, weight=400, fill="#B2B8C4"),
        "",
        "  <!-- Right Bottom Single-Line Book Caption (Baseline-Aligned with Left Row) -->",
        text_el(796, 1014, "04", font="Outfit", size=15, weight=700, fill="#DF9E4F", ls=1.2),
        text_el(830, 1014, "走向未来的视觉传达设计", font="Noto Sans SC", size=16, weight=700, fill="#F3F2EE", ls=0.4),
        text_el(x_bk_sub, 1013, "书籍装帧", font="Noto Sans SC", size=15, weight=400, fill="#8D94A1"),
        "</svg>",
        "",
    ]

    svg_path = OUT_FIGMA / "P03_视觉传达精选.svg"
    svg_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"已生成：{svg_path} ({svg_path.stat().st_size / (1024 * 1024):.2f} MB)")
    return svg_path


if __name__ == "__main__":
    build_svg()
