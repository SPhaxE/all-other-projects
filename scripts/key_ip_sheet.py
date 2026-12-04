#!/usr/bin/env python3
"""IP 插画绿幕 / 品红幕自动抠图、去溢色与多姿态角色板切分工具。

用法：
  python3 scripts/key_ip_sheet.py /path/to/aigc_assets.zip
  python3 scripts/key_ip_sheet.py /path/to/aigc_dir/

规则：
  - 文件名以 S0 / K2 / K6 开头的整幅底板自动跳过抠图，规范为 16:9 存入 assets/ip/。
  - 文件名以 K1 / K3 / K4 / K5 / K7 / K8 / F0 开头的前景素材，自动检测四角底色（#00FF00 绿幕或 #FF00FF 品红幕），
    执行色距抠图 + 柔和抗锯齿 + 边界去溢色（despill），并对多姿态板按连通区域切分为独立透明 PNG。
  - 自动输出带编号的切分核对表 out/img/ip_contact_sheet.png 供目视核对。
"""
from __future__ import annotations

import shutil
import sys
import tempfile
import zipfile
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
OUT_IP = ROOT / "assets" / "ip"
OUT_CONTACT = ROOT / "out" / "img" / "ip_contact_sheet.png"

PLATE_PREFIXES = ("S0", "K2", "K6")
SINGLE_PREFIXES = ("K4", "F0")
IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp"}


def detect_key_mode(rgb: np.ndarray) -> str:
    """检查图片四角颜色，判断是绿幕（green）还是品红幕（magenta）。"""
    h, w, _ = rgb.shape
    m = max(8, min(h, w) // 40)
    corners = np.concatenate([
        rgb[:m, :m].reshape(-1, 3),
        rgb[:m, -m:].reshape(-1, 3),
        rgb[-m:, :m].reshape(-1, 3),
        rgb[-m:, -m:].reshape(-1, 3),
    ], axis=0)
    med = np.median(corners, axis=0)
    r, g, b = float(med[0]), float(med[1]), float(med[2])
    green_score = g - max(r, b)
    magenta_score = min(r, b) - g
    if magenta_score > green_score and magenta_score > 45:
        return "magenta"
    if green_score > 45:
        return "green"
    return "auto_corner"


def chroma_key_and_despill(im: Image.Image, mode: str | None = None) -> Image.Image:
    """执行纯色背景抠图（仅抠连通到外边缘的背景区域，保护角色内部色）+ 边界去溢色。"""
    rgb = np.array(im.convert("RGB"), dtype=np.float32)
    h, w, _ = rgb.shape
    if mode is None:
        mode = detect_key_mode(rgb)

    r, g, b = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]

    if mode == "green":
        # 绿幕优势度：G 超出 max(R, B) 的幅度
        key_dom = g - np.maximum(r, b)
        # 粗背景候选：显著偏绿
        bg_cand = (key_dom > 32.0) & (g > 110.0)
        soft_lo, soft_hi = 18.0, 68.0
    elif mode == "magenta":
        # 品红幕优势度：min(R, B) 超出 G 的幅度
        key_dom = np.minimum(r, b) - g
        bg_cand = (key_dom > 32.0) & (r > 110.0) & (b > 110.0)
        soft_lo, soft_hi = 18.0, 68.0
    else:
        # 兜底：按四角中位色欧氏距离
        corner = np.median(
            np.concatenate([rgb[:12, :12].reshape(-1, 3), rgb[:12, -12:].reshape(-1, 3)], axis=0),
            axis=0,
        )
        dist = np.linalg.norm(rgb - corner[None, None, :], axis=2)
        key_dom = 255.0 - dist
        bg_cand = dist < 42.0
        soft_lo, soft_hi = 195.0, 232.0

    # 从四条画布边缘做 BFS 泛洪，确保只剔除外部连通背景（不误伤角色内部局部同色）
    visited = np.zeros((h, w), dtype=bool)
    q: deque[tuple[int, int]] = deque()
    for x in range(w):
        for y in (0, h - 1):
            if bg_cand[y, x] and not visited[y, x]:
                visited[y, x] = True
                q.append((y, x))
    for y in range(h):
        for x in (0, w - 1):
            if bg_cand[y, x] and not visited[y, x]:
                visited[y, x] = True
                q.append((y, x))

    while q:
        cy, cx = q.popleft()
        for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
            if 0 <= ny < h and 0 <= nx < w and not visited[ny, nx] and bg_cand[ny, nx]:
                visited[ny, nx] = True
                q.append((ny, nx))

    # 膨胀外部背景 4px 形成边缘过渡带，只在过渡带应用软 alpha 与去溢色
    ext_bg_img = Image.fromarray((visited * 255).astype(np.uint8), mode="L")
    edge_zone = np.array(ext_bg_img.filter(ImageFilter.MaxFilter(9)), dtype=np.uint8) > 0

    alpha = np.ones((h, w), dtype=np.float32)
    alpha[visited] = 0.0
    t = np.clip((key_dom - soft_lo) / max(1.0, (soft_hi - soft_lo)), 0.0, 1.0)
    soft_a = 1.0 - t
    band = edge_zone & (~visited)
    alpha[band] = np.minimum(alpha[band], soft_a[band])

    # 去溢色（Despill）：消除边缘绿/品红镶边
    out_rgb = rgb.copy()
    if mode == "green":
        cap = np.maximum(r, b)
        spill = np.maximum(0.0, g - cap)
        mask_sp = edge_zone & (spill > 0)
        out_rgb[:, :, 1][mask_sp] = cap[mask_sp]
    elif mode == "magenta":
        # 品红溢色同时拉低 R 与 B，以 G 与均值压平
        avg_rb = 0.5 * (r + b)
        spill = np.maximum(0.0, np.minimum(r, b) - g)
        mask_sp = edge_zone & (spill > 0)
        out_rgb[:, :, 0][mask_sp] = np.minimum(r[mask_sp], g[mask_sp] + 0.35 * np.abs(r[mask_sp] - b[mask_sp]))
        out_rgb[:, :, 2][mask_sp] = np.minimum(b[mask_sp], g[mask_sp] + 0.35 * np.abs(r[mask_sp] - b[mask_sp]))
        _ = avg_rb

    # 极细微 0.6px 羽化使锯齿顺滑
    a_u8 = np.clip(alpha * 255.0, 0, 255).astype(np.uint8)
    a_img = Image.fromarray(a_u8, mode="L").filter(ImageFilter.GaussianBlur(radius=0.5))
    a_arr = np.array(a_img, dtype=np.uint8)
    a_arr[a_arr < 10] = 0

    rgba = np.dstack([np.clip(out_rgb, 0, 255).astype(np.uint8), a_arr])
    return Image.fromarray(rgba, mode="RGBA")


