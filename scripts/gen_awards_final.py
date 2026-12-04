#!/usr/bin/env python3
"""生成获奖作品两页终稿（作者拍板 3A + 4B 方向，1920×1080，Figma 安全 SVG）。

  P01_红点奖_BioNest.svg   · 3A 暖白展墙 + 深石墨台面：一件主角产品 + 四张原型与使用实证
  P02_国奖双项目.svg       · 4B 双全出血剧照 6:4 + 10px 曜石黑缝，左右栏共用同一套上下网格

只用卡通 IP 之前的写实摄影 / 3D 渲染素材与原始矢量 LOGO；光影、暗角、投影全部预烘焙进 PNG，
SVG 只承担排版文字、≤1.2px 标尺线、纯色底与矢量 LOGO。位图按「显示尺寸 × 2，但不超过素材原生像素」烘焙，
单图存档到 out/img/<页名>/。

用法：python3 scripts/gen_awards_final.py
"""
from __future__ import annotations

import base64
import html
import json
import re
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter
from playwright.sync_api import sync_playwright

REPO = Path(__file__).resolve().parent.parent
ASSETS = REPO / "assets"
OUT_FIGMA = REPO / "out" / "figma"
OUT_IMG = REPO / "out" / "img"

W, H = 1920, 1080
ML, MR = 76, 1844  # 与 P03 视觉传达页页眉、版心锁定
HEADER_Y, RULE_Y = 52, 66

# ---------------------------------------------------------------- text & measure

_MEASURE_CACHE: dict[str, float] = {}


def _key(s: str, font: str, size: float, weight: int, ls: float) -> str:
    return json.dumps([s, font, size, weight, ls], ensure_ascii=False)


def measure_all(items: list[tuple[str, str, float, int, float]]) -> None:
    todo = [it for it in items if _key(*it) not in _MEASURE_CACHE]
    if not todo:
        return
    payload = json.dumps([{"k": _key(*it), "s": it[0], "f": it[1], "z": it[2], "w": it[3], "l": it[4]} for it in todo], ensure_ascii=False)
    page_html = f"""<!doctype html><html><head><meta charset='utf-8'></head><body>
<svg id='s' xmlns='http://www.w3.org/2000/svg' width='1920' height='400'></svg>
<script>
window._m = () => {{
  const items = {payload}; const ns='http://www.w3.org/2000/svg'; const svg=document.getElementById('s'); const r={{}};
  for (const it of items) {{
    const t=document.createElementNS(ns,'text'); t.setAttribute('x','0'); t.setAttribute('y','200');
    t.setAttribute('font-family', it.f); t.setAttribute('font-size', String(it.z)); t.setAttribute('font-weight', String(it.w));
    if (it.l) t.setAttribute('letter-spacing', String(it.l));
    t.textContent = it.s; svg.appendChild(t); r[it.k] = t.getComputedTextLength();
  }}
  return r;
}};
</script></body></html>"""
    tmp = OUT_IMG / "_measure.html"
    tmp.parent.mkdir(parents=True, exist_ok=True)
    tmp.write_text(page_html, encoding="utf-8")
    try:
        with sync_playwright() as p:
            b = p.chromium.launch()
            pg = b.new_page(viewport={"width": 1920, "height": 400})
            pg.goto(tmp.resolve().as_uri(), wait_until="networkidle")
            pg.evaluate("() => document.fonts.ready")
            pg.wait_for_timeout(250)
            _MEASURE_CACHE.update(pg.evaluate("() => window._m()"))
            b.close()
    finally:
        tmp.unlink(missing_ok=True)


def tw(s: str, font: str = "Noto Sans SC", size: float = 16, weight: int = 400, ls: float = 0.0) -> float:
    k = _key(s, font, size, weight, ls)
    if k not in _MEASURE_CACHE:
        measure_all([(s, font, size, weight, ls)])
    return _MEASURE_CACHE[k]


