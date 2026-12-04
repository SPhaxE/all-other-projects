#!/usr/bin/env python3
"""Generate the user-approved 3A + 4B restrained draft pages using ONLY pre-cartoon-IP
assets (real/3D/2.1 photography + original Figma vector BI-VOLADOR logo).

Outputs:
  - out/lofi/P01_BioNest_3A_draft.svg
  - out/lofi/P02_国奖双项目_4B_draft.svg
  - out/preview_lofi/P01_BioNest_3A_draft.png
  - out/preview_lofi/P02_国奖双项目_4B_draft.png
  - out/preview_lofi/3A_4B_总览.jpg

Next window can either refine this script directly into production 2x Figma-safe
generators (writing to out/figma/ + out/img/) or port its geometry & parameters into
scripts/gen_p01_bionest.py and scripts/gen_p02_national.py.
"""
from __future__ import annotations

import base64
import html
import io
import re
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter
from playwright.sync_api import sync_playwright

REPO = Path(__file__).resolve().parent.parent
ASSETS = REPO / "assets"
OUT_LOFI = REPO / "out" / "lofi"
OUT_PREV = REPO / "out" / "preview_lofi"
OUT_LOFI.mkdir(parents=True, exist_ok=True)
OUT_PREV.mkdir(parents=True, exist_ok=True)

BIV_PATHS = re.findall(
    r'<path\s+d="([^"]+)"\s+fill="([^"]+)"',
    (ASSETS / "bi_volador" / "logo_bivolador.svg").read_text(encoding="utf-8"),
)


def biv_logo(x: float, y: float, h: float, mode: str = "cinema") -> tuple[str, float]:
    scale = h / 219.0
    out = [f'  <g transform="translate({x:.1f},{y:.1f}) scale({scale:.5f})">']
    for d, fill in BIV_PATHS:
        fu = fill.upper()
        col = fill
        if mode == "dark":
            if fu == "#316FE7":
                col = "#4A8CFF"
            elif fu == "#B71919":
                col = "#E84540"
            elif fu == "#192065":
                col = "#F4F6FA"
        elif mode == "cinema":
            if fu == "#316FE7":
                col = "#68A8FF"
            elif fu == "#B71919":
                col = "#FF4D47"
            elif fu == "#192065":
                col = "#FFFFFF"
        out.append(f'    <path d="{d}" fill="{col}"/>')
    out.append("  </g>")
    return "\n".join(out), 572.0 * scale


