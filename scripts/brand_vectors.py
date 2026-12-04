#!/usr/bin/env python3
"""品牌原始矢量封装（直接读取仓库内无损原始 SVG 路径，等比缩放绝不拉伸）。"""
from __future__ import annotations

import re
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BIV_SVG = ROOT / "assets" / "bi_volador" / "logo_bivolador.svg"

# 原始画框尺寸（来自 Figma Group 237720.svg）
BIV_VB_W = 572.0
BIV_VB_H = 219.0
BIV_MARK_H = 113.2


@lru_cache(maxsize=1)
def _load_biv_paths() -> list[tuple[str, str]]:
    raw = BIV_SVG.read_text(encoding="utf-8")
    paths = re.findall(r'<path\s+d="([^"]+)"\s+fill="([^"]+)"', raw)
    if not paths:
        raise RuntimeError(f"未能从 {BIV_SVG} 解析出 <path> 元素")
    return paths


def bivolador_logo(
    x: float,
    y: float,
    h: float,
    *,
    variant: str = "dark",
    mark_only: bool = False,
) -> tuple[str, float, float]:
    """返回 BI-VOLADOR 原始矢量 <g> 字符串与精确渲染宽高 (w, h)。

    variant:
      - "dark": 深色海面背景适配版（飞鱼蓝提亮 #4C8EFF、BI 提亮 #EE4540、-VOLADOR 冷白 #F4F7FC）
      - "original": 原展板亮底色（#316FE7 / #B71919 / #192065）
      - "mono_light": 全冷白单色版
    """
    paths = _load_biv_paths()
    src_h = BIV_MARK_H if mark_only else BIV_VB_H
    scale = h / src_h
    out_w = BIV_VB_W * scale

    color_map_dark = {
        "#316FE7": "#4C8EFF",
        "#B71919": "#EE4540",
        "#192065": "#F4F7FC",
    }

    lines = [f'  <g transform="translate({x:.2f},{y:.2f}) scale({scale:.6f})">']
    for idx, (d, fill) in enumerate(paths):
        if mark_only and idx >= 3:
            continue
        f_up = fill.upper()
        if variant == "dark":
            col = color_map_dark.get(f_up, fill)
        elif variant == "mono_light":
            col = "#F4F7FC"
        else:
            col = fill
        lines.append(f'    <path d="{d}" fill="{col}" />')
    lines.append("  </g>")
    return "\n".join(lines), out_w, h