def T(x: float, y: float, s: str, size: float = 16, fill: str = "#FFFFFF", weight: int = 400,
      font: str = "Noto Sans SC", ls: float = 0.0, op: float = 1.0) -> str:
    s = re.sub(r" {2,}", " ", s)
    attrs = [f'x="{x:.1f}"', f'y="{y:.1f}"', f'font-family="{font}"', f'font-size="{size:g}"',
             f'font-weight="{weight}"', f'fill="{fill}"']
    if ls:
        attrs.append(f'letter-spacing="{ls:g}"')
    if op < 1.0:
        attrs.append(f'fill-opacity="{op:.2f}"')
    return f'  <text {" ".join(attrs)}>{html.escape(s)}</text>'


def rect(x, y, w, h, fill, op: float = 1.0, rx: float = 0) -> str:
    o = f' fill-opacity="{op:.2f}"' if op < 1.0 else ""
    r = f' rx="{rx:g}"' if rx else ""
    return f'  <rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}"{r} fill="{fill}"{o}/>'


def line(x1, y1, x2, y2, stroke, op: float = 1.0, sw: float = 1.0) -> str:
    o = f' stroke-opacity="{op:.2f}"' if op < 1.0 else ""
    return f'  <line x1="{x1:g}" y1="{y1:g}" x2="{x2:g}" y2="{y2:g}" stroke="{stroke}" stroke-width="{sw:g}"{o}/>'


def circle(cx, cy, r, fill, op: float = 1.0, stroke: str | None = None, sw: float = 1.0) -> str:
    o = f' fill-opacity="{op:.2f}"' if op < 1.0 else ""
    s = f' stroke="{stroke}" stroke-width="{sw:g}"' if stroke else ""
    return f'  <circle cx="{cx:g}" cy="{cy:g}" r="{r:g}" fill="{fill}"{o}{s}/>'


# ---------------------------------------------------------------- bitmap baking

