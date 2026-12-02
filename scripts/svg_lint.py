#!/usr/bin/env python3
"""Figma 安全 SVG 结构校验 + 去 AI 味文案初筛（零第三方依赖，跨平台）。

用法：
  python3 scripts/svg_lint.py                    # 默认检查 out/figma/*.svg
  python3 scripts/svg_lint.py out/figma/P01.svg  # 检查指定文件或目录
"""
from __future__ import annotations

import html
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DIR = ROOT / "out" / "figma"

ALLOWED_FONTS = {
    "Noto Sans SC",
    "Noto Serif SC",
    "Barlow Condensed",
    "Outfit",
    "JetBrains Mono",
}

MAX_FILE_BYTES = 15 * 1024 * 1024

# 来自 docs/writing-rules-no-ai-tone.md 与 docs/portfolio-manual-2026-10-17.md §5.3
AI_TONE_PATTERNS = [
    (r"不是[^，。；\n]{1,18}而是", "「不是…而是…」对称句式（可改为正面直接表述）"),
    (r"而不是", "「而不是」句式"),
    (r"众所周知|随着[^，。]{0,16}(?:不断|快速)发展|综上所述", "开头/结尾套话"),
    (r"赋能|抓手|一站式|沉浸式|闭环|打造", "宣传腔/互联网行话"),
    (r"极其|非常|彻底|极致|完美|无痛|轻松|最科学|完全个体化", "级别修饰/强化词"),
    (r"保证用户体验|提升用户体验|vibe\s*coding", "空泛套话或禁用词"),
    (r"其实|说白了|搞定|很香|挺好的", "过于口语化"),
]

STRUCT_BANS = [
    (re.compile(r"<filter[\s>]|\sfilter\s*=|filter\s*:", re.I), "禁用 <filter>/filter（Figma 导入不可靠，请预烘焙进 PNG）"),
    (re.compile(r"<mask[\s>]|\smask\s*=", re.I), "禁用 <mask>（Figma 导入易出现硬接缝，请烘进 PNG alpha 或用 clipPath）"),
    (re.compile(r"<foreignObject[\s>]", re.I), "禁用 <foreignObject>"),
    (re.compile(r"<style[\s>]", re.I), "禁用 <style>（请改写为内联属性）"),
    (re.compile(r"\sclass\s*=", re.I), "禁用 class 属性（请改写为内联属性）"),
    (re.compile(r"mix-blend-mode|isolation\s*:", re.I), "禁用混合模式（请烘焙进位图）"),
    (re.compile(r"var\(--"), "禁用 CSS 变量 var(--*)"),
    (re.compile(r"@font-face", re.I), "禁用 @font-face"),
    (re.compile(r"<radialGradient[^>]*\sf[xy]\s*=", re.I), "禁用径向渐变焦点 fx/fy（Figma 会丢）"),
]


def local_tag(tag: str) -> str:
    return tag.rsplit("}", 1)[-1] if "}" in tag else tag


def lint_file(path: Path) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warns: list[str] = []

    size = path.stat().st_size
    if size > MAX_FILE_BYTES:
        errors.append(f"单页体积超 15 MB 上限：{size / (1024 * 1024):.2f} MB")

    raw = path.read_text(encoding="utf-8")

    for pat, msg in STRUCT_BANS:
        if pat.search(raw):
            errors.append(msg)

    if re.search(r'stop-color="#000000"\s+stop-opacity="0"', raw, re.I):
        warns.append('渐变含黑色 0 透明停止点（Figma 会向黑色插值发灰，改用相邻色 + stop-opacity="0"）')

    try:
        root = ET.fromstring(raw)
    except ET.ParseError as exc:
        errors.append(f"XML 解析失败：{exc}")
        return errors, warns

    w = root.attrib.get("width", "").replace("px", "").strip()
    h = root.attrib.get("height", "").replace("px", "").strip()
    vb = re.sub(r"\s+", " ", root.attrib.get("viewBox", "").strip())
    if w != "1920" or h != "1080" or vb != "0 0 1920 1080":
        errors.append(f'画布必须为 1920×1080 且与 viewBox 一致（当前 width="{w}" height="{h}" viewBox="{vb}"）')

    bad_fonts: set[str] = set()
    jpeg_count = 0
    small_fs = 0

    for elem in root.iter():
        tag = local_tag(elem.tag)

        if tag == "image":
            if "opacity" in elem.attrib:
                errors.append("<image> 不得写 opacity（Figma 会丢掉，请把透明度预乘进 PNG alpha）")
            href = elem.attrib.get("href") or elem.attrib.get("{http://www.w3.org/1999/xlink}href") or ""
            if href.startswith("data:image/jpeg"):
                jpeg_count += 1

        if tag == "text":
            if any(local_tag(c.tag) == "tspan" for c in elem):
                errors.append("发现 <text> 内嵌套 <tspan>（Figma 会压成首段样式并丢字距，请拆为独立 <text>）")

            anchor = elem.attrib.get("text-anchor", "").strip().lower()
            if anchor in {"middle", "end"}:
                errors.append(f'发现非左对齐 <text text-anchor="{anchor}">（一律左对齐并用实测坐标）')

            ff = elem.attrib.get("font-family", "").strip().strip("'\"")
            if ff:
                primary = ff.split(",")[0].strip().strip("'\"")
                if primary and primary not in ALLOWED_FONTS:
                    bad_fonts.add(primary)

            fs_raw = elem.attrib.get("font-size", "").replace("px", "").strip()
            if fs_raw:
                try:
                    fs_val = float(fs_raw)
                    if fs_val < 14 and "data-fs-ok" not in elem.attrib:
                        small_fs += 1
                except ValueError:
                    pass

            text_val = html.unescape("".join(elem.itertext()))
            if "  " in text_val:
                errors.append(f"文字包含连续空格：「{text_val[:40]}」")

            if "data-copy-ok" not in elem.attrib:
                for pat_s, reason in AI_TONE_PATTERNS:
                    if re.search(pat_s, text_val, re.I):
                        warns.append(f"文案提示（{reason}）：「{text_val.strip()[:50]}」")

    if bad_fonts:
        warns.append("存在非既定 Figma 字体（确认 Figma 文件已安装）：" + ", ".join(sorted(bad_fonts)))
    if jpeg_count:
        warns.append(f"含 {jpeg_count} 处 JPEG 位图（按最新规范优先用 PNG；若为纯底图无透明需确认清晰度）")
    if small_fs:
        warns.append(f"有 {small_fs} 处文字 font-size < 14 px（1920 画布建议注释 ≥ 14 px、正文 ≥ 16 px）")

    return errors, warns


def collect_targets(args: list[str]) -> list[Path]:
    if not args:
        return sorted(DEFAULT_DIR.glob("*.svg")) if DEFAULT_DIR.exists() else []
    out: list[Path] = []
    for a in args:
        p = Path(a)
        if p.is_dir():
            out.extend(sorted(p.glob("*.svg")))
        elif p.is_file():
            out.append(p)
    return out


def main() -> int:
    files = collect_targets(sys.argv[1:])
    if not files:
        print("未找到可检查的 .svg 文件（默认目录：out/figma/）。")
        return 0

    bad = 0
    for f in files:
        errors, warns = lint_file(f)
        status = f"{len(errors)} 错误" if errors else "通过"
        warn_s = f"，{len(warns)} 提示" if warns else ""
        print(f"{f.name}: {status}{warn_s}")
        for e in errors:
            print(f"  ✗ {e}")
        for w in warns:
            print(f"  ! {w}")
        if errors:
            bad += 1
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
