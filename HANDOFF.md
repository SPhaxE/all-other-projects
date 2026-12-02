# 临时交接 · 作品集获奖与延展作品（all-other-projects）

> **只在窗口做到一半、要交给下一个窗口 / 本地 Agent 时才写**；做完后重置为「无待交接」。
> _Updated: 2026-12-02 · 窗口 20261202-1_

## 当前状态：有待交接（云端窗口 20261202-1 → 本地 Agent 开工）

### 在做什么
作者已完成三套主项目（慢牛 Milo 20 页、食律 15 页、莫停泊 17 页，共 52 页），现新建本仓库 `SPhaxE/all-other-projects`，准备在本地把 **4 个获奖项目 + 个人视觉传达作业** 的原始素材放入 `raw/`，由**本地 Agent 读取仓库与本地素材直接开工**，产出可一比一拖入 Figma 的 1920×1080 作品集页面。

### 做到哪了
- 已完成并推上 `main`：
  - 仓库规则（`GEMINI.md` / `CLAUDE.md` / `AGENTS.md`）、子代理定义（`.gemini/`）、共享规范（`docs/portfolio-manual-2026-10-17.md`、`docs/writing-rules-no-ai-tone.md`）、视觉锚点（`docs/style-anchor.md`）与事实登记模板（`docs/project-facts.md`）已全部配置完毕。
  - 本地素材投放区 `raw/01_*` ～ `raw/05_*` 已建好且已在 `.gitignore` 忽略二进制大文件。
  - 五个跨平台工具脚本已就绪并通过基础自检：`scripts/inspect_raw.py`、`scripts/svg_lint.py`、`scripts/render_preview.py`、`scripts/pack_figma.py`、`scripts/figma_text.py`。
- 待作者在本地操作：将原始素材复制到 `raw/` 对应子目录。

### 本地 Agent 接手第一步（按顺序照做）
1. **定窗口号**：按 `GEMINI.md` 规则取新窗口号（查当天 git log，设 `git config user.name <窗口号>`）。
2. **盘点本地素材**：运行
   ```bash
   python3 scripts/inspect_raw.py -o docs/asset-inventory.md
   ```
   查看 `raw/` 下每个项目的无字原图分辨率、透明通道、PPTX/PSD/PDF 源文件内容。如果原图嵌在 `.pptx` / `.pdf` / `.psd` 里，运行：
   ```bash
   python3 scripts/inspect_raw.py --extract
   ```
   把无损内嵌图拆到 `assets/extracted/` 查看筛选。
3. **补全事实表并向作者确认**：结合从展板/PPTX/证书读到的真实文字，填写 [`docs/project-facts.md`](docs/project-facts.md)，把读不到或有歧义的点（尤其 `BioNest Pillow` 是否含软硬交互、奖项准确年份/等级、「积水/集水」「上图杯」准确名称、个人分工）一次性列出来向作者确认，**不臆造任何奖项或职责**。
4. **共同拍板页数与节奏**：
   - **默认推荐（互联网 C 端交互 / UX 校招常规版）**：严格控制增量在 **2–3 页**（不把总作品集撑破 60 页）：
     - P01：`BioNest Pillow` — 红点 Winner 单页 Hero 高光展板（强视觉主图 + Red Dot 官方标 + 核心问题与体验/交互亮点 + 角色年份）
     - P02：其他获奖作品集锦（`BI-VOLADOR` 水陆轻轨 + 仿生积水/集水设备 + `Mix&Match` 模块化厨房收纳盒，每项 1 张最强渲染图 + 奖项 + 1 句核心设计点）
     - P03（可选，视素材质量定）：个人视觉传达精选（精选 2–4 件最顶作品，宁缺毋滥；若件数少也可与获奖延展统筹布局）
     - 附带：建议作者在合集总封面 / 目录页前置亮出「Red Dot Winner」，避免红点背书只藏在 50 多页之后。
   - **岗位定制变体（按需）**：若作者需要投智能硬件 / IoT / 大健康 / 车企岗，且 `BioNest Pillow` 或 `BI-VOLADOR` 有充分的软硬交互/体验逻辑，可额外做 2–3 页精讲版（单放变体目录，投递时替换精简主项目）。
5. **低保真先行 → 高保真出图**：
   - 先做带**真实草稿文案**的低保真版式草图（输出到 `out/lofi/`）发作者看图拍板。
   - 拍板后挑选要上版的轻量精修原图（预烘焙投影/透明通道的 PNG）放进 `assets/<项目名>/` 入库，写 Python/Node 生成脚本产出 `out/figma/*.svg` 与 `out/img/<页名>/*.png`。
6. **自检、预览与打包**：
   ```bash
   python3 scripts/svg_lint.py out/figma
   python3 scripts/render_preview.py
   python3 scripts/pack_figma.py
   ```
   先让作者拖单页进 Figma 导出 1× PNG 做逐像素验收，无误后再批量导入；全部完成后在推 `main` 的同一提交里更新 `STATUS.md` 并把本页重置为「无待交接」。

### 坑和判断
- **绝不直接照搬工业设计竞赛展板文案**：展板偏造型/结构/材料黑话，必须按 HR 视角与 `docs/writing-rules-no-ai-tone.md` 改写为「问题 → 体验/交互解法 → 获奖结果」，每页给 HR 的重点不超过 3 个。
- **不放个人姓名与联系方式**：按作者 2026-10-19 决定，项目内页不放个人信息（仅留给独立总封面）。
- **字体与 Figma 兼容**：优先用 `Noto Sans SC`（Figma 无基线偏移）；若用 `Noto Serif SC` 粗体需套用基线补偿 `y -= 0.166 * fs - 1.26` 并在首导时单页验收；严禁 `<tspan>` 混排、`<filter>`、`<mask>`、`<image opacity>`；徽标 Logo 严禁拉伸。
- **Git 体积防爆**：原始大文件只留在本地 `raw/` 与 `assets/extracted/`（已 `.gitignore`），只把最终上版用的压缩/裁剪后透明 PNG 放进 `assets/<项目名>/` 入库。

### 怎么验证
- `python3 scripts/svg_lint.py out/figma` 退出码为 0（0 错误，警告逐条确认）。
- `python3 scripts/render_preview.py` 输出 `out/preview/*.png` 与 `out/preview/总览.jpg`，逐页肉眼检查对齐、留白、无截断、无重叠。
- 作者拖首张新版式 SVG 进 Figma 导出 1× PNG，与 `out/preview/` 像素比对一致。

---

## 写交接时用这个模板（完成本阶段后重置为「无待交接」）

```markdown
## 当前状态：无待交接

当前没有做到一半的任务。现状、下一步与待确认事项均在 `STATUS.md`。
```