def save_png(im: Image.Image, page: str, name: str) -> str:
    d = OUT_IMG / page
    d.mkdir(parents=True, exist_ok=True)
    p = d / f"{name}.png"
    im.save(p, format="PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(p.read_bytes()).decode("ascii")


def image(uri: str, x: float, y: float, w: float, h: float) -> str:
    return f'  <image x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" href="{uri}"/>'


def eff_scale(src_w: int, src_h: int, crop_w: float, crop_h: float, disp_w: float, disp_h: float) -> float:
    """显示尺寸 × 2，但不超过裁切区域的原生像素。"""
    return max(1.0, min(2.0, crop_w / disp_w, crop_h / disp_h))


def crop_box(im_w: int, im_h: int, aspect: float, x_bias: float, y_bias: float, zoom: float = 1.0) -> tuple[float, float, float, float]:
    if im_w / im_h > aspect:
        ch = im_h / zoom
        cw = ch * aspect
    else:
        cw = im_w / zoom
        ch = cw / aspect
    x0 = (im_w - cw) * x_bias
    y0 = (im_h - ch) * y_bias
    return x0, y0, cw, ch


def photo_tile(path: Path, dw: int, dh: int, page: str, name: str, *, x_bias=0.5, y_bias=0.5, zoom=1.0,
               radius=3, sat=1.0, bright=1.0, warm=0.0,
               border: tuple[int, int, int, int] | None = None) -> str:
    src = Image.open(path).convert("RGB")
    x0, y0, cw, ch = crop_box(src.width, src.height, dw / dh, x_bias, y_bias, zoom)
    s = eff_scale(src.width, src.height, cw, ch, dw, dh)
    pw, ph = int(round(dw * s)), int(round(dh * s))
    im = src.resize((pw, ph), Image.Resampling.LANCZOS, box=(x0, y0, x0 + cw, y0 + ch))
    if sat != 1.0:
        im = ImageEnhance.Color(im).enhance(sat)
    if bright != 1.0:
        im = ImageEnhance.Brightness(im).enhance(bright)
    if warm:
        a = np.asarray(im).astype(np.float32)
        a[:, :, 0] *= 1 + warm
        a[:, :, 2] *= 1 - warm
        im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    out = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
    m = Image.new("L", (pw, ph), 0)
    rad_px = int(round(radius * s))
    ImageDraw.Draw(m).rounded_rectangle([0, 0, pw - 1, ph - 1], radius=rad_px, fill=255)
    out.paste(im.convert("RGBA"), (0, 0), m)
    if border is not None:
        bd = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
        ImageDraw.Draw(bd).rounded_rectangle([0, 0, pw - 1, ph - 1], radius=rad_px, outline=border, width=max(1, int(round(s * 0.7))))
        out.alpha_composite(bd)
    return save_png(out, page, name)


# ---------------------------------------------------------------- shared header

def header(page_no: str, accent: str, en_c: str, cn_c: str, num_c: str, rule_c: str, rule_op: float,
           rule_segments: list[tuple[float, float]]) -> list[str]:
    en = "SELECTED HONORS"
    x_cn = 112 + tw(en, "Outfit", 14, 600, 2.6) + 20
    x_r = MR - tw(page_no, "Outfit", 14, 600, 1.2)
    out = [
        T(ML, HEADER_Y, "04", 14, accent, 700, "Outfit", 1.8),
        T(112, HEADER_Y, en, 14, en_c, 600, "Outfit", 2.6),
        T(x_cn, HEADER_Y + 2, "获奖作品", 18, cn_c, 600, ls=1.4),
        T(x_r, HEADER_Y, page_no, 14, num_c, 600, "Outfit", 1.2),
    ]
    for a, b in rule_segments:
        out.append(rect(a, RULE_Y, b - a, 1, rule_c, rule_op))
    return out


def wrap_svg(body: list[str], bg: str) -> str:
    return "\n".join([
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
        rect(0, 0, W, H, bg),
        *body,
        "</svg>",
        "",
    ])


# ================================================================ P01 · BioNest Pillow (3A)

P01 = "P01_红点奖_BioNest"
WALL = (243, 241, 236)
WALL_HEX = "#F3F1EC"
BAND_Y = 712
BAND_HEX = "#15171C"
INK, INK2, INK3 = "#17191E", "#4E535C", "#8A8F98"
RED = "#E30613"


def bake_pillow() -> tuple[str, float, float, float, float, dict[str, tuple[float, float]]]:
    """主角枕头：去掉外圈空白、按版面缩放，烘焙柔和接触影（阴影色取暖墙同色系，避免发灰）。"""
    src = Image.open(ASSETS / "bionest_pillow/hero_pillow_dark_rgba.png").convert("RGBA")
    bx0, by0, bx1, by1 = 60, 40, 1715, 769  # alpha 实测外接框
    vis_w = 1044.0
    k = vis_w / (bx1 - bx0)
    vis_h = (by1 - by0) * k
    right, bottom = MR, BAND_Y - 26
    vx, vy = right - vis_w, bottom - vis_h
    pad_l, pad_t, pad_r, pad_b = 80, 44, 76, 96
    s = eff_scale(src.width, src.height, bx1 - bx0, by1 - by0, vis_w, vis_h)
    cw, ch = int(round((vis_w + pad_l + pad_r) * s)), int(round((vis_h + pad_t + pad_b) * s))
    obj = src.crop((bx0, by0, bx1, by1)).resize((int(round(vis_w * s)), int(round(vis_h * s))), Image.Resampling.LANCZOS)
    canvas = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    ox, oy = int(round(pad_l * s)), int(round(pad_t * s))
    a = obj.split()[3]
    # 1) 大面积柔和落影（在暖白展墙上自然收束，不硬切）
    sh = Image.new("L", (cw, ch), 0)
    sh.paste(a.point(lambda v: int(v * 0.30)), (ox + int(-6 * s), oy + int(20 * s)))
    sh = sh.filter(ImageFilter.GaussianBlur(24 * s))
    # 2) 底部接触影（贴底椭圆）
    ct = Image.new("L", (cw, ch), 0)
    ex0, ex1 = ox + obj.width * 0.16, ox + obj.width * 0.86
    ey = oy + obj.height - 8 * s
    ImageDraw.Draw(ct).ellipse([ex0, ey - 8 * s, ex1, ey + 14 * s], fill=115)
    ct = ct.filter(ImageFilter.GaussianBlur(12 * s))
    shadow_a = Image.fromarray(np.clip(np.asarray(sh, np.float32) + np.asarray(ct, np.float32), 0, 255).astype(np.uint8))
    shadow = Image.new("RGBA", (cw, ch), (74, 64, 52, 0))
    shadow.putalpha(shadow_a)
    canvas.alpha_composite(shadow)
    canvas.alpha_composite(obj, (ox, oy))
    # 严格裁切至暖白/深石墨切线 BAND_Y，杜绝图层向下溢出覆盖台面区
    disp_h = vis_h + pad_t + pad_b
    band_px = int(round((BAND_Y - (vy - pad_t)) * s))
    if band_px < ch:
        canvas = canvas.crop((0, 0, cw, band_px))
        disp_h = BAND_Y - (vy - pad_t)
    uri = save_png(canvas, P01, "pillow_hero")

    def P(sx: float, sy: float) -> tuple[float, float]:
        return vx + (sx - bx0) * k, vy + (sy - by0) * k

    pts = {"head": P(905, 360), "wing": P(1435, 330)}
    return uri, vx - pad_l, vy - pad_t, vis_w + pad_l + pad_r, disp_h, pts


def bake_sla_tile(dw: int, dh: int) -> str:
    """手持 SLA 光固化切片：手腕裁切边与色块右/下边对齐，看不到抠图断口。"""
    src = Image.open(ASSETS / "bionest_pillow/sla_prototype_hand.png").convert("RGBA")
    s = eff_scale(src.width, src.height, src.width, src.height, dw, dh)
    pw, ph = int(round(dw * s)), int(round(dh * s))
    bg = Image.new("RGB", (pw, ph), (228, 225, 219))
    yy = np.linspace(0, 1, ph, dtype=np.float32)[:, None]
    xx = np.linspace(0, 1, pw, dtype=np.float32)[None, :]
    g = 1.0 - 0.10 * yy - 0.06 * np.abs(xx - 0.62)
    arr = np.asarray(bg, np.float32) * g[:, :, None]
    bg = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert("RGBA")
    oh = int(ph * 1.15)
    ow = int(round(src.width * oh / src.height))
    obj = src.resize((ow, oh), Image.Resampling.LANCZOS)
    ox, oy = pw - ow, ph - oh
    a = obj.split()[3]
    sh = Image.new("L", (pw, ph), 0)
    sh.paste(a.point(lambda v: int(v * 0.38)), (ox - int(12 * s), oy + int(12 * s)))
    sh = sh.filter(ImageFilter.GaussianBlur(14 * s))
    shadow = Image.new("RGBA", (pw, ph), (60, 52, 44, 0))
    shadow.putalpha(sh)
    bg.alpha_composite(shadow)
    bg.alpha_composite(obj, (ox, oy))
    out = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
    m = Image.new("L", (pw, ph), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, pw - 1, ph - 1], radius=int(round(3 * s)), fill=255)
    out.paste(bg, (0, 0), m)
    return save_png(out, P01, "proof_sla")