def split_sprites(rgba: Image.Image, min_area: int = 1600, merge_gap: int = 24) -> list[tuple[int, int, int, int]]:
    """按连通块（先适度形态膨胀合并近邻部件如飞鱼尾线/小点）切分多姿态角色表，按从上到下、从左到右排序。"""
    a = np.array(rgba.split()[3], dtype=np.uint8)
    h, w = a.shape
    # 降采样 4× 做快速膨胀和连通块搜索
    scale = 4
    sw, sh = max(1, w // scale), max(1, h // scale)
    small = Image.fromarray((a > 24).astype(np.uint8) * 255, mode="L").resize((sw, sh), Image.Resampling.NEAREST)
    k = max(3, (merge_gap // scale) * 2 + 1)
    if k % 2 == 0:
        k += 1
    dil = np.array(small.filter(ImageFilter.MaxFilter(k)), dtype=np.uint8) > 0

    vis = np.zeros_like(dil)
    boxes: list[tuple[int, int, int, int]] = []
    for y in range(sh):
        for x in range(sw):
            if not dil[y, x] or vis[y, x]:
                continue
            q = deque([(y, x)])
            vis[y, x] = True
            x0 = x1 = x
            y0 = y1 = y
            cnt = 0
            while q:
                cy, cx = q.popleft()
                cnt += 1
                if cx < x0:
                    x0 = cx
                if cx > x1:
                    x1 = cx
                if cy < y0:
                    y0 = cy
                if cy > y1:
                    y1 = cy
                for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
                    if 0 <= ny < sh and 0 <= nx < sw and dil[ny, nx] and not vis[ny, nx]:
                        vis[ny, nx] = True
                        q.append((ny, nx))
            if cnt * scale * scale >= min_area:
                # 映射回原图坐标，并在原图精确贴紧非透明外接框
                pad = merge_gap // 2 + 6
                bx0 = max(0, x0 * scale - pad)
                by0 = max(0, y0 * scale - pad)
                bx1 = min(w, (x1 + 1) * scale + pad)
                by1 = min(h, (y1 + 1) * scale + pad)
                sub = a[by0:by1, bx0:bx1] > 18
                ys, xs = np.where(sub)
                if len(xs) >= min_area // 2:
                    tx0 = max(0, bx0 + int(xs.min()) - 6)
                    ty0 = max(0, by0 + int(ys.min()) - 6)
                    tx1 = min(w, bx0 + int(xs.max()) + 7)
                    ty1 = min(h, by0 + int(ys.max()) + 7)
                    boxes.append((tx0, ty0, tx1, ty1))

    # 按行（容差 140px）再按列排序
    boxes.sort(key=lambda b: (b[1] // 140, b[0]))
    return boxes


def build_contact_sheet(saved_files: list[Path], dest: Path) -> None:
    if not saved_files:
        return
    cols = 4
    tw, th, pad, header = 340, 260, 20, 44
    rows = (len(saved_files) + cols - 1) // cols
    cw = cols * tw + (cols + 1) * pad
    ch = rows * (th + header) + (rows + 1) * pad
    sheet = Image.new("RGB", (cw, ch), (18, 22, 36))
    draw = ImageDraw.Draw(sheet)

    for idx, p in enumerate(saved_files):
        r, c = divmod(idx, cols)
        x0 = pad + c * (tw + pad)
        y0 = pad + r * (th + header + pad)
        # 棋盘格底（一眼看清透明边有无绿/品红残留）
        tile = Image.new("RGB", (tw, th), (28, 33, 50))
        td = ImageDraw.Draw(tile)
        for yy in range(0, th, 20):
            for xx in range(0, tw, 20):
                if ((xx // 20) + (yy // 20)) % 2 == 0:
                    td.rectangle([xx, yy, xx + 19, yy + 19], fill=(38, 44, 66))
        im = Image.open(p).convert("RGBA")
        im.thumbnail((tw - 16, th - 16), Image.Resampling.LANCZOS)
        tile.paste(im, ((tw - im.width) // 2, (th - im.height) // 2), im.split()[3])
        sheet.paste(tile, (x0, y0))
        draw.rectangle([x0, y0, x0 + tw, y0 + th], outline=(110, 130, 170), width=1)
        draw.text((x0 + 6, y0 + th + 10), f"{p.name} ({im.width}x{im.height})", fill=(235, 240, 250))

    dest.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(dest, optimize=True)


def process_input(src: Path) -> None:
    OUT_IP.mkdir(parents=True, exist_ok=True)
    tmpdir: Path | None = None
    try:
        if src.is_file() and src.suffix.lower() == ".zip":
            tmpdir = Path(tempfile.mkdtemp(prefix="ip_sheet_"))
            with zipfile.ZipFile(src) as z:
                z.extractall(tmpdir)
            scan_dir = tmpdir
        elif src.is_dir():
            scan_dir = src
        else:
            raise FileNotFoundError(f"输入路径无效：{src}")

        imgs = sorted(
            p for p in scan_dir.rglob("*")
            if p.is_file() and p.suffix.lower() in IMAGE_EXTS and not p.name.startswith(".") and "__MACOSX" not in p.parts
        )
        if not imgs:
            print("未找到任何图片文件。")
            return

        saved: list[Path] = []
        for p in imgs:
            stem = p.stem
            up = stem.upper()
            im = Image.open(p)

            if any(up.startswith(pref) for pref in PLATE_PREFIXES):
                out_p = OUT_IP / f"{stem}.png"
                im.convert("RGB").save(out_p, format="PNG", optimize=True)
                print(f"[底板直存] {p.name} -> {out_p.relative_to(ROOT)} ({im.size[0]}x{im.size[1]})")
                saved.append(out_p)
                continue

            mode = detect_key_mode(np.array(im.convert("RGB"), dtype=np.float32))
            keyed = chroma_key_and_despill(im, mode=mode)

            if any(up.startswith(pref) for pref in SINGLE_PREFIXES):
                # 单独裁紧非透明区域
                a = np.array(keyed.split()[3]) > 18
                ys, xs = np.where(a)
                if len(xs) > 0:
                    keyed = keyed.crop((max(0, int(xs.min()) - 6), max(0, int(ys.min()) - 6),
                                        min(keyed.width, int(xs.max()) + 7), min(keyed.height, int(ys.max()) + 7)))
                out_p = OUT_IP / f"{stem}.png"
                keyed.save(out_p, format="PNG", optimize=True)
                print(f"[单图抠色:{mode}] {p.name} -> {out_p.relative_to(ROOT)} ({keyed.size[0]}x{keyed.size[1]})")
                saved.append(out_p)
            else:
                boxes = split_sprites(keyed)
                if len(boxes) <= 1:
                    out_p = OUT_IP / f"{stem}.png"
                    if len(boxes) == 1:
                        keyed = keyed.crop(boxes[0])
                    keyed.save(out_p, format="PNG", optimize=True)
                    print(f"[单件抠色:{mode}] {p.name} -> {out_p.relative_to(ROOT)} ({keyed.size[0]}x{keyed.size[1]})")
                    saved.append(out_p)
                else:
                    for idx, box in enumerate(boxes, start=1):
                        sub = keyed.crop(box)
                        out_p = OUT_IP / f"{stem}_{idx:02d}.png"
                        sub.save(out_p, format="PNG", optimize=True)
                        saved.append(out_p)
                    print(f"[多件切分:{mode}] {p.name} -> {len(boxes)} 张独立透明 PNG ({stem}_01..{len(boxes):02d}.png)")

        build_contact_sheet(saved, OUT_CONTACT)
        print(f"核对表已生成：{OUT_CONTACT.relative_to(ROOT)}（共 {len(saved)} 张素材）")
    finally:
        if tmpdir and tmpdir.exists():
            shutil.rmtree(tmpdir, ignore_errors=True)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法：python3 scripts/key_ip_sheet.py <zip文件或目录>")
        raise SystemExit(1)
    process_input(Path(sys.argv[1]))
