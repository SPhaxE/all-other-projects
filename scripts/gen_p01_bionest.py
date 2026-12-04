#!/usr/bin/env python3
"""生成 P01 · BioNest Pillow 整页（拍板方案 A1 · 一根尾羽贯穿全页，1920×1080，100% Figma 安全 SVG）。

空间与美学结构（IP 插画 × 写实产品，前中后三景 + 6:3:1）：
- 后景 BG：作者定稿 Kurzgesagt 风格 K2-A 夜景底板（深靛蓝 #15183B、发光暖月、发光地衣鸟巢后壁与悬浮孢子）；
  平滑去除原底板左上裸枝以便接入 K1 寿带鸟所栖统一直枝，避免双枝打架。
- 中景 MG：右侧 60% 破框写实 3D BioNest Pillow（右缘精确裁齐 x=1920 防 Figma 溢出），预烘焙暖月边缘光与巢内接触影，
  真实落入地衣鸟巢剖面中，配 3 条结构标注引线（含 1 条红点正红焦点引线 + 机洗透气微件 K3_flow）。
- 前景 FG：左上 K1 寿带鸟 IP 栖枝，双条矢量丝带从鸟尾无缝延伸一笔贯穿全页，依次串起「① 寿带鸟巢 → ② 四瓣地衣 → ③ 四瓣晶格」
  三枚无框微件，再由巨型地衣巢前沿 K3_nest_lip 直接压覆枕头下缘形成真实前后遮挡，尾端串起婴儿睡姿实拍与 SLA 切片两枚圆形实拍舷窗；
  左上排布 K4 软枕塌陷痛点小场景与洞察文案，左下大留白安放红点 2026 标题块。
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from awards_lib import (
    ASSETS,
    ROOT,
    bake_cutout_clipped,
    bake_porthole,
    callout_dot,
    data_uri_png,
    measure_widths,
    quantize_png,
    text_el,
    topbar_svg,
)

IP = ASSETS / "ip"
OUT_FIGMA = ROOT / "out" / "figma"
OUT_IMG = ROOT / "out" / "img" / "P01_获奖产品_BioNest"


def bake_k2a_plate(dest: Path) -> Path:
    """准备 K2-A 1920×1080 夜景底板：平滑抹除左上孤立裸枝（让位给 K1 寿带鸟的统一树枝），加极轻顶栏压暗，并优化体积。"""
    im = Image.open(IP / "K2A_plate_1920.png").convert("RGB")
    arr = np.array(im, dtype=np.float32)

    # 采样左上纯背景色（避开裸枝）平滑柔化盖掉原图 x=0..365, y=160..345 的裸枝
    bg_col = np.median(arr[30:130, 30:220].reshape(-1, 3), axis=0)
    mask = Image.new("L", (1920, 1080), 0)
    ImageDraw.Draw(mask).polygon([(0, 155), (370, 165), (365, 345), (0, 335)], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(radius=18))
    m = (np.array(mask, dtype=np.float32) / 255.0)[:, :, None]
    arr = arr * (1.0 - m) + bg_col[None, None, :] * m

    # 顶部 0..84px 轻微压深 14%，让顶栏文字与前 52 页保持统一阅读清晰度
    yy = np.arange(1080, dtype=np.float32)[:, None]
    top_fade = np.clip((92.0 - yy) / 92.0, 0.0, 1.0) * 0.16
    top_col = np.array([12.0, 15.0, 38.0], dtype=np.float32)[None, None, :]
    arr = arr * (1.0 - top_fade[:, :, None]) + top_col * top_fade[:, :, None]

    clean = Image.fromarray(np.clip(arr, 0, 255).round().astype(np.uint8), mode="RGB")
    # 保持 24-bit 无损 RGB PNG，彻底消除月亮光晕 256 色阶梯带
    clean.save(dest, format="PNG", optimize=True)
    return dest


def bake_sprite(
    src: Path,
    dest: Path,
    tw: int,
    *,
    pad: int = 18,
    glow_rgba: tuple[int, int, int, int] | None = None,
    glow_blur: int = 18,
    sh_dy: int = 10,
    sh_blur: int = 14,
    sh_alpha: int = 130,
    scale: int = 2,
    quantize: bool = True,
) -> tuple[Path, int, int, int, int]:
    """烘焙透明 IP 精灵（可选背景柔光晕 + 柔和投影），返回 (path, lw, lh, tw, th)。"""
    im_orig = Image.open(src).convert("RGBA")
    th = int(round(tw * im_orig.height / im_orig.width))
    rw, rh = tw * scale, th * scale
    im = im_orig.resize((rw, rh), Image.Resampling.LANCZOS)

    sp = pad * scale
    cw, ch = rw + sp * 2, rh + sp * 2
    canvas = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))

    if glow_rgba is not None and glow_rgba[3] > 0:
        gl = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        gr = min(rw, rh) * 0.46
        cx, cy = cw * 0.5, ch * 0.5
        ImageDraw.Draw(gl).ellipse([cx - gr, cy - gr, cx + gr, cy + gr], fill=glow_rgba)
        gl = gl.filter(ImageFilter.GaussianBlur(glow_blur * scale))
        canvas.alpha_composite(gl)

    if sh_alpha > 0:
        a = im.split()[3]
        sh = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        solid = Image.new("RGBA", (rw, rh), (6, 9, 24, 255))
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


def build_svg() -> Path:
    OUT_FIGMA.mkdir(parents=True, exist_ok=True)
    OUT_IMG.mkdir(parents=True, exist_ok=True)
    for f in OUT_IMG.glob("*.png"):
        f.unlink()

    # 1. Background plate (K2-A lossless 24-bit RGB for silky smooth moon halo)
    bg_p = bake_k2a_plate(OUT_IMG / "bg_k2a.png")

    # 2. Hero Photoreal 3D BioNest Pillow nestled inside K2-A's glowing bird nest (right edge clipped at 1920)
    pillow_p, px, py, pw, ph, _, _ = bake_cutout_clipped(
        ASSETS / "bionest_pillow" / "hero_pillow_dark_rgba.png",
        OUT_IMG / "hero_pillow.png",
        place_x=925,
        place_y=368,
        tw=1080,
        pad=32,
        sh_dx=-8,
        sh_dy=24,
        sh_blur=28,
        sh_alpha=215,
        rim_tint=(255, 244, 214),
        rim_strength=0.22,
        clip_canvas=True,
        scale=2,
    )

    # 3. Foreground Giant Lichen Nest Front Lip overlapping bottom edge of pillow (real FG occlusion!)
    lip_p, lx, ly, lw_lip, lh_lip, _, _ = bake_cutout_clipped(
        IP / "K3_nest_lip.png",
        OUT_IMG / "fg_nest_lip.png",
        place_x=905,
        place_y=662,
        tw=1048,
        pad=24,
        sh_dx=0,
        sh_dy=18,
        sh_blur=20,
        sh_alpha=175,
        clip_canvas=True,
        scale=2,
    )
    # 扁平插画前景巢沿做 256 色无损边缘量化，单图由 1.8 MB 压至 ~260 KB，确保两页合并原体积 ≤ 13.5 MB 进单包
    quantize_png(Image.open(lip_p), lip_p, colors=256)

    # 4. Bird IP perched top-left (generous pad so shadow never clips at sprite edge)
    bird_p, bw_bird, bh_bird, _, _ = bake_sprite(
        IP / "K1_bird_perched.png",
        OUT_IMG / "ip_bird.png",
        tw=212,
        pad=28,
        sh_dy=8,
        sh_blur=14,
        sh_alpha=105,
        scale=2,
        quantize=True,
    )

    # 5. Problem vignette K4 (floating frameless with generous shadow padding!)
    prob_p, pw_prob, ph_prob, _, _ = bake_sprite(
        IP / "K4_problem_baby.png",
        OUT_IMG / "ip_problem.png",
        tw=242,
        pad=34,
        sh_dy=10,
        sh_blur=14,
        sh_alpha=115,
        scale=2,
        quantize=True,
    )

    # 6. Three Biomimetic Stations + Wash/Air Micro Icon
    s1_p, s1w, s1h, _, _ = bake_sprite(
        IP / "K3_nest.png",
        OUT_IMG / "ip_s1_nest.png",
        tw=128,
        pad=32,
        glow_rgba=(120, 230, 185, 58),
        glow_blur=18,
        sh_alpha=95,
        scale=2,
    )
    s2_p, s2w, s2h, _, _ = bake_sprite(
        IP / "K3_lichen.png",
        OUT_IMG / "ip_s2_lichen.png",
        tw=110,
        pad=32,
        glow_rgba=(125, 232, 188, 62),
        glow_blur=18,
        sh_alpha=95,
        scale=2,
    )
    s3_p, s3w, s3h, _, _ = bake_sprite(
        IP / "K3_lattice_unit.png",
        OUT_IMG / "ip_s3_lattice.png",
        tw=108,
        pad=32,
        glow_rgba=(91, 245, 208, 68),
        glow_blur=20,
        sh_alpha=100,
        scale=2,
    )
    flow_p, fw_fl, fh_fl, _, _ = bake_sprite(
        IP / "K3_flow.png",
        OUT_IMG / "ip_flow.png",
        tw=68,
        pad=18,
        glow_rgba=(80, 235, 225, 54),
        glow_blur=12,
        sh_alpha=85,
        scale=2,
    )

    # 7. Two Real-Photo Validation Portholes (NEVER AI-redrawn!)
    baby_p, bw_baby, bh_baby = bake_porthole(
        ASSETS / "bionest_pillow" / "baby_sleeping_real.png",
        OUT_IMG / "real_baby_porthole.png",
        diameter=166,
        ring_rgba=(246, 238, 217, 235),
        ring_width=3,
        sh_alpha=195,
        scale=2,
    )
    sla_p, sw_sla, sh_sla = bake_porthole(
        ASSETS / "bionest_pillow" / "sla_prototype_hand.png",
        OUT_IMG / "real_sla_porthole.png",
        diameter=166,
        ring_rgba=(91, 245, 208, 235),
        ring_width=3,
        sh_alpha=195,
        scale=2,
    )

    # Measure widths via Chromium for exact 100% left-aligned layout
    widths = measure_widths(
        [
            {"key": "top_right", "text": "BioNest Pillow · 01 / 02", "font": "Noto Sans SC", "size": 14, "weight": 400},
            {"key": "badge", "text": "RED DOT WINNER 2026", "font": "Outfit", "size": 14, "weight": 700, "ls": 1.4},
            {"key": "c_baby", "text": "真实睡姿 · 1 岁以上婴幼儿", "font": "Noto Sans SC", "size": 14, "weight": 500},
            {"key": "c_sla", "text": "光固化 SLA 晶格切片实拍", "font": "Noto Sans SC", "size": 14, "weight": 500},
        ],
        OUT_IMG,
    )
    badge_w = widths["badge"] + 30.0

    # Bird sprite with pad=28: keep content box identical (x=[108..320], y=[124..471]) -> top-left at (80, 96)
    bird_x, bird_y = 80, 96
    baby_cx, baby_cy = 1042, 916
    sla_cx, sla_cy = 1270, 916

    lines: list[str] = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" viewBox="0 0 1920 1080">',
        "  <defs>",
        '    <linearGradient id="ribMain" x1="0" y1="0" x2="1" y2="0.45">',
        '      <stop offset="0%" stop-color="#CDD9EC" stop-opacity="0.98" />',
        '      <stop offset="28%" stop-color="#EAF7F3" stop-opacity="0.92" />',
        '      <stop offset="68%" stop-color="#76F2D4" stop-opacity="0.78" />',
        '      <stop offset="100%" stop-color="#F6EED9" stop-opacity="0.88" />',
        "    </linearGradient>",
        '    <linearGradient id="ribSub" x1="0" y1="0" x2="1" y2="0.55">',
        '      <stop offset="0%" stop-color="#C7D5EA" stop-opacity="0.95" />',
        '      <stop offset="45%" stop-color="#87DFC3" stop-opacity="0.68" />',
        '      <stop offset="100%" stop-color="#60E8CC" stop-opacity="0.52" />',
        "    </linearGradient>",
        "  </defs>",
        # Layer 0: Full-bleed K2-A plate
        f'  <image href="{data_uri_png(bg_p)}" x="0" y="0" width="1920" height="1080" />',
        # Seamless branch extension from x=0 meeting K1 bird's dark twig
        '  <path d="M 0 336 Q 60 318 118 295" fill="none" stroke="#1E2740" stroke-width="11" stroke-linecap="round" />',
        # Layer 1: Dual sweeping vector tail ribbons tangent-matched directly onto K1 bird's two tail tips!
        '  <path d="M 254 434 C 306 488, 386 410, 468 416 C 556 424, 594 494, 650 534 C 718 582, 738 648, 772 708 '
        'C 824 800, 916 882, 1042 914 C 1220 960, 1525 975, 1895 885" '
        'fill="none" stroke="url(#ribMain)" stroke-width="10.5" stroke-linecap="round" />',
        '  <path d="M 192 454 C 242 528, 376 486, 465 446 C 562 402, 578 525, 646 576 C 724 634, 728 730, 818 814 '
        'C 924 912, 1140 982, 1460 976 C 1645 972, 1790 936, 1915 898" '
        'fill="none" stroke="url(#ribSub)" stroke-width="6.0" stroke-linecap="round" />',
        # Layer 2: Hero Photoreal 3D BioNest Pillow nestled inside K2-A's glowing dark nest bowl
        f'  <image href="{data_uri_png(pillow_p)}" x="{px}" y="{py}" width="{pw}" height="{ph}" />',
        # Layer 3: Foreground Giant Lichen Nest Front Lip overlapping lower rim of pillow (true FG occlusion!)
        f'  <image href="{data_uri_png(lip_p)}" x="{lx}" y="{ly}" width="{lw_lip}" height="{lh_lip}" />',
        # Layer 4: Foreground Bird IP, Problem Vignette, 3 Biomimetic Stations, Callouts, Real Photo Portholes, Title
        f'  <image href="{data_uri_png(bird_p)}" x="{bird_x}" y="{bird_y}" width="{bw_bird}" height="{bh_bird}" />',
        f'  <image href="{data_uri_png(prob_p)}" x="354" y="88" width="{pw_prob}" height="{ph_prob}" />',
        # 01 Problem Insight copy beside K4
        text_el(664, 150, "01 痛点洞察", font="Noto Sans SC", size=15, weight=700, fill="#F5B24E"),
        text_el(664, 182, "1 岁以上婴幼儿枕偏软易塌，包裹不足易惊醒", font="Noto Sans SC", size=16, weight=500, fill="#F0F4FA"),
        text_el(664, 210, "内芯不可水洗，长期积存汗渍、奶渍与螨虫", font="Noto Sans SC", size=16, weight=400, fill="#B2C1DA"),
        # Station 1: Bird Nest
        f'  <image href="{data_uri_png(s1_p)}" x="{468 - s1w // 2}" y="{406 - s1h // 2}" width="{s1w}" height="{s1h}" />',
        text_el(404, 488, "① 寿带鸟巢", font="Noto Sans SC", size=16, weight=700, fill="#FFFFFF"),
        text_el(404, 512, "地衣与羽毛交织回弹", font="Noto Sans SC", size=14, weight=400, fill="#B2C1DA"),
        # Station 2: Four-lobed Lichen
        f'  <image href="{data_uri_png(s2_p)}" x="{642 - s2w // 2}" y="{526 - s2h // 2}" width="{s2w}" height="{s2h}" />',
        text_el(582, 616, "② 四瓣地衣", font="Noto Sans SC", size=16, weight=700, fill="#FFFFFF"),
        text_el(582, 640, "提取四瓣生长纹理", font="Noto Sans SC", size=14, weight=400, fill="#B2C1DA"),
        # Station 3: Four-lobed Lattice Unit
        f'  <image href="{data_uri_png(s3_p)}" x="{766 - s3w // 2}" y="{696 - s3h // 2}" width="{s3w}" height="{s3h}" />',
        text_el(696, 784, "③ 四瓣晶格", font="Noto Sans SC", size=16, weight=700, fill="#FFFFFF"),
        text_el(696, 808, "转成 3D 打印弹性单元", font="Noto Sans SC", size=14, weight=400, fill="#B2C1DA"),
        # Crisp Callout Leader Lines on Hero Pillow (zero moon overlap!)
        '  <polyline points="1340,518 1218,296 1018,296" fill="none" stroke="#E8EFF8" stroke-width="1.6" stroke-opacity="0.86" />',
        *callout_dot(1340, 518, "#E8EFF8", "#FFFFFF", bg="#15183B"),
        text_el(1018, 270, "头窝细密承托", font="Noto Sans SC", size=16, weight=700, fill="#FFFFFF"),
        text_el(1018, 290, "仰睡贴合 0.5–1 cm", font="Noto Sans SC", size=14, weight=400, fill="#B8C7DF"),
        '  <polyline points="1720,518 1756,342 1624,342" fill="none" stroke="#E8EFF8" stroke-width="1.6" stroke-opacity="0.86" />',
        *callout_dot(1720, 518, "#E8EFF8", "#FFFFFF", bg="#15183B"),
        text_el(1624, 316, "两翼舒展包裹", font="Noto Sans SC", size=16, weight=700, fill="#FFFFFF"),
        text_el(1624, 336, "侧睡承托 2–3 cm", font="Noto Sans SC", size=14, weight=400, fill="#B8C7DF"),
        # Crimson 10% Focal Callout + Floating K3_flow Breathable/Washable Icon
        '  <polyline points="1142,642 1030,432 820,432" fill="none" stroke="#E30613" stroke-width="1.8" stroke-opacity="0.95" />',
        *callout_dot(1142, 642, "#E30613", "#FF4D57", bg="#15183B"),
        f'  <image href="{data_uri_png(flow_p)}" x="{824 - fw_fl // 2}" y="{392 - fh_fl // 2}" width="{fw_fl}" height="{fh_fl}" />',
        text_el(868, 405, "角蛋白 3D 晶格", font="Noto Sans SC", size=16, weight=700, fill="#FFFFFF"),
        text_el(868, 425, "整枕机洗 · 高透气", font="Noto Sans SC", size=14, weight=400, fill="#F5B4B8"),
        # Two Real-Photo Validation Portholes riding the foreground bottom edge
        f'  <image href="{data_uri_png(baby_p)}" x="{baby_cx - bw_baby // 2}" y="{baby_cy - bh_baby // 2}" width="{bw_baby}" height="{bh_baby}" />',
        text_el(baby_cx - widths["c_baby"] / 2, 1034, "真实睡姿 · 1 岁以上婴幼儿", font="Noto Sans SC", size=14, weight=500, fill="#E2EBF8"),
        f'  <image href="{data_uri_png(sla_p)}" x="{sla_cx - sw_sla // 2}" y="{sla_cy - sh_sla // 2}" width="{sw_sla}" height="{sh_sla}" />',
        text_el(sla_cx - widths["c_sla"] / 2, 1034, "光固化 SLA 晶格切片实拍", font="Noto Sans SC", size=14, weight=500, fill="#E2EBF8"),
        # Lower-left calm midnight-indigo editorial title block + Red Dot 2026 badge
        f'  <rect x="88" y="704" width="{badge_w:.1f}" height="34" rx="4" fill="#E30613" />',
        text_el(103, 726, "RED DOT WINNER 2026", font="Outfit", size=14, weight=700, fill="#FFFFFF", ls=1.4),
        text_el(88, 812, "BioNest Pillow", font="Outfit", size=68, weight=800, fill="#FFFFFF", ls=-1.0),
        text_el(88, 858, "3D 打印仿生婴幼儿枕", font="Noto Sans SC", size=24, weight=600, fill="#E4ECF8"),
        text_el(88, 896, "愉悦家纺产学研项目 · 两人组", font="Noto Sans SC", size=17, weight=400, fill="#9AA9C6"),
        *topbar_svg("BioNest Pillow", "BioNest Pillow · 01 / 02", widths),
        "</svg>",
    ]

    out = OUT_FIGMA / "P01_获奖产品_BioNest.svg"
    out.write_text("\n".join(lines), encoding="utf-8")
    print(f"Generated hi-fi P01: {out.relative_to(ROOT)} ({out.stat().st_size / (1024 * 1024):.2f} MB)")
    return out


if __name__ == "__main__":
    build_svg()