def callout(tx: float, ty: float, label_y: float, num: str, label: str, color: str) -> list[str]:
    """瑞士工业规格竖直引线：1px 垂直细线从数字顶缘直落目标点，文字统一齐左排布。"""
    top = label_y - 40
    nx = tx + 14
    return [
        line(tx, top, tx, ty - 7, INK, 0.45, 1),
        circle(tx, ty, 6.5, WALL_HEX, 0.92, INK, 1.1),
        circle(tx, ty, 2.3, color),
        T(nx, label_y - 16, num, 30, INK, 600, "Outfit", -0.4),
        T(nx, label_y + 8, label, 15, INK2, 500, ls=0.2),
    ]


def bake_reddot_mark(size: int = 48) -> tuple[str, float, float]:
    """烘焙官方红点螺旋球标（等比 1:1 零拉伸，3× 超清透明 PNG 存档）。"""
    src = Image.open(ASSETS / "bionest_pillow/logo_reddot_sphere.png").convert("RGBA")
    pw = int(round(size * 3 * src.width / src.height))
    ph = size * 3
    im = src.resize((pw, ph), Image.Resampling.LANCZOS)
    return save_png(im, P01, "logo_reddot_sphere"), size * src.width / src.height, float(size)


def build_p01() -> str:
    pil_uri, px, py, pw, ph, pts = bake_pillow()
    rd_uri, rd_w, rd_h = bake_reddot_mark(48)
    tiles_y, tiles_h = 778, 208
    gap = 24
    col_w = (MR - ML - 3 * gap) // 4  # 424px 等宽四栏建筑网格
    xs = [ML + i * (col_w + gap) for i in range(4)]
    ws_ = [col_w, col_w, col_w, MR - xs[3]]
    t_sla = bake_sla_tile(ws_[0], tiles_h)
    t_wash = photo_tile(ASSETS / "bionest_pillow/scene_wash.png", ws_[1], tiles_h, P01, "proof_wash", y_bias=0.45, sat=0.82, warm=0.02)
    t_bnc = photo_tile(ASSETS / "bionest_pillow/scene_bounce.png", ws_[2], tiles_h, P01, "proof_bounce", y_bias=0.55)
    t_baby = photo_tile(ASSETS / "bionest_pillow/baby_sleeping_real.png", ws_[3], tiles_h, P01, "proof_baby", y_bias=0.30)

    title = "BioNest Pillow"

    body: list[str] = [
        rect(0, BAND_Y, W, H - BAND_Y, BAND_HEX),
        image(pil_uri, px, py, pw, ph),
    ]
    # 两处承托数据标注（与左侧红点标共锁 y=112..160 水平基准带）
    hx, hy = pts["head"]
    wx, wy = pts["wing"]
    body += callout(hx, hy, 152, "0.5–1 cm", "仰睡 · 头窝贴合高度", RED)
    body += callout(wx, wy, 152, "2–3 cm", "侧睡 · 两翼承托高度", RED)

    # 左栏：官方红点螺旋球标 + 奖项字标 / 主标题 / 三条要点
    rd_tx = ML + rd_w + 16
    body += [
        image(rd_uri, ML, 112, rd_w, rd_h),
        T(rd_tx, 134, "RED DOT AWARD", 15, INK, 700, "Outfit", 2.4),
        T(rd_tx, 158, "Winner 2026", 16, RED, 600, "Outfit", 0.8),
        T(ML - 4, 258, title, 86, INK, 600, "Outfit", -2.2),
        T(ML, 308, "3D 打印仿生婴幼儿枕", 26, INK, 500, ls=0.6),
        T(ML, 342, "两人团队 · 愉悦家纺产学研项目", 16, INK3, 400, ls=0.4),
    ]
    points = [
        ("01", "偏软易塌，内芯不能水洗", "1 岁以上婴幼儿枕承托不足易惊醒，汗渍、奶渍与螨虫难清理"),
        ("02", "寿带鸟巢仿生四瓣晶格", "借鉴寿带鸟用羽毛与地衣交织筑巢的结构，仰睡侧睡都能承托"),
        ("03", "角蛋白一体 3D 打印，可整枕水洗", "羽毛源角蛋白生物基材料，已完成 SLA 光固化切片打样"),
    ]
    y0 = 396
    row_h = 96
    col_r = 676
    for i, (n, t1, t2) in enumerate(points):
        yb = y0 + i * row_h
        body += [
            rect(ML, yb, col_r - ML, 1, INK, 0.14),
            T(ML, yb + 39, n, 15, RED, 700, "Outfit", 1.0),
            T(ML + 40, yb + 40, t1, 19, INK, 700, ls=0.3),
            T(ML + 40, yb + 71, t2, 16, INK2, 400, ls=0.2),
        ]

    # 台面：原型与使用实证（等宽四栏）
    body += [
        T(ML, 756, "原型与使用实证", 16, "#ECEAE4", 600, ls=1.2),
        T(ML + tw("原型与使用实证", "Noto Sans SC", 16, 600, 1.2) + 16, 756, "PROTOTYPE & USE", 14, "#7F8592", 600, "Outfit", 2.2),
        image(t_sla, xs[0], tiles_y, ws_[0], tiles_h),
        image(t_wash, xs[1], tiles_y, ws_[1], tiles_h),
        image(t_bnc, xs[2], tiles_y, ws_[2], tiles_h),
        image(t_baby, xs[3], tiles_y, ws_[3], tiles_h),
    ]
    caps = ["SLA 光固化切片样件", "镂空晶格，整枕可水洗", "按压回弹，贴合头颈", "适用 1 岁以上婴幼儿"]
    for x, c in zip(xs, caps):
        body.append(T(x, 1024, c, 16, "#D5D8DE", 500, ls=0.3))

    body += header("01 / 03", RED, "#7A7F88", INK, "#7A7F88", INK, 0.14, [(ML, MR)])
    return wrap_svg(body, WALL_HEX)


