#!/usr/bin/env python3
"""扫描 raw/ 本地素材投放区并生成盘点表，支持无损抽出 PPTX / PDF / PSD 内的原图。

用法：
  python3 scripts/inspect_raw.py                          # 打印盘点表到终端
  python3 scripts/inspect_raw.py -o docs/asset-inventory.md
  python3 scripts/inspect_raw.py --extract                # 无损抽出内嵌原图到 assets/extracted/
"""
from __future__ import annotations

import argparse
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "raw"
EXTRACT_DIR = ROOT / "assets" / "extracted"

IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".tif", ".tiff", ".bmp"}
DOC_EXTS = {".pptx", ".pdf", ".psd", ".psb", ".ai", ".svg"}
IGNORE_NAMES = {"README.md", ".gitkeep", ".DS_Store", "Thumbs.db", "desktop.ini"}

try:
    from PIL import Image  # type: ignore
except ImportError:
    Image = None

try:
    import pypdf  # type: ignore
except ImportError:
    pypdf = None

try:
    from psd_tools import PSDImage  # type: ignore
except ImportError:
    PSDImage = None


def fmt_size(num_bytes: int) -> str:
    if num_bytes >= 1024 * 1024:
        return f"{num_bytes / (1024 * 1024):.2f} MB"
    if num_bytes >= 1024:
        return f"{num_bytes / 1024:.1f} KB"
    return f"{num_bytes} B"


def inspect_image(path: Path) -> str:
    if Image is None:
        return f"{fmt_size(path.stat().st_size)}（未装 Pillow，跳过分辨率读取）"
    try:
        with Image.open(path) as im:
            w, h = im.size
            mode = im.mode
            has_alpha = "A" in mode or ("transparency" in im.info)
            alpha_tag = "透明通道" if has_alpha else "无透明"
            quality = "高清" if max(w, h) >= 2000 else ("中清" if max(w, h) >= 1200 else "偏小")
            return f"{w}×{h} · {mode} · {alpha_tag} · {quality} · {fmt_size(path.stat().st_size)}"
    except Exception as exc:
        return f"读取失败({exc}) · {fmt_size(path.stat().st_size)}"


def inspect_pptx(path: Path, project_name: str, do_extract: bool) -> tuple[str, list[str]]:
    notes: list[str] = []
    media_count = 0
    slide_count = 0
    try:
        with zipfile.ZipFile(path) as zf:
            names = zf.namelist()
            slides = sorted(
                n for n in names if re.match(r"^ppt/slides/slide\d+\.xml$", n)
            )
            media = sorted(
                n for n in names if n.startswith("ppt/media/") and not n.endswith("/")
            )
            slide_count = len(slides)
            media_count = len(media)

            # 提取幻灯片文本摘要，便于核对项目事实
            slide_texts: list[str] = []
            for s in slides:
                root = ET.fromstring(zf.read(s))
                texts = [t.text.strip() for t in root.iter() if t.tag.endswith("}t") and t.text and t.text.strip()]
                if texts:
                    slide_texts.append(f"{Path(s).stem}: " + " / ".join(texts[:8]))
            if slide_texts:
                notes.append("PPTX 文本预览：" + "；".join(slide_texts[:5]))

            if do_extract and media:
                out_dir = EXTRACT_DIR / project_name / f"{path.stem}_pptx"
                out_dir.mkdir(parents=True, exist_ok=True)
                for m in media:
                    dest = out_dir / Path(m).name
                    dest.write_bytes(zf.read(m))
                notes.append(f"已无损抽出 {len(media)} 张原图 → `{out_dir.relative_to(ROOT).as_posix()}`")
        return f"{slide_count} 页 · 内嵌媒体 {media_count} 个 · {fmt_size(path.stat().st_size)}", notes
    except Exception as exc:
        return f"PPTX 解析失败({exc})", notes


def inspect_pdf(path: Path, project_name: str, do_extract: bool) -> tuple[str, list[str]]:
    notes: list[str] = []
    if pypdf is None:
        return f"{fmt_size(path.stat().st_size)}（装 `pip install pypdf` 可自动查页数、读字与抽原图）", notes
    try:
        reader = pypdf.PdfReader(str(path))
        pages = len(reader.pages)
        img_total = 0
        text_snippets: list[str] = []
        out_dir = EXTRACT_DIR / project_name / f"{path.stem}_pdf"
        for idx, page in enumerate(reader.pages, 1):
            txt = (page.extract_text() or "").strip()
            if txt and len(text_snippets) < 3:
                one_line = re.sub(r"\s+", " ", txt)[:120]
                text_snippets.append(f"P{idx}: {one_line}")
            try:
                imgs = list(page.images)
            except Exception:
                imgs = []
            img_total += len(imgs)
            if do_extract and imgs:
                out_dir.mkdir(parents=True, exist_ok=True)
                for j, img in enumerate(imgs, 1):
                    ext = Path(img.name).suffix or ".png"
                    (out_dir / f"p{idx:02d}_{j:02d}{ext}").write_bytes(img.data)
        if text_snippets:
            notes.append("PDF 文本预览：" + "；".join(text_snippets))
        if do_extract and img_total:
            notes.append(f"已抽出 {img_total} 张内嵌图 → `{out_dir.relative_to(ROOT).as_posix()}`")
        return f"{pages} 页 · 内嵌图 {img_total} 张 · {fmt_size(path.stat().st_size)}", notes
    except Exception as exc:
        return f"PDF 解析失败({exc})", notes


