#!/usr/bin/env python3
"""VFX 级四通道绿幕/品红幕抠图、内孔抠除、玻璃去粉溢色与精灵精确切分。

读取作者上传到 assets/ 的 10 张 2752×1536 原始图，输出干净命名、零溢色的透明 PNG 到 assets/ip/，
并生成棋盘格+深底双视图核对表 out/img/ip_qc_sheet.png 供 1:1 目视验收。
"""
from __future__ import annotations

from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
OUT_IP = ASSETS / "ip"
OUT_QC = ROOT / "out" / "img" / "ip_qc_sheet.png"
OUT_F0_QC = ROOT / "out" / "img" / "f0_qc_split.png"

SRC_MAP = {
    "S0": ASSETS / "Generated Image December 04, 2026 - 1_57AM.jpg",
    "K1": ASSETS / "Generated Image December 04, 2026 - 2_00AM.jpg",
    "K3": ASSETS / "Generated Image December 04, 2026 - 2_01AM.jpg",
    "K4": ASSETS / "Generated Image December 04, 2026 - 2_03AM.jpg",
    "K2A": ASSETS / "Generated Image December 04, 2026 - 2_08AM.jpg",
    "K5": ASSETS / "Generated Image December 04, 2026 - 2_12AM.jpg",
    "K7": ASSETS / "Generated Image December 04, 2026 - 2_14AM.jpg",
    "K8": ASSETS / "Generated Image December 04, 2026 - 2_17AM.jpg",
    "F0": ASSETS / "Generated Image December 04, 2026 - 2_19AM.jpg",
    "K6B": ASSETS / "Generated Image December 04, 2026 - 2_23AM.jpg",
}