# ================================================================ P02 · 双国奖 (4B)

P02 = "P02_国奖双项目"
SEAM_X0, SEAM_X1 = 1147, 1157
R0 = SEAM_X1 + 48  # 右栏版心左缘

BIV_PATHS = re.findall(r'<path\s+d="([^"]+)"\s+fill="([^"]+)"',
                       (ASSETS / "bi_volador/logo_bivolador.svg").read_text(encoding="utf-8"))


def biv_logo(x: float, y: float, h: float) -> tuple[list[str], float]:
    scale = h / 219.0
    out = [f'  <g transform="translate({x:.1f},{y:.1f}) scale({scale:.5f})">']
    remap = {"#316FE7": "#6AA6FF", "#B71919": "#FF5247", "#192065": "#FFFFFF"}
    for d, fill in BIV_PATHS:
        out.append(f'    <path d="{d}" fill="{remap.get(fill.upper(), fill)}"/>')
    out.append("  </g>")
    return out, 572.0 * scale


def cinema_panel(path: Path, dw: int, dh: int, name: str, *, x0: float, y0: float, src_h: float, img_dh: float,
                 tint: tuple[int, int, int], top_h: float, top_k: float, bot_h: float, bot_k: float,
                 corners: list[tuple[float, float, float, float]] | None = None, bright: float = 0.94, sat: float = 1.0) -> str:
    """全出血剧照：按 (x0, y0, src_h) 取景，图像显示高 img_dh（< dh 时下方以同色渐隐延伸），
    预烘焙上/下暗角与可选左上角局部暗角，保证白字在 50% 缩放下仍清楚。"""
    src = Image.open(path).convert("RGB")
    k = img_dh / src_h
    src_w = dw / k
    s = eff_scale(src.width, src.height, src_w, src_h, dw, img_dh)
    pw, ph = int(round(dw * s)), int(round(dh * s))
    ih = int(round(img_dh * s))
    im = src.resize((pw, ih), Image.Resampling.LANCZOS, box=(x0, y0, x0 + src_w, y0 + src_h))
    if bright != 1.0:
        im = ImageEnhance.Brightness(im).enhance(bright)
    if sat != 1.0:
        im = ImageEnhance.Color(im).enhance(sat)
    canvas = np.zeros((ph, pw, 3), np.float32)
    canvas[:, :] = tint
    canvas[:ih] = np.asarray(im, np.float32)
    yy = (np.arange(ph, dtype=np.float32) / s)[:, None]  # 页面像素坐标
    xx = (np.arange(pw, dtype=np.float32) / s)[None, :]
    top = np.clip((top_h - yy) / top_h, 0, 1) ** 1.25 * top_k
    bot_start = img_dh - bot_h
    bot = np.clip((yy - bot_start) / bot_h, 0, 1) ** 1.15 * bot_k
    bot = np.where(yy >= img_dh, 1.0, bot)
    wgt = np.clip(top + bot, 0, 1) * np.ones_like(xx)
    for cx, cy, rad, ck in corners or []:
        d = np.sqrt((xx - cx) ** 2 + ((yy - cy) * 1.35) ** 2) / rad
        wgt = np.clip(wgt + np.clip(1 - d, 0, 1) ** 1.6 * ck, 0, 1)
    out = canvas * (1 - wgt[:, :, None]) + np.array(tint, np.float32)[None, None, :] * wgt[:, :, None]
    return save_png(Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)), P02, name)


