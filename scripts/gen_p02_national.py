#!/usr/bin/env python3
"""生成 P02 · 国奖双项目 6:4（拍板方案 B2 · 12° 斜切双界 · 三层海拔基准对齐，1920×1080，100% Figma 安全 SVG）。

空间与美学结构（IP 插画 × 写实产品，前中后三景 + 6:3:1）：
- 后景 BG：作者定稿 Kurzgesagt 风格 K6-B 12° 斜切双世界底板（左 60% 深海空轨 + 发光海平面 + 水下升力流线；
  右 40% 公园树冠 + 漂浮海雾 + 草坪石板 + 地下树根与发光微气候传感波形）。
- 空间骨架：精确贴合 K6-B 实际像素的 12° 斜切线（x=1213→1100）与三条海拔基准线（+18m y=390 / 0m y=683 / -4m y=915）。
- 左 60% BI-VOLADOR：无损原始 Figma 矢量 LOGO + K5 飞鱼跃水→滑翔→速度线三步推演 + 实景吊轨列车挂于 y=390 发光轨上
  + 过渡槽实景 + 巨型写实水翼列车踏浪切割 y=683 发光海平面 + 观海客舱 + 单一红字大数字 240 人/小时。
- 右 40% FogLeaf BioHub：写实 F0 集雾器悬于树冠雾流中，K7 麻雀停于饮水盘边缘喝水、K7 流浪猫漫步石板路，
  下排 K8 悬挂/刺入/摆放三枚椭圆模式微件，底部无框浮字叠于发光地下传感波形上。
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from awards_lib import (
    ASSETS,
    ROOT,
    bake_cutout_clipped,
    bake_plate,
    callout_dot,
    data_uri_png,
    measure_widths,
    quantize_png,
    text_el,
    topbar_svg,
)
from brand_vectors import bivolador_logo

IP = ASSETS / "ip"
OUT_FIGMA = ROOT / "out" / "figma"
OUT_IMG = ROOT / "out" / "img" / "P02_获奖产品_国奖双项目"


def bake_k6b_plate(dest: Path) -> Path:
    """准备 K6-B 1920×1080 12° 斜切底板：顶部 0..84px 轻微压深保顶栏清晰，左下/右下底部轻微压深护大字，256色平滑量化控体积。"""
    im = Image.open(IP / "K6B_plate_1920.png").convert("RGB")
    arr = np.array(im, dtype=np.float32)

    yy = np.arange(1080, dtype=np.float32)[:, None]
    # 顶部顶栏带轻压暗
    top_f = np.clip((92.0 - yy) / 92.0, 0.0, 1.0) * 0.22
    arr = arr * (1.0 - top_f[:, :, None]) + np.array([10.0, 14.0, 32.0], dtype=np.float32)[None, None, :] * top_f[:, :, None]

    # 右上标题区（x=1220..1920, y=80..275）局部轻压深 20%，确保白色标题在树冠上高对比可读
    xx = np.arange(1920, dtype=np.float32)[None, :]
    rx = np.clip((xx - 1200.0) / 80.0, 0.0, 1.0)
    ry = np.clip((290.0 - yy) / 140.0, 0.0, 1.0)
    rt = rx * ry * 0.28
    arr = arr * (1.0 - rt[:, :, None]) + np.array([11.0, 28.0, 24.0], dtype=np.float32)[None, None, :] * rt[:, :, None]

    clean = Image.fromarray(np.clip(arr, 0, 255).round().astype(np.uint8), mode="RGB")
    # 保持 24-bit 无损 RGB PNG，让海雾、发光海面和树冠柔和渐变零色带
    clean.save(dest, format="PNG", optimize=True)
    return dest


def bake_ip_sprite(
    src: Path,
    dest: Path,
    tw: int,
    *,
    pad: int = 12,
    sh_dy: int = 8,
    sh_blur: int = 10,
    sh_alpha: int = 125,
    scale: int = 2,
    quantize: bool = True,
) -> tuple[Path, int, int, int, int]:
    im_orig = Image.open(src).convert("RGBA")
    th = int(round(tw * im_orig.height / im_orig.width))
    rw, rh = tw * scale, th * scale
    im = im_orig.resize((rw, rh), Image.Resampling.LANCZOS)

    sp = pad * scale
    cw, ch = rw + sp * 2, rh + sp * 2
    canvas = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    if sh_alpha > 0:
        a = im.split()[3]
        sh = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        solid = Image.new("RGBA", (rw, rh), (5, 10, 22, 255))
        solid.putalpha(a.point(lambda v: int(v * (sh_alpha / 255.0))))
        sh.paste(solid, (sp, sp + sh_dy * scale))
        sh = sh.filter(ImageFilter.GaussianBlur(sh_blur * scale))
        canvas.alpha_composite(sh)
    canvas.alpha_composite(im, (sp, sp))
    if quantize:
        quantize_png(canvas, dest, colors=256)
    else:
        canvas.save(dest, optimize=True)
    return dest, tw + pad * 2, th + pad * 2, tw, th


def bake_oval_medallion(src: Path, dest: Path, tw: int, *, pad: int = 14, scale: int = 2) -> tuple[Path, int, int, int, int]:
    """烘焙 K8 椭圆模式徽章（自带精致投影与薄边反光，保留 256 色高效 PNG）。"""
    im_orig = Image.open(src).convert("RGBA")
    th = int(round(tw * im_orig.height / im_orig.width))
    rw, rh = tw * scale, th * scale
    im = im_orig.resize((rw, rh), Image.Resampling.LANCZOS)

    sp = pad * scale
    cw, ch = rw + sp * 2, rh + sp * 2
    canvas = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))

    a = im.split()[3]
    sh = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    solid = Image.new("RGBA", (rw, rh), (4, 12, 10, 255))
    solid.putalpha(a.point(lambda v: int(v * 0.72)))
    sh.paste(solid, (sp, sp + 10 * scale))
    sh = sh.filter(ImageFilter.GaussianBlur(12 * scale))
    canvas.alpha_composite(sh)

    canvas.alpha_composite(im, (sp, sp))

    ring = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    ImageDraw.Draw(ring).rounded_rectangle(
        [sp + 2, sp + 2, sp + rw - 3, sp + rh - 3],
        radius=rw // 2,
        outline=(140, 226, 190, 95),
        width=max(1, scale),
    )
    canvas.alpha_composite(ring)
    quantize_png(canvas, dest, colors=256)
    return dest, tw + pad * 2, th + pad * 2, tw, th


def bake_f0_hanging(src: Path, dest: Path, place_x: int, place_y: int, tw: int, scale: int = 2) -> tuple[Path, int, int, int, int, int, int]:
    """烘焙写实 F0 集雾器：顶杆最上端 22px 渐隐融入树冠暗影，避免细杆悬空感，再叠冷绿雾气边缘光与柔和阴影。"""
    im = Image.open(src).convert("RGBA")
    arr = np.array(im, dtype=np.float32)
    fade_rows = min(75, arr.shape[0] // 14)
    ramp = np.linspace(0.0, 1.0, fade_rows, dtype=np.float32)[:, None]
    arr[:fade_rows, :, 3] *= ramp
    tmp = dest.parent / "_f0_faded.png"
    Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode="RGBA").save(tmp)
    res = bake_cutout_clipped(
        tmp,
        dest,
        place_x=place_x,
        place_y=place_y,
        tw=tw,
        pad=24,
        sh_dx=4,
        sh_dy=18,
        sh_blur=22,
        sh_alpha=165,
        rim_tint=(162, 240, 212),
        rim_strength=0.14,
        clip_canvas=True,
        scale=scale,
    )
    tmp.unlink(missing_ok=True)
    return res


def build_svg() -> Path:
    OUT_FIGMA.mkdir(parents=True, exist_ok=True)
    OUT_IMG.mkdir(parents=True, exist_ok=True)
    for f in OUT_IMG.glob("*.png"):
        f.unlink()

    # 1. Background plate (K6-B lossless 24-bit RGB)
    bg_p = bake_k6b_plate(OUT_IMG / "bg_k6b.png")

    # 2. Left 60% Photoreal BI-VOLADOR renders
    mono_p, mx, my, mw, mh, _, _ = bake_cutout_clipped(
        ASSETS / "bi_volador" / "model_monorail_alpha.png",
        OUT_IMG / "real_monorail.png",
        place_x=66,
        place_y=342,
        tw=348,
        pad=24,
        sh_dx=0,
        sh_dy=16,
        sh_blur=18,
        sh_alpha=155,
        rim_tint=(135, 228, 255),
        rim_strength=0.18,
        clip_canvas=True,
        scale=2,
    )
    hydro_p, hx, hy, hw, hh, _, _ = bake_cutout_clipped(
        ASSETS / "bi_volador" / "model_hydrofoil_alpha.png",
        OUT_IMG / "real_hydrofoil.png",
        place_x=52,
        place_y=502,
        tw=718,
        pad=32,
        sh_dx=-4,
        sh_dy=24,
        sh_blur=24,
        sh_alpha=195,
        rim_tint=(95, 232, 255),
        rim_strength=0.22,
        clip_canvas=True,
        scale=2,
    )
    trans_p, tw_tr, th_tr = bake_plate(
        ASSETS / "bi_volador" / "scene_transition_nb.png",
        OUT_IMG / "real_transition.png",
        tw=206,
        th=154,
        radius=12,
        pad=16,
        sh_dy=10,
        sh_blur=14,
        sh_alpha=160,
        border_rgba=(127, 226, 255, 115),
        scale=2,
    )
    inter_p, tw_in, th_in = bake_plate(
        ASSETS / "bi_volador" / "scene_interior_nb.png",
        OUT_IMG / "real_interior.png",
        tw=238,
        th=176,
        radius=12,
        pad=16,
        sh_dy=10,
        sh_blur=14,
        sh_alpha=170,
        border_rgba=(127, 226, 255, 105),
        scale=2,
    )

    # 3. K5 Flying Fish 3-step logo derivation sprites
    f1_p, f1w, f1h, _, _ = bake_ip_sprite(IP / "K5_fish_splash.png", OUT_IMG / "ip_k5_1.png", tw=88, pad=8, scale=2)
    f2_p, f2w, f2h, _, _ = bake_ip_sprite(IP / "K5_fish_glide.png", OUT_IMG / "ip_k5_2.png", tw=126, pad=8, scale=2)
    f3_p, f3w, f3h, _, _ = bake_ip_sprite(IP / "K5_fish_swoosh.png", OUT_IMG / "ip_k5_3.png", tw=106, pad=8, scale=2)

    # 4. Right 40% Photoreal F0 FogLeaf hanging seamlessly out of canopy shadow + live K7 animals planted on tray & curb!
    f0_p, fx, fy, fw, fh, _, _ = bake_f0_hanging(
        IP / "F0_fogleaf_photoreal.png",
        OUT_IMG / "real_fogleaf_f0.png",
        place_x=1246,
        place_y=244,
        tw=184,
        scale=2,
    )
    sparrow_p, spw, sph, _, _ = bake_ip_sprite(
        IP / "K7_sparrow_drink.png", OUT_IMG / "ip_k7_sparrow.png", tw=68, pad=6, sh_alpha=90, scale=2
    )
    cat_p, ctw, cth, _, _ = bake_ip_sprite(
        IP / "K7_cat_walk.png", OUT_IMG / "ip_k7_cat.png", tw=88, pad=8, sh_alpha=120, scale=2
    )
    sq_p, sqw, sqh, _, _ = bake_ip_sprite(
        IP / "K7_squirrel_sit.png", OUT_IMG / "ip_k7_squirrel.png", tw=60, pad=6, sh_alpha=105, scale=2
    )

    # 5. K8 3 Oval Mode Medallions (slightly refined tw=144 so park grass/curb band breathes cleanly above!)
    m1_p, m1w, m1h, _, _ = bake_oval_medallion(IP / "K8_mode_hang.png", OUT_IMG / "ip_k8_hang.png", tw=144, pad=12, scale=2)
    m2_p, m2w, m2h, _, _ = bake_oval_medallion(IP / "K8_mode_stake.png", OUT_IMG / "ip_k8_stake.png", tw=144, pad=12, scale=2)
    m3_p, m3w, m3h, _, _ = bake_oval_medallion(IP / "K8_mode_ground.png", OUT_IMG / "ip_k8_ground.png", tw=144, pad=12, scale=2)

    # Exact width measurements via Chromium
    widths = measure_widths(
        [
            {"key": "top_right", "text": "双国奖 · 02 / 02", "font": "Noto Sans SC", "size": 14, "weight": 400},
            {"key": "ncda", "text": "NCDA 2024 全国二等奖", "font": "Noto Sans SC", "size": 14, "weight": 700},
            {"key": "idc", "text": "2024 全国大学生工业设计大赛三等奖", "font": "Noto Sans SC", "size": 14, "weight": 700},
            {"key": "num240", "text": "240", "font": "Barlow Condensed", "size": 56, "weight": 800},
            {"key": "alt1", "text": "+18m 空中轨 / 树冠层", "font": "Noto Sans SC", "size": 14, "weight": 600},
            {"key": "alt2", "text": "0m 海平面 / 绿地层", "font": "Noto Sans SC", "size": 14, "weight": 600},
            {"key": "alt3", "text": "-4m 水翼升力 / 传感云", "font": "Noto Sans SC", "size": 14, "weight": 600},
            {"key": "m1c", "text": "悬挂 · 鸟类", "font": "Noto Sans SC", "size": 14, "weight": 600},
            {"key": "m2c", "text": "刺入 · 鸟与松鼠", "font": "Noto Sans SC", "size": 14, "weight": 600},
            {"key": "m3c", "text": "摆放 · 流浪猫狗", "font": "Noto Sans SC", "size": 14, "weight": 600},
        ],
        OUT_IMG,
    )

    biv_svg, biv_w, _ = bivolador_logo(88, 150, 96, variant="dark")
    sub_x = 88.0 + biv_w + 26.0
    unit_x = 88.0 + widths["num240"] + 16.0

    m_xs = [1322, 1528, 1734]
    m_cy = 782

    lines: list[str] = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" viewBox="0 0 1920 1080">',
        # Layer 0: Full-bleed K6-B 12-degree diagonal cross-section plate
        f'  <image href="{data_uri_png(bg_p)}" x="0" y="0" width="1920" height="1080" />',
        # Crisp subtle diagonal light seam + 3 altitude tick hairlines (broken cleanly around text!)
        '  <line x1="1208" y1="74" x2="1100" y2="1080" stroke="#A6E4FF" stroke-opacity="0.34" stroke-width="1.6" />',
        '  <line x1="88" y1="390" x2="1080" y2="390" stroke="#FFFFFF" stroke-opacity="0.13" stroke-dasharray="4 7" />',
        '  <line x1="1270" y1="390" x2="1832" y2="390" stroke="#FFFFFF" stroke-opacity="0.13" stroke-dasharray="4 7" />',
        '  <line x1="88" y1="936" x2="1028" y2="936" stroke="#7FE2C6" stroke-opacity="0.15" stroke-dasharray="4 7" />',
        '  <line x1="1210" y1="936" x2="1832" y2="936" stroke="#7FE2C6" stroke-opacity="0.18" stroke-dasharray="4 7" />',
        # Altitude badges pinned neatly on the 12-degree diagonal cut
        f'  <rect x="{1174 - (widths["alt1"] + 22) / 2:.1f}" y="376" width="{widths["alt1"] + 22:.1f}" height="26" rx="4" fill="#132345" fill-opacity="0.92" stroke="#7CC4F8" stroke-opacity="0.45" stroke-width="1" />',
        text_el(1174 - widths["alt1"] / 2, 394, "+18m 空中轨 / 树冠层", font="Noto Sans SC", size=14, weight=600, fill="#DCE8FA"),
        f'  <rect x="{1143 - (widths["alt2"] + 22) / 2:.1f}" y="669" width="{widths["alt2"] + 22:.1f}" height="26" rx="4" fill="#0F3550" fill-opacity="0.94" stroke="#5CEBFF" stroke-opacity="0.65" stroke-width="1" />',
        text_el(1143 - widths["alt2"] / 2, 687, "0m 海平面 / 绿地层", font="Noto Sans SC", size=14, weight=600, fill="#8BF3FF"),
        f'  <rect x="{1116 - (widths["alt3"] + 22) / 2:.1f}" y="922" width="{widths["alt3"] + 22:.1f}" height="26" rx="4" fill="#123029" fill-opacity="0.92" stroke="#7AE8C2" stroke-opacity="0.50" stroke-width="1" />',
        text_el(1116 - widths["alt3"] / 2, 940, "-4m 水翼升力 / 传感云", font="Noto Sans SC", size=14, weight=600, fill="#8FF0CC"),
        # ================= LEFT 60%: BI-VOLADOR =================
        f'  <rect x="88" y="106" width="{widths["ncda"] + 26:.1f}" height="30" rx="4" fill="#2B62D9" />',
        text_el(101, 126, "NCDA 2024 全国二等奖", font="Noto Sans SC", size=14, weight=700, fill="#FFFFFF"),
        biv_svg,
        text_el(sub_x, 186, "水陆无缝衔接的跨岛快线", font="Noto Sans SC", size=22, weight=700, fill="#FFFFFF"),
        text_el(sub_x, 216, "主要设计推进 · 建模渲染", font="Noto Sans SC", size=15, weight=500, fill="#8FC4FF"),
        text_el(sub_x, 242, "解决轨船换乘与跨海建桥高成本", font="Noto Sans SC", size=15, weight=400, fill="#B7C8E2"),
        # K5 Flying-fish 3-step LOGO derivation strip floating cleanly over calm upper sky (x=712..1130)
        f'  <image href="{data_uri_png(f1_p)}" x="716" y="114" width="{f1w}" height="{f1h}" />',
        '  <polyline points="822,170 832,176 822,182" fill="none" stroke="#5CEBFF" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" />',
        f'  <image href="{data_uri_png(f2_p)}" x="840" y="142" width="{f2w}" height="{f2h}" />',
        '  <polyline points="984,170 994,176 984,182" fill="none" stroke="#5CEBFF" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" />',
        f'  <image href="{data_uri_png(f3_p)}" x="1002" y="146" width="{f3w}" height="{f3h}" />',
        text_el(724, 260, "Volador 意为飞鱼 · 跃水滑翔姿态抽象速度线标志", font="Noto Sans SC", size=14, weight=500, fill="#9ED4FF"),
        # Stratum +18m: Photoreal Monorail hanging directly on K6-B's y=390 elevated beam
        f'  <image href="{data_uri_png(mono_p)}" x="{mx}" y="{my}" width="{mw}" height="{mh}" />',
        text_el(88, 336, "① 城市吊轨 · 陆上悬挂行驶", font="Noto Sans SC", size=15, weight=700, fill="#E8F1FC"),
        # Transition trough window placed cleanly below the upper rail curve so zero beam clash!
        f'  <image href="{data_uri_png(trans_p)}" x="{478 - 16}" y="{464 - 16}" width="{tw_tr}" height="{th_tr}" />',
        text_el(478, 452, "② 过渡槽自动脱轨", font="Noto Sans SC", size=15, weight=700, fill="#8BF3FF"),
        # Stratum 0m / -4m: Huge Photoreal Hydrofoil slicing across K6-B's glowing y=683 waterline!
        f'  <image href="{data_uri_png(hydro_p)}" x="{hx}" y="{hy}" width="{hw}" height="{hh}" />',
        # Underwater lift callout cleanly above the -4m datum line
        '  <polyline points="356,826 404,874 716,874" fill="none" stroke="#5CEBFF" stroke-width="1.6" stroke-opacity="0.88" />',
        *callout_dot(356, 826, "#5CEBFF", "#FFFFFF", bg="#081C36"),
        text_el(414, 854, "③ 水翼压差抬升减阻 · 潮汐能补能", font="Noto Sans SC", size=15, weight=700, fill="#8BF3FF"),
        text_el(414, 898, "前翼与螺旋桨水下展开，抬离水面高速滑行", font="Noto Sans SC", size=14, weight=400, fill="#B8D2EC"),
        # Stage 4: Panoramic sea-view interior window
        f'  <image href="{data_uri_png(inter_p)}" x="{802 - 16}" y="{712 - 16}" width="{tw_in}" height="{th_in}" />',
        text_el(802, 916, "④ 观海客舱 · 单节 40 / 一对 80 人", font="Noto Sans SC", size=14, weight=600, fill="#E4EFFC"),
        # Hero single big metric (10% red focal anchor matching BI)
        text_el(88, 1020, "240", font="Barlow Condensed", size=56, weight=800, fill="#EE4540"),
        text_el(unit_x, 1004, "人 / 小时", font="Noto Sans SC", size=18, weight=700, fill="#FFFFFF"),
        text_el(unit_x, 1028, "每 20 分钟一班 · 无人驾驶自动切换", font="Noto Sans SC", size=14, weight=400, fill="#9BC3EC"),
        # ================= RIGHT 40%: FOGLEAF BIOHUB =================
        f'  <rect x="1256" y="106" width="{widths["idc"] + 26:.1f}" height="30" rx="4" fill="#1F7A61" />',
        text_el(1269, 126, "2024 全国大学生工业设计大赛三等奖", font="Noto Sans SC", size=14, weight=700, fill="#FFFFFF"),
        text_el(1256, 192, "FogLeaf BioHub", font="Outfit", size=44, weight=800, fill="#FFFFFF"),
        text_el(1256, 226, "仿生集雾器 · 建模渲染 · 应对 75% 地表水受污染", font="Noto Sans SC", size=15, weight=500, fill="#96ECC9"),
        # Stratum +18m Canopy: Photoreal F0 FogLeaf hanging seamlessly + K7 Sparrow toes planted right on white saucer lip!
        f'  <image href="{data_uri_png(f0_p)}" x="{fx}" y="{fy}" width="{fw}" height="{fh}" />',
        f'  <image href="{data_uri_png(sparrow_p)}" x="1229" y="549" width="{spw}" height="{sph}" />',
        # Live squirrel & tabby cat planted firmly on K6-B's park stone curb at y≈656!
        f'  <image href="{data_uri_png(sq_p)}" x="1508" y="596" width="{sqw}" height="{sqh}" />',
        f'  <image href="{data_uri_png(cat_p)}" x="1712" y="594" width="{ctw}" height="{cth}" />',
        # Clean right-side canopy explanation beside F0
        text_el(1468, 324, "仿景天多肉环状集雾", font="Noto Sans SC", size=18, weight=700, fill="#FFFFFF"),
        text_el(1468, 356, "叶片环列扩大空气接触面", font="Noto Sans SC", size=15, weight=400, fill="#D3ECE1"),
        text_el(1468, 382, "风力蓄电驱动单向过滤送水", font="Noto Sans SC", size=15, weight=400, fill="#D3ECE1"),
        text_el(1468, 434, "三种城市部署形态", font="Noto Sans SC", size=16, weight=700, fill="#8CE2BE"),
        text_el(1468, 464, "适配树冠鸟类、绿地松鼠与地面流浪猫狗", font="Noto Sans SC", size=14, weight=400, fill="#B9DFCE"),
        # Stratum 0m: Three K8 Oval Deployment Medallions cleanly arranged below the stone curb
        f'  <image href="{data_uri_png(m1_p)}" x="{m_xs[0] - m1w // 2}" y="{m_cy - m1h // 2}" width="{m1w}" height="{m1h}" />',
        text_el(m_xs[0] - widths["m1c"] / 2, 908, "悬挂 · 鸟类", font="Noto Sans SC", size=14, weight=600, fill="#E4F7EE"),
        f'  <image href="{data_uri_png(m2_p)}" x="{m_xs[1] - m2w // 2}" y="{m_cy - m2h // 2}" width="{m2w}" height="{m2h}" />',
        text_el(m_xs[1] - widths["m2c"] / 2, 908, "刺入 · 鸟与松鼠", font="Noto Sans SC", size=14, weight=600, fill="#E4F7EE"),
        f'  <image href="{data_uri_png(m3_p)}" x="{m_xs[2] - m3w // 2}" y="{m_cy - m3h // 2}" width="{m3w}" height="{m3h}" />',
        text_el(m_xs[2] - widths["m3c"] / 2, 908, "摆放 · 流浪猫狗", font="Noto Sans SC", size=14, weight=600, fill="#E4F7EE"),
        # Stratum -4m Underground Sensor & Microclimate Readout floating cleanly below the -4m datum line
        text_el(1248, 972, "传感控水与城市微气候回传", font="Noto Sans SC", size=16, weight=700, fill="#6EF5C8"),
        text_el(1248, 1000, "温湿度传感器控制晨昏集水与正午防蒸发，回传微气候数据", font="Noto Sans SC", size=14, weight=400, fill="#D5EDE3"),
        text_el(1248, 1026, "机身摄像头记录城市动物饮水实况，提升公众保护关注", font="Noto Sans SC", size=14, weight=400, fill="#9DCBB9"),
        *topbar_svg("双国奖 · 海拔横剖", "双国奖 · 02 / 02", widths),
        "</svg>",
    ]

    out = OUT_FIGMA / "P02_获奖产品_国奖双项目.svg"
    out.write_text("\n".join(lines), encoding="utf-8")
    print(f"Generated hi-fi P02: {out.relative_to(ROOT)} ({out.stat().st_size / (1024 * 1024):.2f} MB)")
    return out


if __name__ == "__main__":
    build_svg()