def to_uri(im: Image.Image) -> str:
    buf = io.BytesIO()
    im.save(buf, format="PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def fit_crop(im: Image.Image, tw: int, th: int, x_bias: float = 0.5, y_bias: float = 0.5) -> Image.Image:
    sr, dr = im.width / im.height, tw / th
    if abs(sr - dr) > 0.005:
        if sr > dr:
            nw = int(round(im.height * dr))
            x0 = max(0, min(im.width - nw, int(round((im.width - nw) * x_bias))))
            im = im.crop((x0, 0, x0 + nw, im.height))
        else:
            nh = int(round(im.width / dr))
            y0 = max(0, min(im.height - nh, int(round((im.height - nh) * y_bias))))
            im = im.crop((0, y0, im.width, y0 + nh))
    return im.resize((tw, th), Image.Resampling.LANCZOS)


def img_photo(
    path: Path,
    tw: int,
    th: int,
    *,
    x_bias: float = 0.5,
    y_bias: float = 0.5,
    radius: int = 0,
    border: tuple[int, int, int, int] | None = None,
    brightness: float = 1.0,
) -> str:
    im = fit_crop(Image.open(path).convert("RGBA"), tw, th, x_bias, y_bias)
    if brightness != 1.0:
        im = ImageEnhance.Brightness(im).enhance(brightness)
    canvas = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    if radius > 0:
        m = Image.new("L", (tw, th), 0)
        ImageDraw.Draw(m).rounded_rectangle([0, 0, tw - 1, th - 1], radius=radius, fill=255)
        r_im = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
        r_im.paste(im, (0, 0), m)
        canvas.alpha_composite(r_im, (0, 0))
    else:
        canvas.alpha_composite(im, (0, 0))
    if border is not None:
        bd = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
        ImageDraw.Draw(bd).rounded_rectangle([0, 0, tw - 1, th - 1], radius=radius, outline=border, width=1)
        canvas.alpha_composite(bd)
    return to_uri(canvas)


def img_cutout(
    path: Path,
    tw: int,
    *,
    place_x: int,
    place_y: int,
    pad: int = 36,
    sh_dx: int = 0,
    sh_dy: int = 22,
    sh_blur: int = 24,
    sh_alpha: int = 165,
    sh_rgb: tuple[int, int, int] = (0, 0, 0),
    clip_canvas: bool = True,
) -> tuple[str, int, int, int, int]:
    im0 = Image.open(path).convert("RGBA")
    th = int(round(tw * im0.height / im0.width))
    im = im0.resize((tw, th), Image.Resampling.LANCZOS)
    cw, ch = tw + pad * 2, th + pad * 2
    canvas = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    if sh_alpha > 0:
        a = im.split()[3]
        sh = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        solid = Image.new("RGBA", (tw, th), (*sh_rgb, 255))
        solid.putalpha(a.point(lambda v: int(v * (sh_alpha / 255.0))))
        sh.paste(solid, (pad + sh_dx, pad + sh_dy))
        sh = sh.filter(ImageFilter.GaussianBlur(sh_blur))
        canvas.alpha_composite(sh)
    canvas.alpha_composite(im, (pad, pad))
    lx, ly, lw, lh = place_x - pad, place_y - pad, cw, ch
    if clip_canvas:
        cx0, cy0 = max(0, lx), max(0, ly)
        cx1, cy1 = min(1920, lx + lw), min(1080, ly + lh)
        canvas = canvas.crop((cx0 - lx, cy0 - ly, cx1 - lx, cy1 - ly))
        lx, ly, lw, lh = cx0, cy0, cx1 - cx0, cy1 - cy0
    return to_uri(canvas), lx, ly, lw, lh


def img_cinema_panel(
    path: Path,
    tw: int,
    th: int,
    *,
    x_bias: float = 0.5,
    y_bias: float = 0.5,
    top_fade: float = 0.55,
    bot_fade: float = 0.72,
    top_h: float = 0.36,
    bot_h: float = 0.44,
    tint: tuple[int, int, int] = (8, 11, 18),
    brightness: float = 0.92,
) -> str:
    im = fit_crop(Image.open(path).convert("RGB"), tw, th, x_bias, y_bias)
    if brightness != 1.0:
        im = ImageEnhance.Brightness(im).enhance(brightness)
    arr = np.array(im, dtype=np.float32)
    yy = np.linspace(0.0, 1.0, th, dtype=np.float32)[:, None]
    tf = np.clip((top_h - yy) / max(top_h, 0.01), 0.0, 1.0) ** 1.35 * top_fade
    bf = np.clip((yy - (1.0 - bot_h)) / max(bot_h, 0.01), 0.0, 1.0) ** 1.35 * bot_fade
    w = np.clip(tf + bf, 0.0, 0.95)[:, :, None]
    t_col = np.array(tint, dtype=np.float32)[None, None, :]
    arr = arr * (1.0 - w) + t_col * w
    return to_uri(Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode="RGB"))


def txt(
    x: float,
    y: float,
    s: str,
    size: int = 16,
    fill: str = "#EAEFF7",
    weight: int = 400,
    font: str = "Noto Sans SC",
    ls: float = 0.0,
    op: float = 1.0,
) -> str:
    ls_s = f' letter-spacing="{ls}"' if ls else ""
    op_s = f' fill-opacity="{op:.2f}"' if op < 1.0 else ""
    return f'  <text x="{x:.1f}" y="{y:.1f}" font-family="{font}" font-size="{size}" font-weight="{weight}" fill="{fill}"{ls_s}{op_s}>{html.escape(s)}</text>'


def callout_line(
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    x2: float,
    title: str,
    sub: str,
    line_c: str,
    title_c: str,
    sub_c: str,
    dot_bg: str,
) -> str:
    lx = min(x1, x2)
    return "\n".join([
        f'  <polyline points="{x0:.1f},{y0:.1f} {x1:.1f},{y1:.1f} {x2:.1f},{y1:.1f}" fill="none" stroke="{line_c}" stroke-width="1.2" stroke-opacity="0.88"/>',
        f'  <circle cx="{x0:.1f}" cy="{y0:.1f}" r="6.5" fill="{dot_bg}" fill-opacity="0.85"/>',
        f'  <circle cx="{x0:.1f}" cy="{y0:.1f}" r="4.5" fill="{dot_bg}" stroke="{line_c}" stroke-width="1.6"/>',
        f'  <circle cx="{x0:.1f}" cy="{y0:.1f}" r="2.0" fill="{line_c}"/>',
        txt(lx, y1 - 24, title, 15, title_c, 700),
        txt(lx, y1 - 5, sub, 14, sub_c, 400),
    ])


