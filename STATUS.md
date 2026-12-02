# 现状 · 作品集获奖与延展作品（all-other-projects）

> **开工先读这一页**，它是现状的唯一入口。收工推 `main` 时在同一个提交里覆盖更新本页（写现状、下一步、待确认，不追加流水）。
> _Updated: 2026-12-02 · 窗口 20261202-1（仓库初始化完成：规则体系、目录结构、事实模板、跨平台素材扫描与 Figma 安全 SVG 工具链已就绪，已写入 `HANDOFF.md` 等待作者在本地投放 `raw/` 素材后由本地 Agent 直接开工）_

## 1. 四个作品集仓库总览
- **主项目一 · 慢牛 Milo**（`gymlog`）：20 页，暂定稿收官
- **主项目二 · 食律 NutriFlow**（`shilv-nutriflow`）：15 页（`f93ca80`），暂定稿收官
- **主项目三 · 莫停泊 MoGimBo**（`MoGimBo`）：17 页（`7082bd5`），暂定稿收官
- **延展模块 · 获奖与视传作品（本仓库 `all-other-projects`）**：仓库已初始化，合计主项目 52 页基础上补充外部权威背书与视觉广度

## 2. 当前阶段：仓库就绪，等待本地投放素材
- [x] 建立统一规则入口（`GEMINI.md` 为唯一真相源，`CLAUDE.md` / `AGENTS.md` 指向它，同步 `.gemini/`、主本工作手册 `docs/portfolio-manual-2026-10-17.md` 与去 AI 味规则 `docs/writing-rules-no-ai-tone.md`）
- [x] 建立 `raw/` 五个项目本地素材投放目录，并在 `.gitignore` 中忽略大体积原始源文件（PSD/PPTX/PDF/3D/大原图），确保本地整理无 Git 体积负担
- [x] 提供开箱即用跨平台工具脚本：`scripts/inspect_raw.py`（盘点 + 无损抽图）、`scripts/svg_lint.py`（Figma 安全检查 + AI 味初筛）、`scripts/render_preview.py`（1920×1080 渲染 + 总览图）、`scripts/pack_figma.py`（扁平 SVG 打包）、`scripts/figma_text.py`（Figma 读字比对）
- [x] 建立事实登记表模板 `docs/project-facts.md` 与三主项目视觉锚点速查 `docs/style-anchor.md`
- [ ] 作者在本地将素材放入 `raw/01_*` ～ `raw/05_*`
- [ ] 本地 Agent 运行 `inspect_raw.py` 盘点原图、核实 `docs/project-facts.md`、与作者拍板页数与构图方案
- [ ] 低保真方案（带真实草稿文案）确认 → 高保真 SVG 生成 → `svg_lint.py` 全绿 → 预览验收 → 首导单页 Figma 像素比对

## 3. 待作者核对项（详见 `docs/project-facts.md`）
1. `BioNest Pillow`（红点 Winner）：准确获奖年份与类别（Design Concept / Product Design？）、个人职责、是否含传感器/App 等软硬交互。
2. `BI-VOLADOR` 水陆轻轨概念设计（未来设计师 NCDA 全国二等奖）：获奖年份、团队/个人职责、核心体验亮点。
3. 仿生积水设备概念设计（全国大学生工业设计大赛三等奖）：核对准确项目全称是「积水」还是「集水」、获奖年份与分工。
4. `Mix&Match` 模块化厨房收纳盒（上图杯）：核对准确竞赛全称（作者语音原文「上图被」）、获奖等级与年份、分工。
5. 个人视觉传达作业：放入 `raw/05_visual_communication/` 后共同筛选完成度最高的 2–4 件，以及是否单占 1 页还是并入末尾集锦页。
6. 最终页数策略：常规互联网 C 端交互岗默认推荐 **2–3 页收束**（+ 总封面/目录页前置露出 Red Dot Winner）；是否同时需要面向智能硬件 / IoT / 大健康 / 车企岗的 2–3 页扩展变体。

## 4. 文档与工具索引
- 规则与流程：`GEMINI.md`、`docs/portfolio-manual-2026-10-17.md`、`docs/writing-rules-no-ai-tone.md`
- 交接与事实：`HANDOFF.md`、`docs/project-facts.md`、`docs/style-anchor.md`
- 工具脚本：`scripts/inspect_raw.py`、`scripts/svg_lint.py`、`scripts/render_preview.py`、`scripts/pack_figma.py`、`scripts/figma_text.py`