def key_chroma_vfx(
    im: Image.Image,
    mode: str,
    *,
    key_interior_holes: bool = True,
    strict_hole_dom: float = 95.0,
    soft_lo: float = 24.0,
    soft_hi: float = 82.0,
    global_despill: bool = False,
) -> Image.Image:
    """精准色度键控（外部泛洪 + 可选严格纯色内孔剔除）+ 抗锯齿羽化 + 溢色抑制。"""
    rgb = np.array(im.convert("RGB"), dtype=np.float32)
    h, w, _ = rgb.shape
    r, g, b = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]

    if mode == "green":
        dom = g - np.maximum(r, b)
        ext_cand = (dom > 45.0) & (g > 135.0)
        # 严格内孔阈值：只抠纯霓虹绿 #00FF00 封闭孔，绝不伤浅鼠尾草绿地衣/鸟巢/鸽子颈纹
        hole_cand = (dom > strict_hole_dom) & (g > 195.0) & (r < 95.0) & (b < 95.0)
    elif mode == "magenta":
        dom = np.minimum(r, b) - g
        ext_cand = (dom > 45.0) & (r > 130.0) & (b > 130.0)
        # 严格品红内孔（保护人物肤色/浅黄/淡紫等非霓虹品红色）
        hole_cand = (dom > strict_hole_dom) & (r > 175.0) & (b > 165.0) & (g < 120.0)
    else:
        raise ValueError(mode)

    # 1. 四边泛洪找外部纯背景
    bg = np.zeros((h, w), dtype=bool)
    q: deque[tuple[int, int]] = deque()
    for x in range(w):
        for y in (0, h - 1):
            if ext_cand[y, x] and not bg[y, x]:
                bg[y, x] = True
                q.append((y, x))
    for y in range(h):
        for x in (0, w - 1):
            if ext_cand[y, x] and not bg[y, x]:
                bg[y, x] = True
                q.append((y, x))
    while q:
        cy, cx = q.popleft()
        for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
            if 0 <= ny < h and 0 <= nx < w and not bg[ny, nx] and ext_cand[ny, nx]:
                bg[ny, nx] = True
                q.append((ny, nx))

    # 2. 若允许抠内孔，合并严格纯键色内部孔洞（并只扩展到周围 2px 过渡带）
    if key_interior_holes:
        bg |= hole_cand

    # 3. 边界过渡带（膨胀 5px）
    bg_u8 = (bg * 255).astype(np.uint8)
    edge_zone = np.array(Image.fromarray(bg_u8, mode="L").filter(ImageFilter.MaxFilter(11)), dtype=np.uint8) > 0
    band = edge_zone & (~bg)

    alpha = np.ones((h, w), dtype=np.float32)
    alpha[bg] = 0.0
    t = np.clip((dom - soft_lo) / max(1.0, soft_hi - soft_lo), 0.0, 1.0)
    alpha[band] = np.minimum(alpha[band], 1.0 - t[band])

    # 轻收缩 0.5px 抗锯齿消除 1px 浅边
    a_img = Image.fromarray(np.clip(alpha * 255.0, 0, 255).astype(np.uint8), mode="L")
    a_blur = np.array(a_img.filter(ImageFilter.GaussianBlur(radius=0.6)), dtype=np.float32) / 255.0
    # 提升反锯齿对比度避免边缘发虚
    a_clean = np.clip((a_blur - 0.14) / 0.80, 0.0, 1.0)
    a_clean[bg] = 0.0

    # 4. 溢色抑制（Despill）
    out = rgb.copy()
    sp_zone = np.ones((h, w), dtype=bool) if global_despill else edge_zone
    if mode == "green":
        cap = np.maximum(r, b)
        m = sp_zone & (g > cap)
        out[:, :, 1][m] = cap[m]
    elif mode == "magenta":
        # 抑制品红溢色：将超出绿通道的等量 R/B 拉回中性灰白（保护暖色如琥珀/皮肤，只削 R&B 同时高于 G 的品红分量）
        min_rb = np.minimum(r, b)
        spill = np.maximum(0.0, min_rb - g)
        m = sp_zone & (spill > 0)
        # 边缘强去溢色，内部磨砂玻璃温和去粉
        strength = np.where(edge_zone, 1.0, 0.82)
        out[:, :, 0][m] = r[m] - spill[m] * strength[m]
        out[:, :, 2][m] = b[m] - spill[m] * strength[m]
        # 微补亮度保持白色陶瓷/磨砂玻璃通透不发暗
        out[:, :, 1][m] = np.minimum(255.0, g[m] + spill[m] * 0.22 * strength[m])

    rgba = np.dstack([np.clip(out, 0, 255).astype(np.uint8), np.clip(a_clean * 255.0, 0, 255).astype(np.uint8)])
    return Image.fromarray(rgba, mode="RGBA")


def trim_alpha(im: Image.Image, pad: int = 8) -> Image.Image:
    a = np.array(im.split()[3]) > 18
    ys, xs = np.where(a)
    if len(xs) == 0:
        return im
    x0 = max(0, int(xs.min()) - pad)
    y0 = max(0, int(ys.min()) - pad)
    x1 = min(im.width, int(xs.max()) + pad + 1)
    y1 = min(im.height, int(ys.max()) + pad + 1)
    return im.crop((x0, y0, x1, y1))


def crop_frac(im: Image.Image, fx0: float, fy0: float, fx1: float, fy1: float, pad: int = 8) -> Image.Image:
    w, h = im.size
    sub = im.crop((int(w * fx0), int(h * fy0), int(w * fx1), int(h * fy1)))
    return trim_alpha(sub, pad=pad)


