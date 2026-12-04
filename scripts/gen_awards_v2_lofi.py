#!/usr/bin/env python3
"""阶段 1 低保真生成器（已拍板组合：A1 一根尾羽贯穿全页 + B2 12° 斜切三层海拔横剖）。

特点：
- 100% Figma 安全 SVG（1920×1080、左对齐实测字宽、零 <tspan>、零 <filter>/<mask>、零括号、零画布溢出）。
- 已接入全部真实写实产品图 + 原始 Figma 矢量 BI-VOLADOR LOGO（assets/bi_volador/logo_bivolador.svg）+ 真实草稿文案。
- 虚线槽位标记待作者回传的 10 张 AIGC 素材（S0 / K1 / K3 / K4 / K5 / K7 / K8 / F0 / K2-A / K6-B），收图后无缝切入高保真。
"""
from __future__ import annotations

from pathlib import Path

from awards_lib import (
    ASSETS,
    ROOT,
    bake_cutout_clipped,
    bake_plate,
    bake_porthole,
    callout_dot,
    data_uri_png,
    measure_widths,
    text_el,
    topbar_svg,
)
from brand_vectors import bivolador_logo

OUT_LOFI = ROOT / "out" / "lofi"
IMG_A1 = ROOT / "out" / "img" / "P01_BioNest_lofi"
IMG_B2 = ROOT / "out" / "img" / "P02_National_lofi"


def slot_rect(x: float, y: float, w: float, h: float, code: str, desc: str, accent: str, rx: int = 16) -> list[str]:
    badge_w = max(84.0, len(code) * 10.5 + 24.0)
    return [
        f'  <rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" '
        f'fill="{accent}" fill-opacity="0.09" stroke="{accent}" stroke-opacity="0.72" '
        f'stroke-width="1.8" stroke-dasharray="8 6" />',
        f'  <rect x="{x + 12:.1f}" y="{y + 12:.1f}" width="{badge_w:.1f}" height="24" rx="12" '
        f'fill="{accent}" fill-opacity="0.24" />',
        text_el(x + 22, y + 29, code, font="Outfit", size=14, weight=700, fill=accent, ls=0.5),
        text_el(x + 14, y + 58, desc, font="Noto Sans SC", size=14, weight=500, fill="#DCE6F5"),
    ]


def slot_circle(cx: float, cy: float, r: float, code: str, desc: str, accent: str) -> list[str]:
    return [
        f'  <circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{accent}" fill-opacity="0.10" '
        f'stroke="{accent}" stroke-opacity="0.76" stroke-width="1.8" stroke-dasharray="7 5" />',
        f'  <rect x="{cx - 34:.1f}" y="{cy - 22:.1f}" width="68" height="24" rx="12" fill="{accent}" fill-opacity="0.25" />',
        text_el(cx - 18, cy - 5, code, font="Outfit", size=14, weight=700, fill=accent, ls=0.4),
        text_el(cx - 28, cy + 20, desc, font="Noto Sans SC", size=14, weight=500, fill="#DCE6F5"),
    ]


