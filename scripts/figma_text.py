#!/usr/bin/env python3
"""从 Figma 导出的 SVG 里取出页面文字，用来做文案复审、和仓库版逐页比对。

Figma 是定稿源头。图层名可能是乱码（早先导入时的编码问题），这里只读 <tspan> 里实际显示的字，不看图层名。
不调用 Figma MCP，用户自己导出 SVG（可以是文件夹或 zip）。

  python3 figma_text.py dump <Figma导出目录|zip> [-o 文案.md]   # 每页文字清单，供文案复审
  python3 figma_text.py diff <Figma导出目录|zip> <仓库SVG目录>  # 逐页列出两边对不上的句子
"""
import html, re, sys, zipfile
from pathlib import Path

def load(src):
    p = Path(src)
    if p.suffix == '.zip':
        z = zipfile.ZipFile(p)
        items = [(Path(n).name, z.read(n).decode('utf-8')) for n in z.namelist() if n.endswith('.svg') and '__MACOSX' not in n]
    else:
        items = [(f.name, f.read_text('utf-8')) for f in p.glob('*.svg')]
    pages = {}
    for name, s in items:
        m = re.match(r'P?(\d+)', name)
        if m: pages[int(m.group(1))] = (name, texts(s))
    return pages

def texts(svg):
    out = []
    for m in re.finditer(r'<text\b[^>]*>(.*?)</text>', svg, re.S):
        lines = [html.unescape(re.sub(r'<[^>]+>', '', t)).strip() for t in re.findall(r'<tspan\b[^>]*>(.*?)</tspan>', m.group(1), re.S)]
        if not lines: lines = [html.unescape(re.sub(r'<[^>]+>', '', m.group(1))).strip()]
        para = ''
        for ln in filter(None, lines):  # 中文直接接上，英文之间补空格
            para += (' ' if para and para[-1].isascii() and ln[0].isascii() else '') + ln
        if para: out.append(para)
    return out

norm = lambda t: re.sub(r'\s+', '', t)

def dump(src, out=None):
    md = []
    for n, (name, ts) in sorted(load(src).items()):
        md.append(f'## {name}\n')
        md += [f'- {t}' for t in ts] + ['']
    text = '\n'.join(md)
    Path(out).write_text(text, 'utf-8') if out else print(text)

def diff(fsrc, rsrc):
    F, R = load(fsrc), load(rsrc)
    same = 0
    for n in sorted(F.keys() | R.keys()):
        if n not in R: print(f'P{n:02d} 仓库没有这一页（{F[n][0]}）'); continue
        if n not in F: print(f'P{n:02d} Figma 导出里没有这一页（{R[n][0]}）'); continue
        ft, rt = [norm(t) for t in F[n][1]], [norm(t) for t in R[n][1]]
        fj, rj = ''.join(ft), ''.join(rt)
        only_f = [t for t in F[n][1] if norm(t) not in rj]
        only_r = [t for t in R[n][1] if norm(t) not in fj]
        if not only_f and not only_r: same += 1; continue
        print(f'P{n:02d} {F[n][0]} ↔ {R[n][0]}')
        for t in only_f: print(f'   Figma：{t}')
        for t in only_r: print(f'   仓库 ：{t}')
    print(f'\n一致 {same} 页')

if __name__ == '__main__':
    a = sys.argv[1:]
    if len(a) >= 2 and a[0] == 'dump': dump(a[1], a[3] if len(a) > 3 and a[2] == '-o' else None)
    elif len(a) == 3 and a[0] == 'diff': diff(a[1], a[2])
    else: print(__doc__)