def build_qc_sheet(items: list[tuple[str, Path]], dest: Path) -> None:
    cols = 4
    tw, th, pad, hdr = 360, 260, 18, 36
    rows = (len(items) + cols - 1) // cols
    canvas = Image.new("RGB", (cols * tw + (cols + 1) * pad, rows * (th + hdr) + (rows + 1) * pad), (15, 19, 36))
    draw = ImageDraw.Draw(canvas)
    for idx, (label, path) in enumerate(items):
        r, c = divmod(idx, cols)
        x0 = pad + c * (tw + pad)
        y0 = pad + r * (th + hdr + pad)
        # 左半深靛蓝、右半浅灰双底检验透明边缘（任何白边/黑边/绿边/粉边立刻现形）
        tile = Image.new("RGB", (tw, th), (18, 22, 52))
        ImageDraw.Draw(tile).rectangle([tw // 2, 0, tw, th], fill=(215, 222, 232))
        im = Image.open(path).convert("RGBA")
        im.thumbnail((tw - 20, th - 20), Image.Resampling.LANCZOS)
        tile.paste(im, ((tw - im.width) // 2, (th - im.height) // 2), im.split()[3])
        canvas.paste(tile, (x0, y0))
        draw.rectangle([x0, y0, x0 + tw, y0 + th], outline=(85, 105, 145), width=1)
        draw.text((x0 + 6, y0 + th + 8), f"{label}  ({im.width}x{im.height})", fill=(235, 240, 252))
    dest.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(dest, optimize=True)


def main() -> None:
    OUT_IP.mkdir(parents=True, exist_ok=True)
    qc_items: list[tuple[str, Path]] = []

    def save_sprite(name: str, im: Image.Image) -> None:
        p = OUT_IP / f"{name}.png"
        im.save(p, format="PNG", optimize=True)
        qc_items.append((name, p))
        print(f"Saved {str(p.relative_to(ROOT)):38s} {im.size[0]}x{im.size[1]} ({p.stat().st_size/1024:.0f} KB)")

    # 1. Full-bleed background plates (K2-A, K6-B) -> keep crisp 1920x1080 PNG
    for code in ("K2A", "K6B"):
        im = Image.open(SRC_MAP[code]).convert("RGB").resize((1920, 1080), Image.Resampling.LANCZOS)
        p = OUT_IP / f"{code}_plate_1920.png"
        im.save(p, format="PNG", optimize=True)
        print(f"Saved plate {str(p.relative_to(ROOT)):32s} 1920x1080 ({p.stat().st_size/1024:.0f} KB)")

    # 2. K1: 4 Paradise Flycatcher poses (strict neon-green interior holes enabled so twig/ribbon gaps clear cleanly,
    #    while soft pale sage-green lichen leaf in pose 2 and nest in pose 4 stay 100% intact!)
    k1 = key_chroma_vfx(Image.open(SRC_MAP["K1"]), "green", key_interior_holes=True, strict_hole_dom=115.0)
    save_sprite("K1_bird_perched", crop_frac(k1, 0.00, 0.00, 0.26, 1.00))
    save_sprite("K1_bird_flying_leaf", crop_frac(k1, 0.25, 0.00, 0.53, 1.00))
    save_sprite("K1_bird_hover", crop_frac(k1, 0.52, 0.00, 0.74, 1.00))
    save_sprite("K1_bird_nest", crop_frac(k1, 0.74, 0.00, 1.00, 1.00))

    # 3. K3: 4 top icons + bottom-left 2x2 lattice + bottom-right giant nest front lip (magenta with interior holes!)
    k3 = key_chroma_vfx(Image.open(SRC_MAP["K3"]), "magenta", key_interior_holes=True, strict_hole_dom=75.0)
    save_sprite("K3_nest", crop_frac(k3, 0.00, 0.00, 0.33, 0.45))
    save_sprite("K3_lichen", crop_frac(k3, 0.33, 0.00, 0.56, 0.46))
    save_sprite("K3_lattice_unit", crop_frac(k3, 0.56, 0.00, 0.80, 0.46))
    save_sprite("K3_flow", crop_frac(k3, 0.80, 0.00, 1.00, 0.49))
    save_sprite("K3_lattice_2x2", crop_frac(k3, 0.00, 0.47, 0.32, 1.00))
    save_sprite("K3_nest_lip", crop_frac(k3, 0.32, 0.50, 1.00, 1.00))

    # 4. K4: Startled baby problem vignette (single sprite, green)
    k4 = key_chroma_vfx(Image.open(SRC_MAP["K4"]), "green", key_interior_holes=True, strict_hole_dom=110.0)
    save_sprite("K4_problem_baby", trim_alpha(k4, pad=10))

    # 5. K5: 3-step flying fish evolution (green, split cleanly by vertical zones so detached drops/streaks stay grouped!)
    k5 = key_chroma_vfx(Image.open(SRC_MAP["K5"]), "green", key_interior_holes=True, strict_hole_dom=95.0)
    save_sprite("K5_fish_splash", crop_frac(k5, 0.00, 0.00, 0.33, 1.00))
    save_sprite("K5_fish_glide", crop_frac(k5, 0.32, 0.00, 0.69, 1.00))
    save_sprite("K5_fish_swoosh", crop_frac(k5, 0.69, 0.00, 1.00, 1.00))

    # 6. K7: Urban wildlife mascots (3x4 grid, strict green threshold protects pigeon teal neck!)
    k7 = key_chroma_vfx(Image.open(SRC_MAP["K7"]), "green", key_interior_holes=True, strict_hole_dom=120.0)
    save_sprite("K7_sparrow_perch", crop_frac(k7, 0.00, 0.00, 0.25, 0.34))
    save_sprite("K7_sparrow_drink", crop_frac(k7, 0.25, 0.00, 0.50, 0.34))
    save_sprite("K7_pigeon_stand", crop_frac(k7, 0.50, 0.00, 0.74, 0.36))
    save_sprite("K7_pigeon_land", crop_frac(k7, 0.74, 0.00, 1.00, 0.36))
    save_sprite("K7_squirrel_sit", crop_frac(k7, 0.50, 0.35, 0.74, 0.69))
    save_sprite("K7_squirrel_reach", crop_frac(k7, 0.74, 0.35, 1.00, 0.69))
    save_sprite("K7_cat_walk", crop_frac(k7, 0.00, 0.67, 0.26, 1.00))
    save_sprite("K7_cat_drink", crop_frac(k7, 0.74, 0.69, 1.00, 1.00))

    # 7. K8: 3 oval FogLeaf deployment mode medallions (magenta)
    k8 = key_chroma_vfx(Image.open(SRC_MAP["K8"]), "magenta", key_interior_holes=False)
    save_sprite("K8_mode_hang", crop_frac(k8, 0.00, 0.00, 0.34, 1.00))
    save_sprite("K8_mode_stake", crop_frac(k8, 0.34, 0.00, 0.66, 1.00))
    save_sprite("K8_mode_ground", crop_frac(k8, 0.66, 0.00, 1.00, 1.00))

    # 8. F0: Photoreal FogLeaf on soft magenta (#FA4CE3) -> exterior + interior hole key + FULL frosted-glass pink despill!
    f0 = key_chroma_vfx(
        Image.open(SRC_MAP["F0"]),
        "magenta",
        key_interior_holes=True,
        strict_hole_dom=88.0,
        soft_lo=22.0,
        soft_hi=78.0,
        global_despill=True,
    )
    f0_trim = trim_alpha(f0, pad=10)
    save_sprite("F0_fogleaf_photoreal", f0_trim)

    # Dedicated split dark/light QC image for F0 so we verify frosted-glass despill & inner blade gaps at high res
    fw, fh = f0_trim.size
    split = Image.new("RGB", (fw * 2 + 40, fh + 40), (14, 34, 28))
    ImageDraw.Draw(split).rectangle([fw + 20, 0, fw * 2 + 40, fh + 40], fill=(225, 232, 238))
    split.paste(f0_trim, (12, 20), f0_trim.split()[3])
    split.paste(f0_trim, (fw + 28, 20), f0_trim.split()[3])
    OUT_F0_QC.parent.mkdir(parents=True, exist_ok=True)
    split.save(OUT_F0_QC, optimize=True)

    build_qc_sheet(qc_items, OUT_QC)
    print(f"QC contact sheet: {OUT_QC.relative_to(ROOT)} ({len(qc_items)} sprites)")


if __name__ == "__main__":
    main()