def inspect_psd(path: Path, project_name: str, do_extract: bool) -> tuple[str, list[str]]:
    notes: list[str] = []
    if PSDImage is None:
        return f"{fmt_size(path.stat().st_size)}（装 `pip install psd-tools pillow` 可自动按图层导出无损 PNG）", notes
    try:
        psd = PSDImage.open(str(path))
        layers = [ly for ly in psd.descendants() if ly.is_visible() and not ly.is_group()]
        if do_extract and layers:
            out_dir = EXTRACT_DIR / project_name / f"{path.stem}_psd"
            out_dir.mkdir(parents=True, exist_ok=True)
            exported = 0
            for idx, ly in enumerate(layers, 1):
                try:
                    im = ly.composite()
                    if im and max(im.size) >= 120:
                        safe = re.sub(r"[^\w\u4e00-\u9fff-]+", "_", ly.name).strip("_") or f"layer_{idx}"
                        im.save(out_dir / f"{idx:02d}_{safe[:40]}.png")
                        exported += 1
                except Exception:
                    continue
            notes.append(f"已按可见图层导出 {exported} 张 PNG → `{out_dir.relative_to(ROOT).as_posix()}`")
        return f"{psd.width}×{psd.height} · 可见非组图层 {len(layers)} 个 · {fmt_size(path.stat().st_size)}", notes
    except Exception as exc:
        return f"PSD 解析失败({exc})", notes


def scan(do_extract: bool) -> str:
    lines = [
        "# 本地素材盘点报告（自动生成）",
        "",
        f"> 扫描目录：`{RAW_DIR.relative_to(ROOT).as_posix()}/`",
        f"> 可选依赖状态：Pillow={'已装' if Image else '未装'} · pypdf={'已装' if pypdf else '未装'} · psd-tools={'已装' if PSDImage else '未装'}",
        "",
    ]
    if not RAW_DIR.exists():
        lines.append("未找到 `raw/` 目录。")
        return "\n".join(lines) + "\n"

    subdirs = sorted(p for p in RAW_DIR.iterdir() if p.is_dir())
    total_files = 0

    for proj in subdirs:
        files = sorted(
            f for f in proj.rglob("*") if f.is_file() and f.name not in IGNORE_NAMES
        )
        lines.append(f"## {proj.name}（{len(files)} 个文件）")
        if not files:
            lines.append("- _暂无素材，等待作者放入本地文件。_")
            lines.append("")
            continue

        total_files += len(files)
        extra_notes: list[str] = []
        lines.append("| 相对路径 | 类型 | 规格与画质 |")
        lines.append("|---|---|---|")
        for f in files:
            rel = f.relative_to(proj).as_posix()
            ext = f.suffix.lower()
            if ext in IMAGE_EXTS:
                detail = inspect_image(f)
                kind = "图片"
            elif ext == ".pptx":
                detail, notes = inspect_pptx(f, proj.name, do_extract)
                kind = "PPTX"
                extra_notes.extend(notes)
            elif ext == ".pdf":
                detail, notes = inspect_pdf(f, proj.name, do_extract)
                kind = "PDF"
                extra_notes.extend(notes)
            elif ext in {".psd", ".psb"}:
                detail, notes = inspect_psd(f, proj.name, do_extract)
                kind = "PSD"
                extra_notes.extend(notes)
            elif ext == ".svg":
                detail = f"矢量 SVG · {fmt_size(f.stat().st_size)}"
                kind = "SVG"
            else:
                detail = fmt_size(f.stat().st_size)
                kind = ext.lstrip(".").upper() or "文件"
            lines.append(f"| `{rel}` | {kind} | {detail} |")
        if extra_notes:
            lines.append("")
            for n in extra_notes:
                lines.append(f"- {n}")
        lines.append("")

    lines.append(f"---\n共发现 **{total_files}** 个素材文件。")
    return "\n".join(lines) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description="扫描 raw/ 素材目录，可选无损抽出内嵌原图")
    ap.add_argument("-o", "--output", type=Path, help="把盘点报告写入指定 Markdown 文件")
    ap.add_argument("--extract", action="store_true", help="无损抽出 PPTX/PDF/PSD 内嵌图片到 assets/extracted/")
    args = ap.parse_args()

    report = scan(do_extract=args.extract)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(report, encoding="utf-8")
        print(f"已写入盘点报告：{args.output}")
    else:
        print(report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