def wrap(body: str, bg: str) -> str:
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" viewBox="0 0 1920 1080">\n  <rect width="1920" height="1080" fill="{bg}"/>\n{body}\n</svg>'


def build_3A() -> str:
    """Scheme 3A: Architectural split-tone gallery (upper warm stone #F5F4F0 x lower dark graphite #14171F)."""
    pil_u, px, py, pw, ph = img_cutout(
        ASSETS / "bionest_pillow/hero_pillow_dark_rgba.png", 1060,
        place_x=845, place_y=238, pad=36, sh_dx=-10, sh_dy=24, sh_blur=26, sh_alpha=78, sh_rgb=(20, 24, 34),
    )
    sla_u, sx, sy, sw, sh = img_cutout(
        ASSETS / "bionest_pillow/sla_prototype_hand.png", 295,
        place_x=1525, place_y=642, pad=22, sh_dx=-6, sh_dy=18, sh_blur=20, sh_alpha=185,
    )
    p_pr = img_photo(ASSETS / "bionest_pillow/3d_printer_process.png", 315, 220, radius=4, border=(255, 255, 255, 28))
    p_ws = img_photo(ASSETS / "bionest_pillow/scene_wash.png", 315, 220, radius=4, border=(255, 255, 255, 28))
    p_bn = img_photo(ASSETS / "bionest_pillow/scene_bounce.png", 315, 220, radius=4, border=(255, 255, 255, 28))
    p_bb = img_photo(ASSETS / "bionest_pillow/baby_sleeping_real.png", 315, 220, radius=4, y_bias=0.38, border=(255, 255, 255, 28))

    body = [
        '  <rect x="0" y="692" width="1920" height="388" fill="#14171F"/>',
        '  <line x1="0" y1="692" x2="1920" y2="692" stroke="#16181D" stroke-opacity="0.16" stroke-width="1"/>',
        txt(86, 610, "BIONEST", 210, "#ECEAE2", 800, "Barlow Condensed", 6.0),
        f'  <image href="{pil_u}" x="{px}" y="{py}" width="{pw}" height="{ph}"/>',
        callout_line(1255, 392, 1175, 178, 985, "头窝细密承托", "仰睡贴合 0.5–1 cm", "#2C3038", "#16181D", "#626873", "#F5F4F0"),
        callout_line(1660, 410, 1720, 178, 1575, "两翼舒展包裹", "侧睡承托 2–3 cm", "#2C3038", "#16181D", "#626873", "#F5F4F0"),
        callout_line(1065, 538, 945, 594, 765, "角蛋白 3D 晶格", "仿寿带鸟四瓣地衣", "#E30613", "#C90511", "#626873", "#F5F4F0"),
        # Upper-left restrained title & logic
        '  <rect x="88" y="120" width="194" height="28" rx="2" fill="#E30613"/>',
        txt(101, 139, "RED DOT WINNER 2026", 13, "#FFFFFF", 700, "Outfit", 1.2),
        txt(88, 222, "BioNest Pillow", 64, "#16181D", 800, "Outfit", -1.2),
        txt(88, 264, "3D 打印仿生婴幼儿枕 · 愉悦家纺产学研 · 两人组", 18, "#5A606B", 500),
        txt(88, 336, "01 痛点 · 1 岁以上婴幼儿枕偏软易塌易惊醒，内芯不可水洗易积汗滋螨", 16, "#262A32", 500),
        txt(88, 376, "02 仿生 · 寿带鸟地衣羽毛巢结构转译为四瓣模块化弹性晶格", 16, "#262A32", 500),
        txt(88, 416, "03 材料 · 羽毛源角蛋白生物基一体 3D 打印，已完成 SLA 打样实测", 16, "#262A32", 500),
        # Lower dark graphite proof band
        txt(88, 730, "PHYSICAL PROOF · 工艺与实景验证", 13, "#8E98AB", 600, "Outfit", 2.0),
        f'  <image href="{p_pr}" x="88" y="756" width="315" height="220"/>',
        f'  <image href="{p_ws}" x="430" y="756" width="315" height="220"/>',
        f'  <image href="{p_bn}" x="772" y="756" width="315" height="220"/>',
        f'  <image href="{p_bb}" x="1114" y="756" width="315" height="220"/>',
        f'  <image href="{sla_u}" x="{sx}" y="{sy}" width="{sw}" height="{sh}"/>',
        txt(88, 1004, "一体化 3D 打印成型", 14, "#DDE3EE", 500),
        txt(430, 1004, "整枕穿透水洗抑螨", 14, "#DDE3EE", 500),
        txt(772, 1004, "柔和动态回弹包裹", 14, "#DDE3EE", 500),
        txt(1114, 1004, "1 岁以上婴幼儿睡姿", 14, "#DDE3EE", 500),
        txt(1555, 1004, "光固化 SLA 切片实拍", 14, "#8BC6A8", 600),
        # Topbar
        '  <line x1="88" y1="76" x2="1832" y2="76" stroke="#1A1D24" stroke-opacity="0.14" stroke-width="1"/>',
        txt(88, 52, "04", 15, "#E30613", 700, "Outfit", 1.2),
        txt(120, 52, "SELECTED HONORS", 14, "#6A707B", 600, "Outfit", 2.0),
        txt(292, 52, "BioNest Pillow", 14, "#16181D", 500),
        '  <rect x="752" y="31" width="416" height="30" rx="15" fill="#16181D" fill-opacity="0.06"/>',
        txt(782, 51, "方案 3A · 冷暖双幕切分 · 上白下深跨界", 13, "#2C3038", 500, "Noto Sans SC", 0.4),
        txt(1716, 52, "SCHEME 3 · 01 / 02", 14, "#6A707B", 500, "Outfit", 1.2),
    ]
    return wrap("\n".join(body), "#F5F4F0")


