#!/usr/bin/env python3
"""生成 P01 · 获奖产品精选（单页收束）低保真构图方案（1920×1080 暖白画廊底，真实极简无括号文案）。

用于作者拍板版式、信息密度、引导线排布与图文配重，确认后再写入高保真 Figma 安全 SVG 生成脚本。
"""
from __future__ import annotations

import base64
import html
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
OUT_LOFI = ROOT / "out" / "lofi"


def thumb_b64(
    src: Path,
    tw: int,
    th: int,
    bg_rgb: tuple[int, int, int] = (246, 245, 242),
    contain: bool = False,
    feather: bool = False,
) -> str:
    import numpy as np

    im = Image.open(src).convert("RGBA")
    if contain:
        im.thumbnail((tw, th), Image.Resampling.LANCZOS)
        canvas = Image.new("RGBA", (tw, th), (*bg_rgb, 255))
        canvas.alpha_composite(im, ((tw - im.width) // 2, (th - im.height) // 2))
        im = canvas
    else:
        sr = im.width / im.height
        dr = tw / th
        if abs(sr - dr) > 0.01:
            if sr > dr:
                nw = int(round(im.height * dr))
                x0 = (im.width - nw) // 2
                im = im.crop((x0, 0, x0 + nw, im.height))
            else:
                nh = int(round(im.width / dr))
                y0 = (im.height - nh) // 2
                im = im.crop((0, y0, im.width, y0 + nh))
        im = im.resize((tw, th), Image.Resampling.LANCZOS)
        canvas = Image.new("RGBA", (tw, th), (*bg_rgb, 255))
        canvas.alpha_composite(im)
        im = canvas
    if feather:
        arr = np.array(im.convert("RGB"), dtype=np.float32)
        yy, xx = np.mgrid[0:th, 0:tw].astype(np.float32)
        fx, fy = tw * 0.06, th * 0.08
        ax = np.clip(np.minimum(xx / fx, (tw - 1.0 - xx) / fx), 0.0, 1.0)
        ay = np.clip(np.minimum(yy / fy, (th - 1.0 - yy) / fy), 0.0, 1.0)
        a = (ax * ax * (3.0 - 2.0 * ax)) * (ay * ay * (3.0 - 2.0 * ay))
        bg = np.array(bg_rgb, dtype=np.float32)[None, None, :]
        arr = arr * a[:, :, None] + bg * (1.0 - a[:, :, None])
        im = Image.fromarray(np.clip(arr, 0, 255).round().astype(np.uint8), mode="RGB")
    tmp = OUT_LOFI / f".tmp_{src.stem}_{tw}x{th}.png"
    im.convert("RGB").save(tmp, optimize=True)
    uri = "data:image/png;base64," + base64.b64encode(tmp.read_bytes()).decode("ascii")
    tmp.unlink()
    return uri


def text_el(x: float, y: float, s: str, size: int = 16, weight: int = 400, fill: str = "#18191B", font: str = "Noto Sans SC", ls: float | None = None) -> str:
    ls_attr = f' letter-spacing="{ls}"' if ls is not None else ""
    return f'  <text x="{x:.1f}" y="{y:.1f}" font-family="{font}" font-size="{size}" font-weight="{weight}" fill="{fill}"{ls_attr}>{html.escape(s)}</text>'


def build_lofi() -> Path:
    OUT_LOFI.mkdir(parents=True, exist_ok=True)

    bn_hero = thumb_b64(ASSETS / "bionest_pillow" / "hero_pillow_procedural.png", 860, 460, feather=True)
    bn_baby = thumb_b64(ASSETS / "bionest_pillow" / "baby_sleeping_real.png", 434, 286)
    bn_sla = thumb_b64(ASSETS / "bionest_pillow" / "sla_prototype_hand.png", 434, 286, bg_rgb=(236, 233, 226), contain=True)

    bv_hero = thumb_b64(ASSETS / "bi_volador" / "hero_bivolador_nb.png", 542, 332)
    bv_tr = thumb_b64(ASSETS / "bi_volador" / "scene_transition.png", 204, 159)
    bv_in = thumb_b64(ASSETS / "bi_volador" / "scene_interior.png", 204, 159)

    fl_hero = thumb_b64(ASSETS / "fogleaf_biohub" / "hero_fogleaf_nb.png", 542, 332)
    fl_cat = thumb_b64(ASSETS / "fogleaf_biohub" / "scene_ground_cat.png", 204, 159)
    fl_cam = thumb_b64(ASSETS / "fogleaf_biohub" / "detail_base_camera_alpha.png", 204, 159, bg_rgb=(235, 237, 232), contain=True)

    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" viewBox="0 0 1920 1080">',
        '  <rect x="0" y="0" width="1920" height="1080" fill="#F6F5F2" />',
        "",
        "  <!-- LOFI Badge (removed in Hi-Fi) -->",
        '  <rect x="1676" y="48" width="148" height="28" rx="4" fill="#EAE6DD" />',
        text_el(1690, 67, "LO-FI 低保真草图", size=14, weight=600, fill="#6F6B63"),
        "",
        "  <!-- Minimal Single-Line Gallery Header (aligned with Visual Communication page) -->",
        text_el(96, 67, "04", size=14, weight=700, fill="#E30613", font="Outfit", ls=1.6),
        text_el(132, 67, "SELECTED HONORS", size=14, weight=600, fill="#7D7970", font="Outfit", ls=2.4),
        text_el(316, 69, "获奖产品", size=20, weight=700, fill="#18191B", ls=1.6),
        '  <rect x="96" y="88" width="1728" height="1" fill="#E3E0D8" />',
        "",
        "  <!-- Vertical Architectural Divider -->",
        '  <rect x="1024" y="114" width="1" height="902" fill="#E3E0D8" />',
        "",
        "  <!-- ================= LEFT 54%: 01 BioNest Pillow (Red Dot Hero) ================= -->",
        text_el(96, 144, "01", size=15, weight=700, fill="#E30613", font="Outfit", ls=1.2),
        text_el(128, 145, "BioNest Pillow", size=22, weight=700, fill="#18191B", font="Outfit", ls=0.4),
        text_el(296, 144, "3D 打印仿生婴幼儿枕", size=16, weight=400, fill="#6E6A62"),
        # Red Dot Winner anchor badge placeholder (exact Red Dot crimson #E30613)
        '  <rect x="816" y="121" width="172" height="32" rx="3" fill="#E30613" />',
        text_el(832, 142, "RED DOT WINNER", size=14, weight=700, fill="#FFFFFF", font="Outfit", ls=1.2),
        "",
        "  <!-- Seamless Procedural 3D Pillow Hero -->",
        f'  <image x="112" y="176" width="860" height="460" href="{bn_hero}" />',
        "",
        "  <!-- 3 Minimal Vector Callout Leader Lines Directly Pointing to Pillow Structure (Zero Parentheses) -->",
        # Callout 1: Top-left -> central head cradle fine mesh
        '  <polyline points="292,204 510,204 510,332" fill="none" stroke="#18191B" stroke-width="1.2" stroke-opacity="0.72" />',
        '  <circle cx="510" cy="332" r="4.5" fill="#F6F5F2" stroke="#18191B" stroke-width="1.6" />',
        text_el(96, 208, "头窝细密承托", size=14, weight=700, fill="#18191B"),
        text_el(96, 230, "仰睡贴合 0.5–1 cm", size=14, weight=400, fill="#6E6A62"),
        "",
        # Callout 2: Top-right -> side wing expansive support
        '  <polyline points="794,204 714,204 714,322" fill="none" stroke="#18191B" stroke-width="1.2" stroke-opacity="0.72" />',
        '  <circle cx="714" cy="322" r="4.5" fill="#F6F5F2" stroke="#18191B" stroke-width="1.6" />',
        text_el(808, 208, "两翼舒展包裹", size=14, weight=700, fill="#18191B"),
        text_el(808, 230, "侧睡承托 2–3 cm", size=14, weight=400, fill="#6E6A62"),
        "",
        # Callout 3: Lower-left -> open breathable keratin lattice
        '  <polyline points="248,588 332,588 332,482" fill="none" stroke="#E30613" stroke-width="1.2" stroke-opacity="0.82" />',
        '  <circle cx="332" cy="482" r="4.5" fill="#F6F5F2" stroke="#E30613" stroke-width="1.6" />',
        text_el(96, 592, "角蛋白 3D 晶格", size=14, weight=700, fill="#E30613"),
        text_el(96, 614, "整枕可机洗抑螨", size=14, weight=400, fill="#6E6A62"),
        "",
        "  <!-- Bottom Real-World Evidence Pair (Zero AI Redraw) -->",
        f'  <image x="96" y="676" width="434" height="286" href="{bn_baby}" />',
        text_el(96, 988, "真实睡姿场景 · 1 岁以上婴幼儿", size=14, weight=400, fill="#6E6A62"),
        f'  <image x="554" y="676" width="434" height="286" href="{bn_sla}" />',
        text_el(554, 988, "光固化 SLA 晶格切片实拍验证", size=14, weight=400, fill="#6E6A62"),
        text_el(96, 1016, "待补事实 · 红点具体组别 · 获奖年份 · 个人分工", size=14, weight=400, fill="#B0ABA0"),
        "",
        "  <!-- ================= RIGHT 43%: Top BI-VOLADOR & Bottom FogLeaf ================= -->",
        "  <!-- 02 BI-VOLADOR -->",
        text_el(1064, 144, "02", size=15, weight=700, fill="#E30613", font="Outfit", ls=1.2),
        text_el(1096, 145, "BI-VOLADOR", size=20, weight=700, fill="#18191B", font="Outfit", ls=0.8),
        text_el(1242, 144, "水陆无缝跨岛快线", size=15, weight=400, fill="#6E6A62"),
        text_el(1614, 143, "未来设计师 NCDA 全国二等奖", size=14, weight=600, fill="#1D4D8F"),
        f'  <image x="1064" y="164" width="542" height="332" href="{bv_hero}" />',
        f'  <image x="1620" y="164" width="204" height="159" href="{bv_tr}" />',
        f'  <image x="1620" y="337" width="204" height="159" href="{bv_in}" />',
        text_el(1064, 526, "空中吊轨经水陆过渡槽切换水翼滑行，消除海岛通勤轨船换乘断点", size=15, weight=400, fill="#3D3A34"),
        "",
        "  <!-- Horizontal Divider -->",
        '  <rect x="1064" y="556" width="760" height="1" fill="#E3E0D8" />',
        "",
        "  <!-- 03 FogLeaf BioHub -->",
        text_el(1064, 598, "03", size=15, weight=700, fill="#E30613", font="Outfit", ls=1.2),
        text_el(1096, 599, "FogLeaf BioHub", size=20, weight=700, fill="#18191B", font="Outfit", ls=0.4),
        text_el(1264, 598, "仿生集雾器", size=15, weight=400, fill="#6E6A62"),
        text_el(1596, 597, "全国大学生工业设计大赛三等奖", size=14, weight=600, fill="#2F6B54"),
        f'  <image x="1064" y="618" width="542" height="332" href="{fl_hero}" />',
        f'  <image x="1620" y="618" width="204" height="159" href="{fl_cat}" />',
        f'  <image x="1620" y="791" width="204" height="159" href="{fl_cam}" />',
        text_el(1064, 986, "仿多肉逆蒸腾风力集雾，温湿度传感分时控水并回传城市微气候实况", size=15, weight=400, fill="#3D3A34"),
        text_el(1064, 1016, "待补事实 · 两项各自获奖年份 · 大工赛赛区 · 个人分工", size=14, weight=400, fill="#B0ABA0"),
        "</svg>",
        "",
    ]

    svg_p = OUT_LOFI / "P01_获奖产品精选_lofi.svg"
    svg_p.write_text("\n".join(lines), encoding="utf-8")

    # Render PNG preview
    png_p = OUT_LOFI / "P01_获奖产品精选_lofi.png"
    html_p = OUT_LOFI / ".tmp_lofi.html"
    html_p.write_text(
        "<!doctype html><html><head><meta charset='utf-8'>"
        "<style>html,body{margin:0;padding:0;width:1920px;height:1080px;overflow:hidden;background:#F6F5F2;}"
        "svg{display:block;width:1920px;height:1080px;}</style></head>"
        f"<body>{svg_p.read_text(encoding='utf-8')}</body></html>",
        encoding="utf-8",
    )
    try:
        with sync_playwright() as p:
            b = p.chromium.launch()
            pg = b.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=1)
            pg.goto(html_p.resolve().as_uri(), wait_until="networkidle")
            pg.evaluate("() => document.fonts.ready")
            pg.screenshot(path=str(png_p), full_page=False)
            b.close()
    finally:
        if html_p.exists():
            html_p.unlink()
    print(f"Generated Lo-Fi: {svg_p} & {png_p}")
    return png_p


if __name__ == "__main__":
    build_lofi()
