#!/usr/bin/env python3
"""获奖产品两页公共 Figma 安全 SVG / PNG 烘焙与排版测量工具库。"""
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


def data_uri_png(path: Path) -> str:
    return "data:image/png;base64," + base64.b64encode(path.read_bytes()).decode("ascii")


def quantize_png(im: Image.Image, dest: Path, colors: int = 256) -> Path:
    """对扁平插画/柔和渐变 PNG 做高质量 RGBA 量化以压缩单页 SVG 体积（确保双页打包 ≤ 13.5 MB）。"""
    if im.mode != "RGBA":
        im = im.convert("RGBA")
    q = im.quantize(colors=colors, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)
    q.save(dest, format="PNG", optimize=True)
    return dest


def bake_plate(
    src: Path,
    dest: Path,
    tw: int,
    th: int,
    *,
    x_bias: float = 0.5,
    y_bias: float = 0.5,
    radius: int = 12,
    pad: int = 20,
    sh_dx: int = 0,
    sh_dy: int = 12,
    sh_blur: int = 18,
    sh_alpha: int = 165,
    border_rgba: tuple[int, int, int, int] = (255, 255, 255, 42),
    brightness: float = 1.0,
    scale: int = 2,
) -> tuple[Path, int, int]:
    """预烘焙圆角图片展板（柔和景深阴影 + 细边线），输出 Figma 安全 RGBA PNG。"""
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

    if sh_alpha > 0:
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
            width=max(1, scale),
        )
        canvas.alpha_composite(bd)

    canvas.save(dest, optimize=True)
    return dest, tw + pad * 2, th + pad * 2


def bake_porthole(
    src: Path,
    dest: Path,
    diameter: int,
    *,
    x_bias: float = 0.5,
    y_bias: float = 0.5,
    pad: int = 18,
    ring_rgba: tuple[int, int, int, int] = (246, 241, 228, 220),
    ring_width: int = 3,
    sh_alpha: int = 175,
    scale: int = 2,
) -> tuple[Path, int, int]:
    """预烘焙圆形实拍舷窗（柔和阴影 + 清晰外环），避免 Figma 复杂 mask。"""
    im = Image.open(src).convert("RGBA")
    side = min(im.width, im.height)
    x0 = int(round((im.width - side) * x_bias))
    y0 = int(round((im.height - side) * y_bias))
    im = im.crop((x0, y0, x0 + side, y0 + side))
    rd = diameter * scale
    im = im.resize((rd, rd), Image.Resampling.LANCZOS)

    sp = pad * scale
    cs = rd + sp * 2
    canvas = Image.new("RGBA", (cs, cs), (0, 0, 0, 0))

    if sh_alpha > 0:
        sh = Image.new("RGBA", (cs, cs), (0, 0, 0, 0))
        ImageDraw.Draw(sh).ellipse([sp, sp + 8 * scale, sp + rd, sp + rd + 8 * scale], fill=(0, 0, 0, sh_alpha))
        sh = sh.filter(ImageFilter.GaussianBlur(14 * scale))
        canvas.alpha_composite(sh)

    mask = Image.new("L", (rd, rd), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, rd - 1, rd - 1], fill=255)
    circ = Image.new("RGBA", (rd, rd), (0, 0, 0, 0))
    circ.paste(im, (0, 0), mask)
    canvas.alpha_composite(circ, (sp, sp))

    if ring_rgba[3] > 0 and ring_width > 0:
        bd = Image.new("RGBA", (cs, cs), (0, 0, 0, 0))
        ImageDraw.Draw(bd).ellipse([sp, sp, sp + rd - 1, sp + rd - 1], outline=ring_rgba, width=ring_width * scale)
        canvas.alpha_composite(bd)

    canvas.save(dest, optimize=True)
    return dest, diameter + pad * 2, diameter + pad * 2