def build_4B() -> str:
    """Scheme 4B: Full-bleed dual editorial cinema posters separated by a 10px obsidian seam."""
    left_cin = img_cinema_panel(
        ASSETS / "bi_volador/hero_bivolador_nb.png", 1147, 1080, x_bias=0.52, y_bias=0.52,
        top_fade=0.88, bot_fade=0.93, top_h=0.42, bot_h=0.44, tint=(7, 11, 20), brightness=0.90,
    )
    right_cin = img_cinema_panel(
        ASSETS / "fogleaf_biohub/hero_fogleaf_nb.png", 763, 1080, x_bias=0.76, y_bias=0.48,
        top_fade=0.86, bot_fade=0.95, top_h=0.38, bot_h=0.38, tint=(6, 14, 11), brightness=0.92,
    )
    biv_s, biv_w = biv_logo(88, 148, 86, mode="cinema")
    tr_u = img_photo(ASSETS / "bi_volador/scene_transition_nb.png", 248, 168, radius=4, border=(255, 255, 255, 48))
    in_u = img_photo(ASSETS / "bi_volador/scene_interior_nb.png", 248, 168, radius=4, border=(255, 255, 255, 48))
    cat_u = img_photo(ASSETS / "fogleaf_biohub/scene_ground_cat_nb.png", 296, 194, radius=4, border=(255, 255, 255, 48))

    body = [
        f'  <image href="{left_cin}" x="0" y="0" width="1147" height="1080"/>',
        f'  <image href="{right_cin}" x="1157" y="0" width="763" height="1080"/>',
        '  <rect x="1147" y="0" width="10" height="1080" fill="#07090E"/>',
        # Split topbar respecting the 10px seam
        '  <line x1="88" y1="76" x2="1120" y2="76" stroke="#FFFFFF" stroke-opacity="0.16" stroke-width="1"/>',
        '  <line x1="1194" y1="76" x2="1832" y2="76" stroke="#FFFFFF" stroke-opacity="0.16" stroke-width="1"/>',
        txt(88, 52, "04", 15, "#FF4550", 700, "Outfit", 1.2),
        txt(120, 52, "SELECTED HONORS", 14, "#A7B2C4", 600, "Outfit", 2.0),
        txt(292, 52, "双国奖 · 全出血 6:4", 14, "#F2F5FA", 500),
        '  <rect x="734" y="31" width="380" height="30" rx="15" fill="#FFFFFF" fill-opacity="0.10"/>',
        txt(760, 51, "方案 4B · 全出血双电影剧照 · 零拼贴感", 13, "#E6ECF5", 500),
        txt(1716, 52, "SCHEME 4 · 02 / 02", 14, "#A7B2C4", 500, "Outfit", 1.2),
        # LEFT 60% BI-VOLADOR
        '  <rect x="88" y="108" width="186" height="26" rx="2" fill="#2B62D9"/>',
        txt(100, 126, "NCDA 2024 全国二等奖", 13, "#FFFFFF", 700),
        biv_s,
        txt(88 + biv_w + 24, 178, "水陆无缝衔接的跨岛快线", 22, "#FFFFFF", 700),
        txt(88 + biv_w + 24, 208, "主要设计推进 · 建模渲染", 15, "#A5D0FF", 500),
        txt(88 + biv_w + 24, 234, "Volador 意为飞鱼 · 消除轨船反复换乘与跨海建桥高成本", 14, "#D7E2F2", 400),
        f'  <image href="{tr_u}" x="88" y="704" width="248" height="168"/>',
        f'  <image href="{in_u}" x="358" y="704" width="248" height="168"/>',
        txt(88, 898, "水陆过渡槽自动脱轨展翼", 14, "#F0F4FA", 600),
        txt(358, 898, "观海客舱 · 单节 40 / 一对 80 人", 14, "#F0F4FA", 600),
        txt(88, 1006, "240", 56, "#FF4D47", 800, "Barlow Condensed"),
        txt(202, 990, "人 / 小时", 18, "#FFFFFF", 700),
        txt(202, 1014, "每 20 分钟一班 · 空中吊轨与水翼无人自动切换 · 潮汐能补能", 14, "#CBD9EC", 400),
        # RIGHT 40% FogLeaf BioHub
        '  <rect x="1196" y="108" width="276" height="26" rx="2" fill="#1F6F58"/>',
        txt(1208, 126, "2024 全国大学生工业设计大赛三等奖", 13, "#FFFFFF", 700),
        txt(1196, 196, "FogLeaf BioHub", 42, "#FFFFFF", 800, "Outfit"),
        txt(1196, 230, "仿生集雾器 · 建模渲染 · 约 75% 地表水受污染", 15, "#A3E8CA", 500),
        f'  <image href="{cat_u}" x="1196" y="582" width="296" height="194"/>',
        txt(1196, 802, "摆放式 · 城市流浪动物补水", 14, "#E2EFE9", 600),
        txt(1196, 922, "仿景天多肉环状集雾 · 风力蓄电单向过滤", 16, "#FFFFFF", 700),
        txt(1196, 954, "悬挂 / 刺入 / 摆放三模式，服务鸟类、松鼠与流浪猫狗", 14, "#A3E8CA", 500),
        txt(1196, 984, "温湿度传感晨昏集水、正午防蒸发，回传微气候与饮水实况", 14, "#C5DBD0", 400),
    ]
    return wrap("\n".join(body), "#07090E")