def award_line(x: float, y: float, dot: str, text: str, color: str = "#F2F5FA") -> list[str]:
    return [circle(x + 6, y - 5.5, 6, dot), T(x + 22, y, text, 15, color, 600, ls=0.6)]


def build_p02() -> str:
    L_TINT, R_TINT = (7, 12, 22), (6, 15, 12)
    left = cinema_panel(ASSETS / "bi_volador/hero_bivolador_nb.png", SEAM_X0, H, "hero_bivolador",
                        x0=300, y0=0, src_h=1344, img_dh=1080, tint=L_TINT,
                        top_h=475, top_k=0.89, bot_h=390, bot_k=0.94,
                        corners=[(135, 280, 760, 0.72), (210, 960, 700, 0.74)], bright=0.93)
    right = cinema_panel(ASSETS / "fogleaf_biohub/hero_fogleaf_nb.png", W - SEAM_X1, H, "hero_fogleaf",
                         x0=550, y0=0, src_h=1199, img_dh=960, tint=R_TINT,
                         top_h=450, top_k=0.89, bot_h=300, bot_k=1.0,
                         corners=[(110, 270, 640, 0.66)], bright=0.95)
    th_w, th_h = 204, 132
    rim = (255, 255, 255, 38)
    t_tr = photo_tile(ASSETS / "bi_volador/scene_transition_nb.png", th_w, th_h, P02, "biv_transition", radius=3, border=rim)
    t_in = photo_tile(ASSETS / "bi_volador/scene_interior_nb.png", th_w, th_h, P02, "biv_interior", radius=3, y_bias=0.55, border=rim)
    t_cat = photo_tile(ASSETS / "fogleaf_biohub/scene_ground_cat_nb.png", th_w, th_h, P02, "fog_ground_cat", radius=3, x_bias=0.42, border=rim)

    # 上下网格（左右栏共用同一套严格基线；副标题与 P01 统一为 26px，彻底让开右栏产品叶片）
    Y_AWARD, Y_SUB, Y_ROLE = 136, 294, 328
    Y_TH, Y_CAP = 884, 1044
    Y_LAB, Y_NUM, Y_L1, Y_L2 = 892, 972, 1012, 1044

    logo, _ = biv_logo(ML, 156, 92)
    lx_th2 = SEAM_X0 - 48 - th_w
    lx_th1 = lx_th2 - 20 - th_w
    rx_th = MR - th_w

    num_l = "240"
    num_l_w = tw(num_l, "Barlow Condensed", 96, 700, 0.0)
    num_r = "3"
    num_r_w = tw(num_r, "Barlow Condensed", 96, 700, 0.0)

    body: list[str] = [
        image(left, 0, 0, SEAM_X0, H),
        image(right, SEAM_X1, 0, W - SEAM_X1, H),
        rect(SEAM_X0, 0, SEAM_X1 - SEAM_X0, H, "#06080C"),
    ]
    # ---- 左栏 BI-VOLADOR
    body += award_line(ML, Y_AWARD, "#5B95FF", "NCDA 全国高校数字艺术设计大赛 · 全国二等奖 · 2024")
    body += logo
    body += [
        T(ML, Y_SUB, "水陆无缝衔接的跨岛快线", 26, "#FFFFFF", 700, ls=0.6),
        T(ML, Y_ROLE, "主要负责设计推进与建模渲染", 16, "#D4E1F2", 400, ls=0.4),
        T(ML, Y_LAB, "一对车厢 80 人 · 每 20 分钟一班 · 客运量约", 15, "#C8D6E8", 500, ls=0.3),
        T(ML - 2, Y_NUM, num_l, 96, "#FF5247", 700, "Barlow Condensed"),
        T(ML + num_l_w + 12, Y_NUM, "人 / 小时", 22, "#FFFFFF", 700, ls=0.6),
        T(ML, Y_L1, "陆上悬挂吊轨运行，入水后展开水翼与螺旋桨", 16, "#E8EEF7", 400, ls=0.3),
        T(ML, Y_L2, "跨岛通勤不必在轨道与轮船之间反复换乘", 16, "#E8EEF7", 400, ls=0.3),
        image(t_tr, lx_th1, Y_TH, th_w, th_h),
        image(t_in, lx_th2, Y_TH, th_w, th_h),
        T(lx_th1, Y_CAP, "水陆过渡槽", 15, "#D7E0EC", 500, ls=0.3),
        T(lx_th2, Y_CAP, "观海客舱", 15, "#D7E0EC", 500, ls=0.3),
    ]
    # ---- 右栏 FogLeaf BioHub
    r_l1 = "叶片仿景天科多肉环状排列，风力蓄电单向集雾"
    r_l2 = "温湿度传感分时段控水，晨昏集水、正午防蒸发"
    r_lab = "悬挂 / 刺入 / 摆放 · 适配多体型城市动物"
    body += award_line(R0, Y_AWARD, "#4FD1A0", "全国大学生工业设计大赛 · 三等奖 · 2024")
    body += [
        T(R0 - 2, 244, "FogLeaf BioHub", 54, "#FFFFFF", 600, "Outfit", -1.0),
        T(R0, Y_SUB, "基于逆蒸腾作用的仿生集雾器", 26, "#FFFFFF", 700, ls=0.6),
        T(R0, Y_ROLE, "负责建模渲染", 16, "#CBE8DB", 400, ls=0.4),
        T(R0, Y_LAB, r_lab, 15, "#C4E4D6", 500, ls=0.3),
        T(R0 - 2, Y_NUM, num_r, 96, "#57DDA8", 700, "Barlow Condensed"),
        T(R0 + num_r_w + 12, Y_NUM, "种安装形态", 22, "#FFFFFF", 700, ls=0.6),
        T(R0, Y_L1, r_l1, 16, "#E6F1EC", 400, ls=0.3),
        T(R0, Y_L2, r_l2, 16, "#E6F1EC", 400, ls=0.3),
    ]
    r_text_r = R0 + max(
        tw(r_l1, "Noto Sans SC", 16, 400, 0.3),
        tw(r_l2, "Noto Sans SC", 16, 400, 0.3),
        tw(r_lab, "Noto Sans SC", 15, 500, 0.3),
        num_r_w + 12 + tw("种安装形态", "Noto Sans SC", 22, 700, 0.6),
    )
    if r_text_r + 24 <= rx_th:
        body += [image(t_cat, rx_th, Y_TH, th_w, th_h), T(rx_th, Y_CAP, "地面摆放模式", 15, "#D3E6DD", 500, ls=0.3)]
    else:
        print(f"  ! P02 右栏文字右缘 {r_text_r:.0f} 与缩略图 {rx_th} 冲突，已省略缩略图")

    body += header("02 / 03", "#FF5247", "#A6B1C2", "#F4F6FA", "#A6B1C2", "#FFFFFF", 0.16,
                   [(ML, SEAM_X0 - 48), (R0, MR)])
    return wrap_svg(body, "#06080C")