def build_p01_a1_lofi() -> Path:
    OUT_LOFI.mkdir(parents=True, exist_ok=True)
    IMG_A1.mkdir(parents=True, exist_ok=True)

    # 1. Bake real photoreal assets (zero overflow past 1920x1080)
    pillow_p, px, py, pw, ph, _, _ = bake_cutout_clipped(
        ASSETS / "bionest_pillow" / "hero_pillow_dark_rgba.png",
        IMG_A1 / "pillow_hero.png",
        place_x=890,
        place_y=340,
        tw=1140,
        pad=32,
        sh_dx=-10,
        sh_dy=24,
        sh_blur=26,
        sh_alpha=210,
        rim_tint=(246, 241, 228),
        rim_strength=0.18,
        clip_canvas=True,
        scale=1,
    )
    baby_p, bw, bh = bake_porthole(
        ASSETS / "bionest_pillow" / "baby_sleeping_real.png",
        IMG_A1 / "baby_porthole.png",
        diameter=168,
        ring_rgba=(246, 241, 228, 225),
        ring_width=3,
        scale=1,
    )
    sla_p, sw, sh = bake_porthole(
        ASSETS / "bionest_pillow" / "sla_prototype_hand.png",
        IMG_A1 / "sla_porthole.png",
        diameter=168,
        ring_rgba=(105, 240, 174, 225),
        ring_width=3,
        scale=1,
    )

    widths = measure_widths(
        [
            {"key": "top_right", "text": "BioNest Pillow · 01 / 02", "font": "Noto Sans SC", "size": 14, "weight": 400},
            {"key": "badge", "text": "RED DOT WINNER 2026", "font": "Outfit", "size": 14, "weight": 700, "ls": 1.2},
        ],
        IMG_A1,
    )
    badge_w = widths["badge"] + 28.0

    lines: list[str] = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" viewBox="0 0 1920 1080">',
        "  <defs>",
        '    <linearGradient id="bgA1" x1="0" y1="0" x2="1" y2="1">',
        '      <stop offset="0%" stop-color="#111634" />',
        '      <stop offset="55%" stop-color="#0D1128" />',
        '      <stop offset="100%" stop-color="#090D1F" />',
        "    </linearGradient>",
        '    <linearGradient id="ribA1" x1="0" y1="0" x2="1" y2="0.6">',
        '      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.95" />',
        '      <stop offset="50%" stop-color="#B9F2D0" stop-opacity="0.88" />',
        '      <stop offset="100%" stop-color="#F6F1E4" stop-opacity="0.92" />',
        "    </linearGradient>",
        '    <radialGradient id="moonA1" cx="50%" cy="50%" r="50%">',
        '      <stop offset="0%" stop-color="#FFF5D9" stop-opacity="0.92" />',
        '      <stop offset="55%" stop-color="#F6E2B3" stop-opacity="0.42" />',
        '      <stop offset="100%" stop-color="#111634" stop-opacity="0" />',
        "    </radialGradient>",
        "  </defs>",
        '  <rect width="1920" height="1080" fill="url(#bgA1)" />',
        # BG: Moon + giant nest back bowl placeholder (to be replaced by K2-A plate)
        '  <circle cx="1460" cy="240" r="240" fill="url(#moonA1)" />',
        '  <circle cx="1460" cy="240" r="134" fill="#F8EED4" fill-opacity="0.88" />',
        '  <path d="M 960 640 C 1020 420, 1780 390, 1920 560 L 1920 820 C 1700 940, 1120 930, 960 640 Z" '
        'fill="#2A4D3E" fill-opacity="0.46" stroke="#8FBFA0" stroke-opacity="0.48" stroke-width="2" stroke-dasharray="10 6" />',
        text_el(1588, 438, "K2-A 后景底板 · 巨月与巢后壁", font="Noto Sans SC", size=14, weight=600, fill="#8FBFA0"),
        # Twig + sweeping dual vector tail ribbons
        '  <path d="M 0 210 Q 150 230 330 278" fill="none" stroke="#2D3C5C" stroke-width="14" stroke-linecap="round" />',
        '  <path d="M 225 268 C 110 470, 390 480, 560 400 C 760 305, 810 540, 880 655 C 970 800, 1270 925, 1680 860" '
        'fill="none" stroke="url(#ribA1)" stroke-width="12" stroke-linecap="round" />',
        '  <path d="M 238 278 C 165 430, 360 440, 555 430 C 740 420, 745 640, 900 745 C 1060 855, 1360 950, 1800 845" '
        'fill="none" stroke="#8FBFA0" stroke-opacity="0.58" stroke-width="5" stroke-linecap="round" />',
        # MG: Real photoreal 3D BioNest Pillow (clipped cleanly at x=1920)
        f'  <image href="{data_uri_png(pillow_p)}" x="{px}" y="{py}" width="{pw}" height="{ph}" />',
        # FG: Nest front lip overlapping lower rim of pillow (to be replaced by K3-lip cutout)
        '  <path d="M 945 730 C 1180 910, 1670 920, 1920 775 L 1920 885 C 1660 995, 1160 985, 935 795 Z" '
        'fill="#5E9174" fill-opacity="0.44" stroke="#8FBFA0" stroke-width="2" stroke-dasharray="8 6" />',
        text_el(1485, 896, "K3 巢前沿前景层 · 压枕底真遮挡", font="Noto Sans SC", size=14, weight=600, fill="#B9F2D0"),
    ]

    # IP Bird + Problem vignette + Problem copy
    lines.extend(slot_rect(128, 124, 210, 178, "K1 寿带鸟", "栖枝 · 尾羽接丝带", "#69F0AE", rx=20))
    lines.extend(slot_rect(396, 124, 265, 154, "K4 痛点", "软枕塌陷 / 不可洗", "#FFB45E", rx=18))
    lines.extend([
        text_el(688, 152, "01 痛点洞察", font="Noto Sans SC", size=15, weight=700, fill="#FFB45E"),
        text_el(688, 182, "1 岁以上婴幼儿枕偏软易塌，包裹不足易惊醒", font="Noto Sans SC", size=16, weight=500, fill="#EAEFF7"),
        text_el(688, 210, "内芯不可水洗，长期积存汗渍、奶渍与螨虫", font="Noto Sans SC", size=16, weight=400, fill="#B7C5DB"),
    ])

    # Three biomimetic stations along the tail ribbon
    lines.extend(slot_circle(514, 404, 62, "K3a", "鸟巢", "#8FBFA0"))
    lines.extend([
        text_el(440, 494, "① 寿带鸟巢", font="Noto Sans SC", size=16, weight=700, fill="#FFFFFF"),
        text_el(440, 518, "地衣与羽毛交织回弹", font="Noto Sans SC", size=14, weight=400, fill="#B7C5DB"),
    ])
    lines.extend(slot_circle(729, 519, 62, "K3b", "地衣", "#8FBFA0"))
    lines.extend([
        text_el(656, 608, "② 四瓣地衣", font="Noto Sans SC", size=16, weight=700, fill="#FFFFFF"),
        text_el(656, 632, "提取四瓣生长纹理", font="Noto Sans SC", size=14, weight=400, fill="#B7C5DB"),
    ])
    lines.extend(slot_circle(832, 696, 62, "K3c", "晶格", "#69F0AE"))
    lines.extend([
        text_el(760, 785, "③ 四瓣晶格", font="Noto Sans SC", size=16, weight=700, fill="#FFFFFF"),
        text_el(760, 809, "转成 3D 打印弹性单元", font="Noto Sans SC", size=14, weight=400, fill="#B7C5DB"),
    ])

    # Callout leader lines on hero pillow (zero overlap!)
    lines.extend([
        '  <polyline points="1265,505 1185,295 985,295" fill="none" stroke="#EAEFF7" stroke-width="1.6" stroke-opacity="0.85" />',
        *callout_dot(1265, 505, "#EAEFF7", "#FFFFFF"),
        text_el(985, 270, "头窝细密承托", font="Noto Sans SC", size=16, weight=700, fill="#FFFFFF"),
        text_el(985, 290, "仰睡贴合 0.5–1 cm", font="Noto Sans SC", size=14, weight=400, fill="#B8C7DD"),
        '  <polyline points="1715,515 1755,345 1625,345" fill="none" stroke="#EAEFF7" stroke-width="1.6" stroke-opacity="0.85" />',
        *callout_dot(1715, 515, "#EAEFF7", "#FFFFFF"),
        text_el(1625, 320, "两翼舒展包裹", font="Noto Sans SC", size=16, weight=700, fill="#FFFFFF"),
        text_el(1625, 340, "侧睡承托 2–3 cm", font="Noto Sans SC", size=14, weight=400, fill="#B8C7DD"),
        '  <polyline points="1135,650 1025,430 865,430" fill="none" stroke="#E30613" stroke-width="1.8" stroke-opacity="0.92" />',
        *callout_dot(1135, 650, "#E30613", "#FF4D57"),
        text_el(865, 405, "角蛋白 3D 晶格", font="Noto Sans SC", size=16, weight=700, fill="#FFFFFF"),
        text_el(865, 425, "整枕机洗 · 高透气", font="Noto Sans SC", size=14, weight=400, fill="#F3B2B6"),
    ])

    # Two circular real-photo validation portholes riding the bottom ribbon
    lines.extend([
        f'  <image href="{data_uri_png(baby_p)}" x="{1095 - bw // 2}" y="{916 - bh // 2}" width="{bw}" height="{bh}" />',
        text_el(1010, 1034, "真实睡姿 · 1 岁以上婴幼儿", font="Noto Sans SC", size=14, weight=500, fill="#D7E2F0"),
        f'  <image href="{data_uri_png(sla_p)}" x="{1315 - sw // 2}" y="{916 - sh // 2}" width="{sw}" height="{sh}" />',
        text_el(1224, 1034, "光固化 SLA 晶格切片实拍", font="Noto Sans SC", size=14, weight=500, fill="#D7E2F0"),
    ])

    # Lower-left calm editorial title block + Red Dot crimson focal anchor
    lines.extend([
        f'  <rect x="88" y="702" width="{badge_w:.1f}" height="34" rx="4" fill="#E30613" />',
        text_el(102, 724, "RED DOT WINNER 2026", font="Outfit", size=14, weight=700, fill="#FFFFFF", ls=1.2),
        text_el(88, 808, "BioNest Pillow", font="Outfit", size=66, weight=800, fill="#FFFFFF", ls=-1.0),
        text_el(88, 854, "3D 打印仿生婴幼儿枕", font="Noto Sans SC", size=24, weight=600, fill="#DCE6F5"),
        text_el(88, 892, "愉悦家纺产学研项目 · 两人组", font="Noto Sans SC", size=17, weight=400, fill="#9BA8BF"),
    ])

    lines.extend(topbar_svg("BioNest Pillow", "BioNest Pillow · 01 / 02", widths))
    lines.append("</svg>")

    out = OUT_LOFI / "P01_获奖产品_BioNest_lofi.svg"
    out.write_text("\n".join(lines), encoding="utf-8")
    return out