def main() -> None:
    targets = [
        ("P01_BioNest_3A_draft", build_3A()),
        ("P02_国奖双项目_4B_draft", build_4B()),
    ]
    svg_paths: list[tuple[str, Path]] = []
    for name, content in targets:
        sp = OUT_LOFI / f"{name}.svg"
        sp.write_text(content, encoding="utf-8")
        svg_paths.append((name, sp))
        print(f"Wrote SVG: {sp.relative_to(REPO)} ({sp.stat().st_size / 1e6:.2f} MB)")

    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1920, "height": 1080})
        for name, sp in svg_paths:
            pg.goto(sp.resolve().as_uri(), wait_until="networkidle")
            pg.evaluate("() => document.fonts.ready")
            out_png = OUT_PREV / f"{name}.png"
            pg.screenshot(path=str(out_png), full_page=False)
            print(f"Rendered PNG: {out_png.relative_to(REPO)}")
        b.close()

    # Side-by-side overview JPEG
    tw, th, pad = 960, 540, 24
    ov = Image.new("RGB", (tw * 2 + pad * 3, th + pad * 2), (14, 15, 20))
    for i, (name, _) in enumerate(svg_paths):
        im = Image.open(OUT_PREV / f"{name}.png").convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
        ov.paste(im, (pad + i * (tw + pad), pad))
    ov_path = OUT_PREV / "3A_4B_总览.jpg"
    ov.save(ov_path, quality=92)
    print(f"Saved overview: {ov_path.relative_to(REPO)}")


if __name__ == "__main__":
    main()