def bake_cutout_clipped(
    src: Path,
    dest: Path,
    place_x: int,
    place_y: int,
    tw: int,
    *,
    pad: int = 36,
    sh_dx: int = -8,
    sh_dy: int = 24,
    sh_blur: int = 28,
    sh_alpha: int = 200,
    rim_tint: tuple[int, int, int] | None = None,
    rim_strength: float = 0.0,
    clip_canvas: bool = True,
    scale: int = 2,
) -> tuple[Path, int, int, int, int, int, int]:
    """为透明写实产品烘焙接触影 + 可选左上环境边缘光，并精确裁齐 1920×1080 画布边界防 Figma 溢出。"""
    im_orig = Image.open(src).convert("RGBA")
    th = int(round(tw * im_orig.height / im_orig.width))
    rw, rh = tw * scale, th * scale
    im = im_orig.resize((rw, rh), Image.Resampling.LANCZOS)

    # 可选：为写实产品烘焙柔和左上环境边缘光，让写实材质融入插画世界
    if rim_tint is not None and rim_strength > 0:
        arr = np.array(im, dtype=np.float32)
        alpha_f = arr[:, :, 3] / 255.0
        # 边缘检测：将 alpha 向右下平移后的差值即为左上边缘光带
        shift = max(2, int(round(5 * scale)))
        shifted = np.zeros_like(alpha_f)
        shifted[shift:, shift:] = alpha_f[:-shift, :-shift]
        rim_mask = np.clip(alpha_f - shifted, 0.0, 1.0)
        rim_img = Image.fromarray((rim_mask * 255).astype(np.uint8), mode="L").filter(
            ImageFilter.GaussianBlur(radius=3 * scale)
        )
        rim_w = (np.array(rim_img, dtype=np.float32) / 255.0) * alpha_f * rim_strength
        tint = np.array(rim_tint, dtype=np.float32)[None, None, :]
        arr[:, :, :3] = arr[:, :, :3] * (1.0 - rim_w[:, :, None]) + tint * rim_w[:, :, None]
        im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode="RGBA")

    sp = pad * scale
    cw, ch = rw + sp * 2, rh + sp * 2
    canvas = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))

    if sh_alpha > 0:
        a_ch = im.split()[3]
        sh_layer = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        solid = Image.new("RGBA", (rw, rh), (0, 0, 0, 255))
        solid.putalpha(a_ch.point(lambda v: int(v * (sh_alpha / 255.0))))
        sh_layer.paste(solid, (sp + sh_dx * scale, sp + sh_dy * scale))
        sh_layer = sh_layer.filter(ImageFilter.GaussianBlur(sh_blur * scale))
        canvas.alpha_composite(sh_layer)

    canvas.alpha_composite(im, (sp, sp))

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


def bake_bg_plate(src: Path, dest: Path, max_w: int = 2880, quantize: bool = False) -> Path:
    """将 16:9 整幅底板规范为 16:9 PNG（控制体积、确保精确满铺 1920×1080）。"""
    im = Image.open(src).convert("RGB")
    target_h = int(round(max_w * 1080 / 1920))
    sr, dr = im.width / im.height, 16.0 / 9.0
    if abs(sr - dr) > 0.008:
        if sr > dr:
            nw = int(round(im.height * dr))
            x0 = (im.width - nw) // 2
            im = im.crop((x0, 0, x0 + nw, im.height))
        else:
            nh = int(round(im.width / dr))
            y0 = (im.height - nh) // 2
            im = im.crop((0, y0, im.width, y0 + nh))
    if im.width > max_w:
        im = im.resize((max_w, target_h), Image.Resampling.LANCZOS)
    if quantize:
        im.quantize(colors=256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.FLOYDSTEINBERG).save(
            dest, format="PNG", optimize=True
        )
    else:
        im.save(dest, format="PNG", optimize=True)
    return dest


def measure_widths(items: list[dict[str, object]], scratch_dir: Path) -> dict[str, float]:
    """用 Chromium 实测每条 <text> 的像素宽度，实现 100% 左对齐零漂移。"""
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
    scratch_dir.mkdir(parents=True, exist_ok=True)
    tmp = scratch_dir / "_probe_widths.html"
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
    fill: str = "#F4F6FA",
    ls: float | None = None,
    opacity: float | None = None,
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
    if opacity is not None:
        attrs.append(f'fill-opacity="{opacity:.2f}"')
    return f'  <text {" ".join(attrs)}>{html.escape(content)}</text>'


def callout_dot(x: float, y: float, ring: str, core: str, bg: str = "#0B1024") -> list[str]:
    return [
        f'  <circle cx="{x:.1f}" cy="{y:.1f}" r="5.5" fill="{bg}" stroke="{ring}" stroke-width="1.6" />',
        f'  <circle cx="{x:.1f}" cy="{y:.1f}" r="2.2" fill="{core}" />',
    ]


def topbar_svg(page_cn: str, right_label: str, widths: dict[str, float]) -> list[str]:
    """与前 52 页及旧版像素级对齐的顶栏（y=52 / y=66，全部左对齐实测右缘 R 1832）。"""
    right_x = 1832.0 - widths.get("top_right", 100.0)
    return [
        '  <line x1="88" y1="74" x2="1832" y2="74" stroke="#FFFFFF" stroke-opacity="0.12" stroke-width="1" />',
        text_el(88, 52, "04", font="Outfit", size=15, weight=700, fill="#E30613", ls=1.2),
        text_el(122, 52, "SELECTED HONORS", font="Outfit", size=15, weight=600, fill="#9BA8BF", ls=2.0),
        text_el(306, 52, page_cn, font="Noto Sans SC", size=15, weight=500, fill="#F4F6FA"),
        text_el(right_x, 52, right_label, font="Noto Sans SC", size=14, weight=400, fill="#9BA8BF"),
    ]
