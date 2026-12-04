#!/usr/bin/env python3
"""生成 P01 · 获奖产品精选（定稿方案 B1 · 黑金对角破框，1920×1080，100% Figma 安全 SVG）。

空间与视觉体系：
- 前中后三景 + 严格 6:3:1：全域曜石黑高定影棚（与主项目 Milo 首尾呼应），
  后景暗金属巨字 2026 与斜向聚光束 → 中景右下 60% 1340px 破框发光 3D BioNest Pillow（右缘精确裁齐 1920 防 Figma 溢出）
  → 前景透明手持 SLA 晶格切片叠压枕头左腰发光区 + 实拍婴儿睡姿片 + 左侧 30% 暗夜发光双国奖纵廊（错层叠加小浮窗）
  → 10% 红点正红 #E30613 徽标与极细结构激光引导线。
- 所有素材均直接读取仓库 assets/，换机器 100% 可复现；零括号、零 AI 味套话、零个人信息、全部 <text> 左对齐实测宽度。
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
ASSETS = ROOT / "assets"
OUT_FIGMA = ROOT / "out" / "archive"
OUT_IMG = ROOT / "out" / "img" / "P01_获奖产品精选_archive"


def bake_obsidian_bg(dest: Path) -> Path:
    """烘焙 1920×1080 曜石黑高定聚光影棚底图（顺滑柔光渐变，极低体积，无噪点脏斑）。"""
    w, h = 1920, 1080
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    arr = np.zeros((h, w, 3), dtype=np.float32)
    arr[:, :] = np.array([9.0, 10.0, 14.0], dtype=np.float32)

    glows = [
        (1360.0, 620.0, 720.0, 480.0, (42.0, 43.0, 52.0), 0.78),
        (1200.0, 180.0, 540.0, 320.0, (34.0, 32.0, 34.0), 0.42),
        (320.0, 520.0, 400.0, 520.0, (16.0, 22.0, 34.0), 0.48),
    ]
    for gx, gy, rx, ry, col, strength in glows:
        d2 = ((xx - gx) / rx) ** 2 + ((yy - gy) / ry) ** 2
        g = np.exp(-np.clip(d2, 0.0, 5.5) * 1.15) * strength
        arr = arr * (1.0 - g[:, :, None]) + np.array(col, dtype=np.float32)[None, None, :] * g[:, :, None]

    Image.fromarray(np.clip(arr, 0, 255).round().astype(np.uint8), mode="RGB").save(dest, optimize=True)
    return dest


def bake_plate(
    src: Path,
    dest: Path,
    tw: int,
    th: int,
    *,
    x_bias: float = 0.5,
    y_bias: float = 0.5,
    radius: int = 5,
    pad: int = 24,
    sh_dx: int = 0,
    sh_dy: int = 14,
    sh_blur: int = 22,
    sh_alpha: int = 185,
    border_rgba: tuple[int, int, int, int] = (255, 255, 255, 36),
    brightness: float = 1.0,
    scale: int = 2,
) -> tuple[Path, int, int]:
    """预烘焙暗棚发光展陈画板（圆角 + 柔和景深阴影 + 极细反光边线），输出 2× 高清 RGBA PNG。"""
    im = Image.open(src).convert("RGBA")
    rw, rh = tw * scale, th * scale
    sr, dr = im.width / im.height, rw / rh
    if abs(sr - dr) > 0.008:
        if sr > dr:
            nw = int(round(im.height * dr))
            x0 = max(0, min(im.width - nw, int(round((im.width - nw) * x_bias))))
            im = im.crop((x0, 0, x0 + nw, im.height))
        else:
            nh = int(round(im.width / dr))
            y0 = max(0, min(im.height - nh, int(round((im.height - nh) * y_bias))))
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


def bake_cutout_clipped(
    src: Path,
    dest: Path,
    place_x: int,
    place_y: int,
    tw: int,
    *,
    pad: int = 44,
    sh_dx: int = -10,
    sh_dy: int = 28,
    sh_blur: int = 34,
    sh_alpha: int = 220,
    add_ellipse: tuple[float, float, float, float, int] | None = None,
    clip_canvas: bool = True,
    scale: int = 2,
) -> tuple[Path, int, int, int, int, int, int]:
    """为透明实体（3D 枕头 / 手持 SLA 样片）烘焙深黑影棚投影，并在需要时精确裁齐 1920×1080 画布边界防 Figma 溢出。"""
    im_orig = Image.open(src).convert("RGBA")
    th = int(round(tw * im_orig.height / im_orig.width))
    rw, rh = tw * scale, th * scale
    im = im_orig.resize((rw, rh), Image.Resampling.LANCZOS)

    sp = pad * scale
    cw, ch = rw + sp * 2, rh + sp * 2
    canvas = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))

    if add_ellipse is not None:
        ex, ey, erx, ery, ea = add_ellipse
        es = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        cx, cy = sp + rw * ex, sp + rh * ey
        ImageDraw.Draw(es).ellipse([cx - rw * erx, cy - rh * ery, cx + rw * erx, cy + rh * ery], fill=(0, 0, 0, ea))
        es = es.filter(ImageFilter.GaussianBlur(28 * scale))
        canvas.alpha_composite(es)

    if sh_alpha > 0:
        a_ch = im.split()[3]
        sh_layer = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        solid = Image.new("RGBA", (rw, rh), (0, 0, 0, 255))
        solid.putalpha(a_ch.point(lambda v: int(v * (sh_alpha / 255.0))))
        sh_layer.paste(solid, (sp + sh_dx * scale, sp + sh_dy * scale))
        sh_layer = sh_layer.filter(ImageFilter.GaussianBlur(sh_blur * scale))
        canvas.alpha_composite(sh_layer)

    canvas.alpha_composite(im, (sp, sp))

    # Logical top-left & dimensions on 1920x1080 canvas
    lx0, ly0 = place_x - pad, place_y - pad
    lw, lh = tw + pad * 2, th + pad * 2

    if clip_canvas:
        cx0 = max(0, lx0)
        cy0 = max(0, ly0)
        cx1 = min(1920, lx0 + lw)
        cy1 = min(1080, ly0 + lh)
        crop_box = (
            (cx0 - lx0) * scale,
            (cy0 - ly0) * scale,
            (cx1 - lx0) * scale,
            (cy1 - ly0) * scale,
        )
        canvas = canvas.crop(crop_box)
        lx0, ly0, lw, lh = cx0, cy0, cx1 - cx0, cy1 - cy0

    canvas.save(dest, optimize=True)
    return dest, lx0, ly0, lw, lh, tw, th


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
    fill: str = "#F6F5F0",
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


def callout_dot(x: float, y: float, ring: str, core: str) -> list[str]:
    return [
        f'  <circle cx="{x:.1f}" cy="{y:.1f}" r="5.5" fill="#090A0E" stroke="{ring}" stroke-width="1.6" />',
        f'  <circle cx="{x:.1f}" cy="{y:.1f}" r="2.2" fill="{core}" />',
    ]


def build_svg() -> Path:
    OUT_FIGMA.mkdir(parents=True, exist_ok=True)
    OUT_IMG.mkdir(parents=True, exist_ok=True)
    # Clean any stale images from previous layout
    for f in OUT_IMG.glob("*.png"):
        f.unlink()

    bg_png = bake_obsidian_bg(OUT_IMG / "bg_obsidian_studio.png")

    # 60% Bleeding-Right Macro 3D Pillow (pre-cropped cleanly at x=1920 so ZERO overflow in Figma!)
    PIL_X, PIL_Y, PIL_TW = 744, 344, 1340
    pil_png, pil_lx, pil_ly, pil_lw, pil_lh, pil_w, pil_h = bake_cutout_clipped(
        ASSETS / "bionest_pillow" / "hero_pillow_dark_rgba.png",
        OUT_IMG / "bionest_pillow_macro.png",
        PIL_X,
        PIL_Y,
        PIL_TW,
        pad=44,
        sh_dx=-10,
        sh_dy=28,
        sh_blur=34,
        sh_alpha=225,
        add_ellipse=(0.48, 0.90, 0.44, 0.14, 195),
        clip_canvas=True,
        scale=1,  # Source pillow_dark_rgba is already 1774x888 -> 1340w is >1.3x native sharpness & keeps SVG < 9MB!
    )

    # Foreground translucent SLA prototype hand + baby real photo
    sla_png, sla_lx, sla_ly, sla_lw, sla_lh, _, _ = bake_cutout_clipped(
        ASSETS / "bionest_pillow" / "sla_prototype_hand.png",
        OUT_IMG / "bionest_sla_hand.png",
        1032,
        734,
        310,
        pad=28,
        sh_dx=-8,
        sh_dy=16,
        sh_blur=24,
        sh_alpha=200,
        clip_canvas=True,
        scale=2,
    )
    baby_png, baby_cw, baby_ch = bake_plate(
        ASSETS / "bionest_pillow" / "baby_sleeping_real.png",
        OUT_IMG / "bionest_baby.png",
        292,
        196,
        y_bias=0.40,
        radius=6,
        pad=26,
        sh_dy=16,
        sh_blur=24,
        sh_alpha=195,
        border_rgba=(255, 255, 255, 48),
        brightness=0.92,
        scale=2,
    )

    # Left 30% Luminous National Awards Column (02 BI-VOLADOR & 03 FogLeaf BioHub)
    bv_h_png, bv_hcw, bv_hch = bake_plate(
        ASSETS / "bi_volador" / "hero_bivolador_nb.png",
        OUT_IMG / "bivolador_hero.png",
        496,
        240,
        y_bias=0.58,
        radius=5,
        pad=22,
        sh_dy=14,
        sh_blur=22,
        sh_alpha=185,
        border_rgba=(255, 255, 255, 36),
        scale=2,
    )
    bv_t_png, bv_tcw, bv_tch = bake_plate(
        ASSETS / "bi_volador" / "scene_transition_nb.png",
        OUT_IMG / "bivolador_transition.png",
        162,
        116,
        radius=4,
        pad=20,
        sh_dy=12,
        sh_blur=18,
        sh_alpha=200,
        border_rgba=(255, 255, 255, 72),
        scale=2,
    )
    bv_i_png, bv_icw, bv_ich = bake_plate(
        ASSETS / "bi_volador" / "scene_interior_nb.png",
        OUT_IMG / "bivolador_interior.png",
        162,
        116,
        radius=4,
        pad=20,
        sh_dy=12,
        sh_blur=18,
        sh_alpha=200,
        border_rgba=(255, 255, 255, 72),
        scale=2,
    )
    fl_h_png, fl_hcw, fl_hch = bake_plate(
        ASSETS / "fogleaf_biohub" / "hero_fogleaf_nb.png",
        OUT_IMG / "fogleaf_hero.png",
        330,
        236,
        x_bias=0.84,
        radius=5,
        pad=22,
        sh_dy=14,
        sh_blur=22,
        sh_alpha=185,
        border_rgba=(255, 255, 255, 36),
        scale=2,
    )
    fl_c_png, fl_ccw, fl_cch = bake_plate(
        ASSETS / "fogleaf_biohub" / "scene_ground_cat_nb.png",
        OUT_IMG / "fogleaf_cat.png",
        224,
        198,
        x_bias=0.0,
        radius=5,
        pad=22,
        sh_dx=-8,
        sh_dy=14,
        sh_blur=22,
        sh_alpha=210,
        border_rgba=(255, 255, 255, 72),
        scale=2,
    )

    ws = measure_widths([
        {"key": "hdr_en", "text": "SELECTED HONORS", "font": "Outfit", "size": 14, "weight": 600, "ls": 2.6},
        {"key": "hdr_r", "text": "获奖产品精选", "font": "Noto Sans SC", "size": 14, "weight": 600, "ls": 1.2},
        {"key": "rd26", "text": "RED DOT WINNER 2026", "font": "Outfit", "size": 14, "weight": 700, "ls": 1.1},
    ])

    x_hdr_cn = 112.0 + ws["hdr_en"] + 20.0
    x_hdr_r = 1844.0 - ws["hdr_r"]
    rd_w = ws["rd26"] + 30.0

    p_cradle = (PIL_X + pil_w * 0.46, PIL_Y + pil_h * 0.36)
    p_wing = (PIL_X + pil_w * 0.72, PIL_Y + pil_h * 0.32)
    p_lat = (PIL_X + pil_w * 0.21, PIL_Y + pil_h * 0.56)

    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" viewBox="0 0 1920 1080">',
        f'  <image x="0" y="0" width="1920" height="1080" href="{data_uri_png(bg_png)}" />',
        "",
        "  <!-- Background Architectural Metallic Relief Numerals -->",
        text_el(1080, 412, "2026", font="Barlow Condensed", size=380, weight=700, fill="#171922", ls=10),
        "",
        "  <!-- Unified Architectural Gallery Header (locked pixel-for-pixel with P02) -->",
        text_el(76, 52, "04", font="Outfit", size=14, weight=700, fill="#E30613", ls=1.8),
        text_el(112, 52, "SELECTED HONORS", font="Outfit", size=14, weight=600, fill="#7E8594", ls=2.6),
        text_el(x_hdr_cn, 54, "获奖产品", font="Noto Sans SC", size=18, weight=600, fill="#F3F2EE", ls=1.4),
        text_el(x_hdr_r, 52, "获奖产品精选", font="Noto Sans SC", size=14, weight=600, fill="#8D94A1", ls=1.2),
        '  <rect x="76" y="66" width="1768" height="1" fill="#1E2230" />',
        '  <rect x="634" y="88" width="1" height="932" fill="#1F222D" />',
        "",
        "  <!-- LEFT 30% LUMINOUS NATIONAL AWARDS COLUMN -->",
        text_el(76, 114, "02", font="Outfit", size=14, weight=700, fill="#E30613", ls=1.4),
        text_el(108, 115, "BI-VOLADOR", font="Outfit", size=20, weight=700, fill="#F6F5F0", ls=0.8),
        text_el(76, 140, "2024 未来设计师 NCDA 全国二等奖 · 主要设计推进 · 建模渲染", font="Noto Sans SC", size=14, weight=400, fill="#7FB5FF"),
        f'  <image x="{76 - 22}" y="{158 - 22}" width="{bv_hcw}" height="{bv_hch}" href="{data_uri_png(bv_h_png)}" />',
        f'  <image x="{232 - 20}" y="{332 - 20}" width="{bv_tcw}" height="{bv_tch}" href="{data_uri_png(bv_t_png)}" />',
        f'  <image x="{410 - 20}" y="{332 - 20}" width="{bv_icw}" height="{bv_ich}" href="{data_uri_png(bv_i_png)}" />',
        text_el(76, 490, "空中吊轨经水陆过渡槽切换水翼滑行，消除轨船换乘断点", font="Noto Sans SC", size=16, weight=400, fill="#C9CDD6"),
        "",
        '  <rect x="76" y="524" width="496" height="1" fill="#232632" />',
        "",
        text_el(76, 570, "03", font="Outfit", size=14, weight=700, fill="#E30613", ls=1.4),
        text_el(108, 571, "FogLeaf BioHub", font="Outfit", size=20, weight=700, fill="#F6F5F0", ls=0.4),
        text_el(76, 596, "2024 全国大学生工业设计大赛三等奖 · 建模渲染", font="Noto Sans SC", size=14, weight=400, fill="#7AD4AA"),
        f'  <image x="{76 - 22}" y="{614 - 22}" width="{fl_hcw}" height="{fl_hch}" href="{data_uri_png(fl_h_png)}" />',
        f'  <image x="{348 - 22}" y="{732 - 22}" width="{fl_ccw}" height="{fl_cch}" href="{data_uri_png(fl_c_png)}" />',
        text_el(76, 976, "仿多肉逆蒸腾风力集雾，传感分时控水并回传微气候", font="Noto Sans SC", size=16, weight=400, fill="#C9CDD6"),
        "",
        "  <!-- RIGHT 60% RED DOT MONUMENTAL HERO & BLEEDING-RIGHT SCULPTURE -->",
        f'  <rect x="696" y="102" width="{rd_w:.1f}" height="32" rx="3" fill="#E30613" />',
        text_el(711, 123, "RED DOT WINNER 2026", font="Outfit", size=14, weight=700, fill="#FFFFFF", ls=1.1),
        text_el(696, 198, "BioNest Pillow", font="Outfit", size=54, weight=700, fill="#F6F5F0", ls=-0.6),
        text_el(696, 234, "3D 打印仿生婴幼儿枕 · 愉悦家纺产学研项目 · 两人组", font="Noto Sans SC", size=16, weight=400, fill="#A2A6B0"),
        "",
        f'  <image x="{pil_lx}" y="{pil_ly}" width="{pil_lw}" height="{pil_lh}" href="{data_uri_png(pil_png)}" />',
        "",
        "  <!-- FOREGROUND LASER STRUCTURE CALLOUTS & TACTILE REAL EVIDENCE -->",
        f'  <polyline points="1220,304 {p_cradle[0]:.1f},304 {p_cradle[0]:.1f},{p_cradle[1]:.1f}" fill="none" stroke="#F6F5F0" stroke-width="1.2" stroke-opacity="0.78" />',
        *callout_dot(p_cradle[0], p_cradle[1], "#F6F5F0", "#F6F5F0"),
        text_el(1220, 272, "头窝细密承托", font="Noto Sans SC", size=14, weight=600, fill="#F6F5F0"),
        text_el(1220, 294, "仰睡贴合 0.5–1 cm", font="Noto Sans SC", size=14, weight=400, fill="#9A9EA8"),
        "",
        f'  <polyline points="1584,304 {p_wing[0]:.1f},304 {p_wing[0]:.1f},{p_wing[1]:.1f}" fill="none" stroke="#F6F5F0" stroke-width="1.2" stroke-opacity="0.78" />',
        *callout_dot(p_wing[0], p_wing[1], "#F6F5F0", "#F6F5F0"),
        text_el(1584, 272, "两翼舒展包裹", font="Noto Sans SC", size=14, weight=600, fill="#F6F5F0"),
        text_el(1584, 294, "侧睡承托 2–3 cm", font="Noto Sans SC", size=14, weight=400, fill="#9A9EA8"),
        "",
        f'  <polyline points="696,466 {p_lat[0]:.1f},466 {p_lat[0]:.1f},{p_lat[1]:.1f}" fill="none" stroke="#FF3B47" stroke-width="1.4" stroke-opacity="0.95" />',
        *callout_dot(p_lat[0], p_lat[1], "#FF3B47", "#FF3B47"),
        text_el(696, 434, "角蛋白 3D 晶格", font="Noto Sans SC", size=14, weight=700, fill="#FF4B56"),
        text_el(696, 456, "整枕可机洗抑螨", font="Noto Sans SC", size=14, weight=400, fill="#A2A6B0"),
        "",
        f'  <image x="{696 - 26}" y="{804 - 26}" width="{baby_cw}" height="{baby_ch}" href="{data_uri_png(baby_png)}" />',
        f'  <image x="{sla_lx}" y="{sla_ly}" width="{sla_lw}" height="{sla_lh}" href="{data_uri_png(sla_png)}" />',
        text_el(696, 1024, "真实睡姿场景 · 1 岁以上婴幼儿", font="Noto Sans SC", size=14, weight=400, fill="#9A9EA8"),
        text_el(1370, 976, "光固化 SLA 晶格切片实拍", font="Noto Sans SC", size=14, weight=600, fill="#F3F2EE"),
        text_el(1370, 1000, "实体打样验证透气与回弹", font="Noto Sans SC", size=14, weight=400, fill="#9A9EA8"),
        "</svg>",
        "",
    ]

    svg_path = OUT_FIGMA / "P01_获奖产品精选.svg"
    svg_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"已生成：{svg_path} ({svg_path.stat().st_size / (1024 * 1024):.2f} MB)")
    return svg_path


if __name__ == "__main__":
    build_svg()
