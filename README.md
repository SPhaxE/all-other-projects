# all-other-projects · 作品集获奖与延展作品仓

本仓库用于整理、设计并生成作品集末尾的**「获奖与延展作品（Selected Awards & Visual Works）」**模块（以及按需制作的总封面 / 目录页、岗位定制扩展页），与三个主项目仓库协同使用：
- 慢牛 Milo（`gymlog`，20 页）
- 食律 NutriFlow（`shilv-nutriflow`，15 页）
- 莫停泊 MoGimBo（`MoGimBo`，17 页）

## 本地快速上手（3 步让本地 Agent 直接开工）

1. **克隆仓库到本地**：
   ```bash
   git clone https://github.com/SPhaxE/all-other-projects.git
   cd all-other-projects
   ```
2. **把各项目的本地素材直接丢进 `raw/` 对应目录**（`raw/` 下的图片、PSD、PPTX、PDF 等大文件已被 `.gitignore` 自动忽略，**放心直接放原文件，不会误传爆仓库**）：
   - `raw/01_bionest_pillow_reddot/` — BioNest Pillow（红点 Winner）：无字高清渲染图 / 透明底 PNG / 原展板 PDF 或 PPTX / Red Dot 官方标或获奖证书
   - `raw/02_bi_volador_ncda/` — BI-VOLADOR 水陆轻轨概念设计（未来设计师 NCDA 全国二等奖）
   - `raw/03_bionic_water_device_id/` — 仿生积水/集水设备概念设计（全国大学生工业设计大赛三等奖）
   - `raw/04_mix_and_match_kitchen/` — Mix&Match 模块化厨房收纳盒（上图杯）
   - `raw/05_visual_communication/` — 个人视觉传达作业（放入你最满意的若干件高清成品图）
3. **打开本地 Agent（Claude Code / Gemini CLI / Codex / Cursor 等），直接说**：
   > 「读取 `GEMINI.md`、`STATUS.md` 和 `HANDOFF.md`，先扫描 `raw/` 里的本地素材并整理盘点表，然后按流程开工。」

## 目录速查

| 路径 | 用途 | 是否进 Git |
|---|---|---|
| `GEMINI.md` / `CLAUDE.md` / `AGENTS.md` | 规则入口（单一真相源在 `GEMINI.md`） | 是 |
| `STATUS.md` / `HANDOFF.md` | 当前进度与阶段交接 | 是 |
| `docs/` | 作品集工作手册、去 AI 味规范、项目事实表、视觉锚点 | 是 |
| `raw/` | **本地原始素材投放区**（大原图/PSD/PPTX/PDF 直接丢这里） | 仅保留说明文件 |
| `assets/` | 经筛选、抽图、去底后的上版精选轻量素材 | 是（`extracted/` 除外） |
| `scripts/` | 素材盘点/抽图、Figma 安全 SVG 校验、预览渲染、打包脚本 | 是 |
| `out/` | 低保真（`lofi/`）、Figma 安全 SVG（`figma/`）、预览图（`preview/`）、单图（`img/`） | 是（`zip/` 除外） |

## 推荐本地 Python 依赖（按需安装）

```bash
pip install pillow pypdf psd-tools playwright
playwright install chromium
```
> 仅跑基础扫描和 `svg_lint.py` 只需 Python 3 标准库；安装 `pillow` / `pypdf` / `psd-tools` 后可自动读取图片尺寸与透明通道，并无损抽出 `.pptx` / `.pdf` / `.psd` 里的内嵌原图；安装 `playwright` 后可直接本地渲染 1920×1080 预览图。
