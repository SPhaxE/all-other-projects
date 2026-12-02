#!/usr/bin/env python3
"""生成 P01 · 获奖产品精选（1920×1080 暖白画廊底，100% Figma 安全 SVG）。

三大获奖项目单页收束：
- 左侧 54% · 01 BioNest Pillow（2026 Red Dot Winner · 愉悦家纺产学研项目 · 两人组）
  1920×1080 纯程序化双层复合 3D 枕头无缝融底 + 3 条极细结构引导线 + 2 张实拍/SLA 实体打样实证
- 右上 · 02 BI-VOLADOR（2024 未来设计师 NCDA 全国二等奖 · 主要设计推进 · 建模渲染）
  3 张 Nano Banana 2.1 同源大片（海岸跨岛主图 + 水陆过渡槽 + 观海客舱内饰）
- 右下 · 03 FogLeaf BioHub（2024 全国大学生工业设计大赛三等奖 · 建模渲染）
  2 张 Nano Banana 2.1 同源大片（树枝晨雾饮水主图 + 城市公园流浪猫地面饮水场景）

严格规范：
- 1920×1080、单页 ≤ 15 MB、零括号、零 AI 味套话、零个人信息
- 全部 <text> 左对齐 + Playwright 实测精确宽度、无 <tspan>、无 <filter>/<mask>/<style>/<image opacity>
- 所有阴影、圆角、羽化均预烘焙为带透明通道的高清 PNG 并留档 out/img/P01_获奖产品精选/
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
ASSETS = ROOT / "assets"
OUT_FIGMA = ROOT / "out" / "figma"
OUT_IMG = ROOT / "out" / "img" / "P01_获奖产品精选"

BG_HEX = "#F6F5F2"
BG_RGB = (246, 245, 242)


def bake_gallery_plate(
    src: Path,
    dest: Path,
    target_w: int,
    target_h: int,
    *,
    x_bias: float = 0.5,
    y_bias: float = 0.5,
    contain: bool = False,
    contain_bg: tuple[int, int, int] = (236, 233, 226),
    radius: int = 4,
    pad: int = 18,
    shadow_alpha: int = 28,
    shadow_dy: int = 6,
    shadow_blur: int = 11,
    border_rgba: tuple[int, int, int, int] = (24, 25, 27, 24),
    scale: int = 2,
) -> tuple[Path, int, int]:
    """预烘焙暖白展厅画幅的圆角、微细装裱边线与柔和接触影为高清 RGBA PNG。"""
    im = Image.open(src).convert("RGBA")
    rw, rh = target_w * scale, target_h * scale

    if contain:
        im.thumbnail((rw, rh), Image.Resampling.LANCZOS)
        inner = Image.new("RGBA", (rw, rh), (*contain_bg, 255))
        inner.alpha_composite(im, ((rw - im.width) // 2, (rh - im.height) // 2))
        im = inner
    else:
        sr = im.width / im.height
        dr = rw / rh
        if abs(sr - dr) > 0.008:
            if sr > dr:
                nw = int(round(im.height * dr))
                x0 = int(round((im.width - nw) * x_bias))
                x0 = max(0, min(im.width - nw, x0))
                im = im.crop((x0, 0, x0 + nw, im.height))
            else:
                nh = int(round(im.width / dr))
                y0 = int(round((im.height - nh) * y_bias))
                y0 = max(0, min(im.height - nh, y0))
                im = im.crop((0, y0, im.width, y0 + nh))
        im = im.resize((rw, rh), Image.Resampling.LANCZOS)
        inner = Image.new("RGBA", (rw, rh), (*BG_RGB, 255))
        inner.alpha_composite(im)
        im = inner

    sp = pad * scale
    sr_px = radius * scale
    cw, ch = rw + sp * 2, rh + sp * 2
    canvas = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))

    sh = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle(
        [sp, sp + shadow_dy * scale, sp + rw, sp + rh + shadow_dy * scale],
        radius=sr_px,
        fill=(24, 22, 18, shadow_alpha),
    )
    sh = sh.filter(ImageFilter.GaussianBlur(shadow_blur * scale))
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
    return dest, target_w + pad * 2, target_h + pad * 2


def bake_seamless_pillow(
    src: Path,
    dest: Path,
    target_w: int,
    target_h: int,
    *,
    feather_x: float = 0.065,
    feather_y: float = 0.085,
    scale: int = 2,
) -> tuple[Path, int, int]:
    """将 1920×1080 纯程序化 3D 枕头棚拍外缘柔和羽化进透明 alpha，实现零接缝暖白画廊悬浮融合。"""
    im = Image.open(src).convert("RGB")
    rw, rh = target_w * scale, target_h * scale
    im = im.resize((rw, rh), Image.Resampling.LANCZOS)
    arr = np.array(im, dtype=np.float32)

    # Re-anchor studio corner median cleanly to exact #F6F5F2 before alpha feather
    bg_corner = np.median(
        np.concatenate([arr[: int(rh * 0.08), : int(rw * 0.12)].reshape(-1, 3), arr[: int(rh * 0.08), -int(rw * 0.12) :].reshape(-1, 3)], axis=0),
        axis=0,
    )
    target = np.array(BG_RGB, dtype=np.float32)
    arr = np.clip(arr * (target / np.maximum(bg_corner, 1.0))[None, None, :], 0.0, 255.0)

    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    fx = max(rw * feather_x, 12.0)
    fy = max(rh * feather_y, 12.0)
    ax = np.clip(np.minimum(xx / fx, (rw - 1.0 - xx) / fx), 0.0, 1.0)
    ay = np.clip(np.minimum(yy / fy, (rh - 1.0 - yy) / fy), 0.0, 1.0)
    alpha = (ax * ax * (3.0 - 2.0 * ax)) * (ay * ay * (3.0 - 2.0 * ay))

    rgba = np.zeros((rh, rw, 4), dtype=np.uint8)
    rgba[:, :, :3] = arr.round().astype(np.uint8)
    rgba[:, :, 3] = np.clip(alpha * 255.0, 0.0, 255.0).round().astype(np.uint8)
    Image.fromarray(rgba, mode="RGBA").save(dest, optimize=True)
    return dest, target_w, target_h


def data_uri_png(path: Path) -> str:
    return "data:image/png;base64," + base64.b64encode(path.read_bytes()).decode("ascii")


def measure_widths(items: list[dict[str, object]]) -> dict[str, float]:
    """用 Playwright Chromium 实测每段 SVG <text> 的精确宽度（确保 Figma 安全左对齐与右缘精确齐平）。"""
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
    fill: str = "#18191B",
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


def callout_dot(x: float, y: float, stroke: str) -> list[str]:
    return [
        f'  <circle cx="{x:.1f}" cy="{y:.1f}" r="5.0" fill="{BG_HEX}" stroke="{stroke}" stroke-width="1.6" />',
        f'  <circle cx="{x:.1f}" cy="{y:.1f}" r="2.0" fill="{stroke}" />',
    ]


def build_svg() -> Path:
    OUT_FIGMA.mkdir(parents=True, exist_ok=True)
    OUT_IMG.mkdir(parents=True, exist_ok=True)

    PAD = 18

    # 1. Left Hero: 1920x1080 procedural 3D BioNest Pillow (exact 16:9 -> 860x484, zero crop, seamless alpha)
    bn_hero_png, bn_hw, bn_hh = bake_seamless_pillow(
        ASSETS / "bionest_pillow" / "hero_pillow_procedural.png",
        OUT_IMG / "bionest_hero.png",
        860,
        484,
        scale=2,
    )
    bn_baby_png, bn_bw, bn_bh = bake_gallery_plate(
        ASSETS / "bionest_pillow" / "baby_sleeping_real.png",
        OUT_IMG / "bionest_baby.png",
        434,
        280,
        y_bias=0.42,
        pad=PAD,
        scale=2,
    )
    bn_sla_png, bn_sw, bn_sh = bake_gallery_plate(
        ASSETS / "bionest_pillow" / "sla_prototype_hand.png",
        OUT_IMG / "bionest_sla.png",
        434,
        280,
        contain=True,
        contain_bg=(236, 233, 226),
        pad=PAD,
        scale=2,
    )

    # 2. Right Top: 02 BI-VOLADOR (1 main 530x336 + 2 stacked exact 4:3 aux 216x161, flush x=1064..1824)
    bv_hero_png, bv_hw, bv_hh = bake_gallery_plate(
        ASSETS / "bi_volador" / "hero_bivolador_nb.png",
        OUT_IMG / "bivolador_hero.png",
        530,
        336,
        y_bias=0.56,
        pad=PAD,
        scale=2,
    )
    bv_tr_png, bv_tw, bv_th = bake_gallery_plate(
        ASSETS / "bi_volador" / "scene_transition_nb.png",
        OUT_IMG / "bivolador_transition.png",
        216,
        161,
        pad=PAD,
        scale=2,
    )
    bv_in_png, bv_iw, bv_ih = bake_gallery_plate(
        ASSETS / "bi_volador" / "scene_interior_nb.png",
        OUT_IMG / "bivolador_interior.png",
        216,
        161,
        pad=PAD,
        scale=2,
    )

    # 3. Right Bottom: 03 FogLeaf BioHub (2 matched 2.1 scenes side-by-side: 418x312 + 328x312, flush x=1064..1824)
    fl_hero_png, fl_hw, fl_hh = bake_gallery_plate(
        ASSETS / "fogleaf_biohub" / "hero_fogleaf_nb.png",
        OUT_IMG / "fogleaf_hero.png",
        418,
        312,
        x_bias=0.86,
        pad=PAD,
        scale=2,
    )
    fl_cat_png, fl_cw, fl_ch = bake_gallery_plate(
        ASSETS / "fogleaf_biohub" / "scene_ground_cat_nb.png",
        OUT_IMG / "fogleaf_ground_cat.png",
        328,
        312,
        x_bias=0.0,
        pad=PAD,
        scale=2,
    )

    # Measure all variable-width text elements with Playwright Chromium
    ws = measure_widths([
        {"key": "hdr_en", "text": "SELECTED HONORS", "font": "Outfit", "size": 14, "weight": 600, "ls": 2.4},
        {"key": "bn_title", "text": "BioNest Pillow", "font": "Outfit", "size": 22, "weight": 700, "ls": 0.4},
        {"key": "rd_badge", "text": "RED DOT WINNER 2026", "font": "Outfit", "size": 14, "weight": 700, "ls": 1.1},
        {"key": "c_r1a", "text": "两翼舒展包裹", "font": "Noto Sans SC", "size": 14, "weight": 700},
        {"key": "c_r1b", "text": "侧睡承托 2–3 cm", "font": "Noto Sans SC", "size": 14, "weight": 400},
        {"key": "bv_title", "text": "BI-VOLADOR", "font": "Outfit", "size": 20, "weight": 700, "ls": 0.8},
        {"key": "bv_award", "text": "2024 未来设计师 NCDA 全国二等奖", "font": "Noto Sans SC", "size": 14, "weight": 600},
        {"key": "bv_role", "text": "主要设计推进 · 建模渲染", "font": "Noto Sans SC", "size": 14, "weight": 400},
        {"key": "fl_title", "text": "FogLeaf BioHub", "font": "Outfit", "size": 20, "weight": 700, "ls": 0.4},
        {"key": "fl_award", "text": "2024 全国大学生工业设计大赛三等奖", "font": "Noto Sans SC", "size": 14, "weight": 600},
        {"key": "fl_role", "text": "建模渲染", "font": "Noto Sans SC", "size": 14, "weight": 400},
    ])

    x_hdr_cn = 132.0 + ws["hdr_en"] + 22.0
    x_bn_sub = 128.0 + ws["bn_title"] + 16.0

    # Right-aligned Red Dot Winner 2026 badge ending flush at x=988
    rd_w = ws["rd_badge"] + 28.0
    rd_x = 988.0 - rd_w
    rd_tx = rd_x + 14.0

    # Right-aligned callout block 2 ending flush at x=988
    c_r_w = max(ws["c_r1a"], ws["c_r1b"])
    x_c_r = 988.0 - c_r_w

    # Right column title / award / role exact coordinates (right edge flush at x=1824)
    x_bv_sub = 1096.0 + ws["bv_title"] + 16.0
    x_bv_award = 1824.0 - ws["bv_award"]
    x_bv_role = 1824.0 - ws["bv_role"]

    x_fl_sub = 1096.0 + ws["fl_title"] + 16.0
    x_fl_award = 1824.0 - ws["fl_award"]
    x_fl_role = 1824.0 - ws["fl_role"]

    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" viewBox="0 0 1920 1080">',
        f'  <rect x="0" y="0" width="1920" height="1080" fill="{BG_HEX}" />',
        "",
        "  <!-- Minimal Single-Line Gallery Header (aligned with P02 Visual Communication) -->",
        text_el(96, 67, "04", font="Outfit", size=14, weight=700, fill="#E30613", ls=1.6),
        text_el(132, 67, "SELECTED HONORS", font="Outfit", size=14, weight=600, fill="#7D7970", ls=2.4),
        text_el(x_hdr_cn, 69, "获奖产品", font="Noto Sans SC", size=20, weight=700, fill="#18191B", ls=1.6),
        '  <rect x="96" y="88" width="1728" height="1" fill="#E3E0D8" />',
        "",
        "  <!-- Vertical Architectural Divider -->",
        '  <rect x="1026" y="114" width="1" height="888" fill="#E3E0D8" />',
        "",
        "  <!-- ================= LEFT 54%: 01 BioNest Pillow (Red Dot Winner 2026) ================= -->",
        text_el(96, 142, "01", font="Outfit", size=15, weight=700, fill="#E30613", ls=1.2),
        text_el(128, 143, "BioNest Pillow", font="Outfit", size=22, weight=700, fill="#18191B", ls=0.4),
        text_el(x_bn_sub, 142, "3D 打印仿生婴幼儿枕", font="Noto Sans SC", size=16, weight=400, fill="#6E6A62"),
        text_el(128, 168, "愉悦家纺产学研项目 · 两人组", font="Noto Sans SC", size=14, weight=400, fill="#7D7970"),
        f'  <rect x="{rd_x:.1f}" y="120" width="{rd_w:.1f}" height="32" rx="3" fill="#E30613" />',
        text_el(rd_tx, 141, "RED DOT WINNER 2026", font="Outfit", size=14, weight=700, fill="#FFFFFF", ls=1.1),
        "",
        "  <!-- Seamless Procedural 3D Pillow Hero (1920x1080 48spp Cycles -> 860x484) -->",
        f'  <image x="112" y="176" width="{bn_hw}" height="{bn_hh}" href="{data_uri_png(bn_hero_png)}" />',
        "",
        "  <!-- 3 Minimal Vector Callout Leader Lines Directly Pointing to Pillow Structure -->",
        # Callout 1: Top-left -> central head cradle fine mesh
        '  <polyline points="236,222 508,222 508,348" fill="none" stroke="#18191B" stroke-width="1.2" stroke-opacity="0.72" />',
        *callout_dot(508, 348, "#18191B"),
        text_el(96, 226, "头窝细密承托", font="Noto Sans SC", size=14, weight=700, fill="#18191B"),
        text_el(96, 248, "仰睡贴合 0.5–1 cm", font="Noto Sans SC", size=14, weight=400, fill="#6E6A62"),
        "",
        # Callout 2: Top-right -> side wing expansive support
        f'  <polyline points="{x_c_r - 14:.1f},222 718,222 718,334" fill="none" stroke="#18191B" stroke-width="1.2" stroke-opacity="0.72" />',
        *callout_dot(718, 334, "#18191B"),
        text_el(x_c_r, 226, "两翼舒展包裹", font="Noto Sans SC", size=14, weight=700, fill="#18191B"),
        text_el(x_c_r, 248, "侧睡承托 2–3 cm", font="Noto Sans SC", size=14, weight=400, fill="#6E6A62"),
        "",
        # Callout 3: Lower-left -> open breathable keratin 3D lattice
        '  <polyline points="222,598 332,598 332,494" fill="none" stroke="#E30613" stroke-width="1.2" stroke-opacity="0.84" />',
        *callout_dot(332, 494, "#E30613"),
        text_el(96, 602, "角蛋白 3D 晶格", font="Noto Sans SC", size=14, weight=700, fill="#E30613"),
        text_el(96, 624, "整枕可机洗抑螨", font="Noto Sans SC", size=14, weight=400, fill="#6E6A62"),
        "",
        "  <!-- Bottom Real-World Evidence Pair (y=676..956, flush with right column bottom) -->",
        f'  <image x="{96 - PAD}" y="{676 - PAD}" width="{bn_bw}" height="{bn_bh}" href="{data_uri_png(bn_baby_png)}" />',
        text_el(96, 988, "真实睡姿场景 · 1 岁以上婴幼儿", font="Noto Sans SC", size=14, weight=400, fill="#6E6A62"),
        f'  <image x="{554 - PAD}" y="{676 - PAD}" width="{bn_sw}" height="{bn_sh}" href="{data_uri_png(bn_sla_png)}" />',
        text_el(554, 988, "光固化 SLA 晶格切片实拍验证", font="Noto Sans SC", size=14, weight=400, fill="#6E6A62"),
        "",
        "  <!-- ================= RIGHT 44%: 02 BI-VOLADOR & 03 FogLeaf BioHub ================= -->",
        "  <!-- 02 BI-VOLADOR -->",
        text_el(1064, 142, "02", font="Outfit", size=15, weight=700, fill="#E30613", ls=1.2),
        text_el(1096, 143, "BI-VOLADOR", font="Outfit", size=20, weight=700, fill="#18191B", ls=0.8),
        text_el(x_bv_sub, 142, "水陆无缝跨岛快线", font="Noto Sans SC", size=15, weight=400, fill="#6E6A62"),
        text_el(x_bv_award, 142, "2024 未来设计师 NCDA 全国二等奖", font="Noto Sans SC", size=14, weight=600, fill="#1D4D8F"),
        f'  <image x="{1064 - PAD}" y="{166 - PAD}" width="{bv_hw}" height="{bv_hh}" href="{data_uri_png(bv_hero_png)}" />',
        f'  <image x="{1608 - PAD}" y="{166 - PAD}" width="{bv_tw}" height="{bv_th}" href="{data_uri_png(bv_tr_png)}" />',
        f'  <image x="{1608 - PAD}" y="{341 - PAD}" width="{bv_iw}" height="{bv_ih}" href="{data_uri_png(bv_in_png)}" />',
        text_el(1064, 534, "空中吊轨经水陆过渡槽切换水翼滑行，消除海岛通勤轨船换乘断点", font="Noto Sans SC", size=16, weight=400, fill="#2E2C27"),
        text_el(x_bv_role, 533, "主要设计推进 · 建模渲染", font="Noto Sans SC", size=14, weight=400, fill="#7D7970"),
        "",
        "  <!-- Horizontal Divider -->",
        '  <rect x="1064" y="564" width="760" height="1" fill="#E3E0D8" />',
        "",
        "  <!-- 03 FogLeaf BioHub -->",
        text_el(1064, 612, "03", font="Outfit", size=15, weight=700, fill="#E30613", ls=1.2),
        text_el(1096, 613, "FogLeaf BioHub", font="Outfit", size=20, weight=700, fill="#18191B", ls=0.4),
        text_el(x_fl_sub, 612, "仿生集雾器", font="Noto Sans SC", size=15, weight=400, fill="#6E6A62"),
        text_el(x_fl_award, 612, "2024 全国大学生工业设计大赛三等奖", font="Noto Sans SC", size=14, weight=600, fill="#2F6B54"),
        f'  <image x="{1064 - PAD}" y="{644 - PAD}" width="{fl_hw}" height="{fl_hh}" href="{data_uri_png(fl_hero_png)}" />',
        f'  <image x="{1496 - PAD}" y="{644 - PAD}" width="{fl_cw}" height="{fl_ch}" href="{data_uri_png(fl_cat_png)}" />',
        text_el(1064, 988, "仿多肉逆蒸腾风力集雾，温湿度传感分时控水并回传城市微气候实况", font="Noto Sans SC", size=16, weight=400, fill="#2E2C27"),
        text_el(x_fl_role, 987, "建模渲染", font="Noto Sans SC", size=14, weight=400, fill="#7D7970"),
        "</svg>",
        "",
    ]

    svg_path = OUT_FIGMA / "P01_获奖产品精选.svg"
    svg_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"已生成：{svg_path} ({svg_path.stat().st_size / (1024 * 1024):.2f} MB)")
    return svg_path


if __name__ == "__main__":
    build_svg()