# ---------------------------------------------------------------- main

def main() -> None:
    OUT_FIGMA.mkdir(parents=True, exist_ok=True)
    # 一次性批量测量全部依赖宽度的文字，避免多次启停 Chromium
    measure_all([
        ("SELECTED HONORS", "Outfit", 14, 600, 2.6),
        ("01 / 03", "Outfit", 14, 600, 1.2),
        ("02 / 03", "Outfit", 14, 600, 1.2),
        ("RED DOT AWARD 2026", "Outfit", 15, 700, 2.4),
        ("原型与使用实证", "Noto Sans SC", 16, 600, 1.2),
        ("240", "Barlow Condensed", 96, 700, 0.0),
        ("3", "Barlow Condensed", 96, 700, 0.0),
        ("叶片仿景天科多肉环状排列，风力蓄电单向集雾", "Noto Sans SC", 16, 400, 0.3),
        ("温湿度传感分时段控水，晨昏集水、正午防蒸发", "Noto Sans SC", 16, 400, 0.3),
        ("悬挂 / 刺入 / 摆放 · 适配多体型城市动物", "Noto Sans SC", 15, 500, 0.3),
        ("种安装形态", "Noto Sans SC", 22, 700, 0.6),
    ])
    for page in (P01, P02):
        d = OUT_IMG / page
        if d.exists():
            for f in d.glob("*.png"):
                f.unlink()
    for name, svg in ((P01, build_p01()), (P02, build_p02())):
        p = OUT_FIGMA / f"{name}.svg"
        p.write_text(svg, encoding="utf-8")
        print(f"已生成：{p.relative_to(REPO)}（{p.stat().st_size / 1048576:.2f} MB）")


if __name__ == "__main__":
    main()