def build_p02_b2_lofi() -> Path:
    OUT_LOFI.mkdir(parents=True, exist_ok=True)
    IMG_B2.mkdir(parents=True, exist_ok=True)

    # Bake real photoreal assets for B2 (zero canvas overflow)
    mono_p, mx, my, mw, mh, _, _ = bake_cutout_clipped(
        ASSETS / "bi_volador" / "model_monorail_alpha.png",
        IMG_B2 / "mono.png",
        place_x=105,
        place_y=340,
        tw=335,
        pad=24,
        sh_alpha=150,
        rim_tint=(135, 200, 255),
        rim_strength=0.14,
        clip_canvas=True,
        scale=1,
    )
    hydro_p, hx, hy, hw, hh, _, _ = bake_cutout_clipped(
        ASSETS / "bi_volador" / "model_hydrofoil_alpha.png",
        IMG_B2 / "hydro.png",
        place_x=60,
        place_y=510,
        tw=730,
        pad=32,
        sh_alpha=185,
        rim_tint=(100, 210, 255),
        rim_strength=0.18,
        clip_canvas=True,
        scale=1,
    )
    trans_p, tw_tr, th_tr = bake_plate(
        ASSETS / "bi_volador" / "scene_transition_nb.png",
        IMG_B2 / "trans.png",
        tw=215,
        th=160,
        radius=12,
        pad=16,
        scale=1,
    )
    inter_p, tw_in, th_in = bake_plate(
        ASSETS / "bi_volador" / "scene_interior_nb.png",
        IMG_B2 / "inter.png",
        tw=245,
        th=182,
        radius=12,
        pad=16,
        scale=1,
    )
    fog_p, tw_fg, th_fg = bake_plate(
        ASSETS / "fogleaf_biohub" / "hero_fogleaf_nb.png",
        IMG_B2 / "fog_temp.png",
        tw=185,
        th=292,
        x_bias=0.72,
        y_bias=0.45,
        radius=14,
        pad=16,
        border_rgba=(143, 191, 160, 120),
        scale=1,
    )

    widths = measure_widths(
        [
            {"key": "top_right", "text": "双国奖 · 02 / 02", "font": "Noto Sans SC", "size": 14, "weight": 400},
            {"key": "ncda", "text": "NCDA 2024 全国二等奖", "font": "Noto Sans SC", "size": 14, "weight": 700},
            {"key": "idc", "text": "2024 全国大学生工业设计大赛三等奖", "font": "Noto Sans SC", "size": 14, "weight": 700},
            {"key": "num240", "text": "240", "font": "Barlow Condensed", "size": 52, "weight": 800},
            {"key": "alt1", "text": "+18m 空中轨 / 树冠层", "font": "Noto Sans SC", "size": 14, "weight=600": 600, "weight": 600},
            {"key": "alt2", "text": "0m 海平面 / 绿地层", "font": "Noto Sans SC", "size": 14, "weight": 600},
            {"key": "alt3", "text": "-4m 水翼升力 / 传感云", "font": "Noto Sans SC", "size": 14, "weight": 600},
        ],
        IMG_B2,
    )

    biv_svg, biv_w, _ = bivolador_logo(88, 156, 98, variant="dark")
    sub_x = 88.0 + biv_w + 28.0
    unit_x = 88.0 + widths["num240"] + 16.0

    lines: list[str] = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" viewBox="0 0 1920 1080">',
        "  <defs>",
        '    <linearGradient id="leftB2" x1="0" y1="0" x2="0" y2="1">',
        '      <stop offset="0%" stop-color="#0E2046" />',
        '      <stop offset="56%" stop-color="#0B1836" />',
        '      <stop offset="57%" stop-color="#06203B" />',
        '      <stop offset="100%" stop-color="#041122" />',
        "    </linearGradient>",
        '    <linearGradient id="rightB2" x1="0" y1="0" x2="0" y2="1">',
        '      <stop offset="0%" stop-color="#112E28" />',
        '      <stop offset="56%" stop-color="#0C221D" />',
        '      <stop offset="57%" stop-color="#121F1A" />',
        '      <stop offset="100%" stop-color="#09110E" />',
        "    </linearGradient>",
        "  </defs>",
        '  <rect width="1920" height="1080" fill="#041122" />',
        # 12-degree diagonal dual-world split (to be replaced by K6-B plate)
        '  <polygon points="0,74 1215,74 1095,1080 0,1080" fill="url(#leftB2)" />',
        '  <polygon points="1215,74 1920,74 1920,1080 1095,1080" fill="url(#rightB2)" />',
        # 3 shared horizontal altitude strata lines spanning BOTH worlds
        '  <line x1="88" y1="420" x2="1832" y2="420" stroke="#FFFFFF" stroke-opacity="0.18" stroke-dasharray="4 6" />',
        '  <line x1="88" y1="680" x2="1832" y2="680" stroke="#45D0FF" stroke-opacity="0.55" stroke-width="2" />',
        '  <line x1="88" y1="920" x2="1832" y2="920" stroke="#8FBFA0" stroke-opacity="0.24" stroke-dasharray="4 6" />',
        '  <line x1="1215" y1="74" x2="1095" y2="1080" stroke="#FFFFFF" stroke-opacity="0.52" stroke-width="2.2" />',
        # Altitude axis badges along diagonal divider
        f'  <rect x="1092" y="405" width="{widths["alt1"] + 24:.1f}" height="28" rx="4" fill="#1A2945" />',
        text_el(1104, 424, "+18m 空中轨 / 树冠层", font="Noto Sans SC", size=14, weight=600, fill="#DCE6F5"),
        f'  <rect x="1068" y="665" width="{widths["alt2"] + 24:.1f}" height="28" rx="4" fill="#123C59" />',
        text_el(1080, 684, "0m 海平面 / 绿地层", font="Noto Sans SC", size=14, weight=600, fill="#7FE2FF"),
        f'  <rect x="1036" y="905" width="{widths["alt3"] + 24:.1f}" height="28" rx="4" fill="#16332D" />',
        text_el(1048, 924, "-4m 水翼升力 / 传感云", font="Noto Sans SC", size=14, weight=600, fill="#8FBFA0"),
        # LEFT 60%: BI-VOLADOR with exact original Figma vector logo
        f'  <rect x="88" y="110" width="{widths["ncda"] + 26:.1f}" height="30" rx="4" fill="#2855C7" />',
        text_el(101, 130, "NCDA 2024 全国二等奖", font="Noto Sans SC", size=14, weight=700, fill="#FFFFFF"),
        biv_svg,
        text_el(sub_x, 190, "水陆无缝衔接的跨岛快线", font="Noto Sans SC", size=22, weight=700, fill="#FFFFFF"),
        text_el(sub_x, 220, "主要设计推进 · 建模渲染", font="Noto Sans SC", size=15, weight=500, fill="#95BCEB"),
        text_el(sub_x, 246, "解决轨船换乘与跨海建桥高成本", font="Noto Sans SC", size=15, weight=400, fill="#B7C8E0"),
    ]

    # Flying fish logo derivation slot
    lines.extend(slot_rect(760, 145, 320, 130, "K5 飞鱼推演", "破浪跃空 → 三段速度线", "#45D0FF", rx=14))

    # +18m Monorail + transition + 0m Hydrofoil + underwater cutaway + interior + 240 metric
    lines.extend([
        '  <line x1="88" y1="420" x2="540" y2="420" stroke="#90C7F7" stroke-width="7" stroke-opacity="0.62" />',
        '  <path d="M 540 420 Q 655 425 715 680" fill="none" stroke="#90C7F7" stroke-width="6" stroke-dasharray="8 6" />',
        f'  <image href="{data_uri_png(mono_p)}" x="{mx}" y="{my}" width="{mw}" height="{mh}" />',
        text_el(105, 342, "① 城市吊轨 · 陆上悬挂行驶", font="Noto Sans SC", size=14, weight=700, fill="#DCE6F5"),
        f'  <image href="{data_uri_png(trans_p)}" x="{590 - 16}" y="{458 - 16}" width="{tw_tr}" height="{th_tr}" />',
        text_el(590, 444, "② 过渡槽自动脱轨", font="Noto Sans SC", size=14, weight=700, fill="#7FE2FF"),
        f'  <image href="{data_uri_png(hydro_p)}" x="{hx}" y="{hy}" width="{hw}" height="{hh}" />',
        f'  <image href="{data_uri_png(inter_p)}" x="{780 - 16}" y="{710 - 16}" width="{tw_in}" height="{th_in}" />',
        text_el(780, 916, "④ 观海客舱 · 单节 40 / 一对 80 人", font="Noto Sans SC", size=14, weight=600, fill="#DCE6F5"),
        text_el(88, 1020, "240", font="Barlow Condensed", size=52, weight=800, fill="#EE4540"),
        text_el(unit_x, 1006, "人 / 小时", font="Noto Sans SC", size=18, weight=700, fill="#FFFFFF"),
        text_el(unit_x, 1028, "每 20 分钟一班 · 无人驾驶自动切换", font="Noto Sans SC", size=14, weight=400, fill="#95BCEB"),
    ])
    lines.extend(slot_rect(420, 885, 345, 96, "K6-B 水下剖面", "水翼升力流线 · 螺旋桨 · 潮汐能", "#2EC4E6", rx=14))

    # RIGHT 40%: FogLeaf BioHub aligned to exact same 3 altitudes
    lines.extend([
        f'  <rect x="1270" y="110" width="{widths["idc"] + 26:.1f}" height="30" rx="4" fill="#1E6F5C" />',
        text_el(1283, 130, "2024 全国大学生工业设计大赛三等奖", font="Noto Sans SC", size=14, weight=700, fill="#FFFFFF"),
        text_el(1270, 194, "FogLeaf BioHub", font="Outfit", size=42, weight=800, fill="#FFFFFF"),
        text_el(1270, 226, "仿生集雾器 · 建模渲染 · 应对 75% 地表水污染", font="Noto Sans SC", size=15, weight=500, fill="#8FBFA0"),
        f'  <image href="{data_uri_png(fog_p)}" x="{1310 - 16}" y="{295 - 16}" width="{tw_fg}" height="{th_fg}" />',
        text_el(1515, 342, "树冠 · 悬挂式", font="Noto Sans SC", size=16, weight=700, fill="#FFFFFF"),
        text_el(1515, 368, "仿多肉叶片环列迎雾 · F0 写实替换", font="Noto Sans SC", size=14, weight=400, fill="#B8D8C8"),
        text_el(1515, 392, "风力蓄电 · 单向过滤送水", font="Noto Sans SC", size=14, weight=400, fill="#B8D8C8"),
    ])
    lines.extend(slot_rect(1515, 430, 317, 135, "K7 麻雀 IP", "悬枝饮水 + 雾滴凝聚", "#8FBFA0", rx=14))
    lines.extend(slot_rect(1265, 698, 272, 172, "K8b 刺入式", "城市绿地 · 鸽子与松鼠 IP", "#8FBFA0", rx=14))
    lines.extend(slot_rect(1558, 698, 274, 172, "K8c 摆放式", "公园地面 · 流浪猫狗 IP", "#8FBFA0", rx=14))
    lines.extend(slot_rect(1235, 938, 597, 92, "K6-B 传感回传层", "温湿度传感晨昏集水与正午防蒸发 · 回传微气候数据", "#69F0AE", rx=14))

    lines.extend(topbar_svg("双国奖 · 海拔横剖", "双国奖 · 02 / 02", widths))
    lines.append("</svg>")

    out = OUT_LOFI / "P02_获奖产品_国奖双项目_lofi.svg"
    out.write_text("\n".join(lines), encoding="utf-8")
    return out


def main() -> None:
    p1 = build_p01_a1_lofi()
    p2 = build_p02_b2_lofi()
    print(f"Generated lofi P01: {p1.relative_to(ROOT)} ({p1.stat().st_size / 1024:.0f} KB)")
    print(f"Generated lofi P02: {p2.relative_to(ROOT)} ({p2.stat().st_size / 1024:.0f} KB)")


if __name__ == "__main__":
    main()
