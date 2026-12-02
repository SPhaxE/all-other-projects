# 现状 · 作品集获奖与延展作品（all-other-projects）

> **开工先读这一页**，它是现状的唯一入口。收工推 `main` 时在同一个提交里覆盖更新本页（写现状、下一步、待确认，不追加流水）。
> _Updated: 2026-12-02 · 窗口 20261202-2（完成全量素材拆图并精选入库 `assets/`；视觉传达板块拆分为 P03 概念海报展墙 + P04 书籍装帧全景两页并全绿通过 `svg_lint.py`；已写入云端接棒 `HANDOFF.md`，准备移交云端继续 P01/P02）_

## 1. 四个作品集仓库总览
- **主项目一 · 慢牛 Milo**（`gymlog`）：20 页，暂定稿收官
- **主项目二 · 食律 NutriFlow**（`shilv-nutriflow`）：15 页（`f93ca80`），暂定稿收官
- **主项目三 · 莫停泊 MoGimBo**（`MoGimBo`）：17 页（`7082bd5`），暂定稿收官
- **延展模块 · 获奖与视传作品（本仓库 `all-other-projects`）**：规划 **4 页收束**（P01 红点高光 + P02 双奖延展 + P03 概念海报展墙 + P04 书籍装帧全景；暂不含 Mix&Match 收纳盒，全本合计 56 页）

## 2. 当前进度（本地整理与视觉传达两页已完成，移交云端续做 P01 / P02）
- [x] 从本地 `最终1/最终1~4.ai` 无损拆出 `BioNest Pillow` 全部原图与实拍打样图，精选压轻入库 `assets/bionest_pillow/`
- [x] 从 Figma 节点 `366:2` 提取 `BI-VOLADOR`、`FogLeaf BioHub` 与视觉传达全套高清原图，精选压轻入库 `assets/bi_volador/`、`assets/fogleaf_biohub/`、`assets/visual_communication/`（云端无需本地 `raw/` 即可完整开发）
- [x] 核实事实写入 `docs/project-facts.md`，制定全盘优化大框架与 Nano Banana 提示词工程 `docs/optimization-plan-and-prompts.md`
- [x] 完成视觉传达 4 件王牌精修：
  - `《Get Out》` 16:9 原像素克隆无损修正 `PRODUCED` / `WELCOME.”`
  - `《DUNE》` 9:16 清除截断弧形字 + 锐化 Rick Owens 靴子与落地影
  - `《Arrival》` 2:3 升级有机银灰墨雾底图 + 等比衬线重排
  - `《走向未来的视觉传达设计》` 产出 3 套暗炭展台 3D 实体书摄影（封面+章节页已做真中文字透视替换、封底剪影+实体腰封、目录跨页）+ 护封全展开图 + 无损提取 8 组字内负形衍生形象条
- [x] 生成视觉传达双页 Figma 安全 SVG（按作者要求：极简文案、页面本身具备视觉传达美感、书籍全套页面完整展示）：
  - `out/figma/P03_视觉传达_概念海报.svg`（`svg_lint.py` 0 错误 0 警告）
  - `out/figma/P04_视觉传达_书籍装帧.svg`（`svg_lint.py` 0 错误 0 警告）
  - 对应预览 `out/preview/P03_视觉传达_概念海报.png`、`out/preview/P04_视觉传达_书籍装帧.png` 与打包 `out/zip/all-other-projects-figma-SVG.zip`
- [ ] 作者目视验收 P03 / P04（并拖单页进 Figma 做首导 1× PNG 像素比对）
- [ ] 云端窗口按 `docs/optimization-plan-and-prompts.md` 推进 **P01 `BioNest Pillow`** 与 **P02 `BI-VOLADOR × FogLeaf BioHub`**（Nano Banana 主图重渲染 → 低保真拍板 → 高保真 SVG → 全量打包验收）

## 3. 待作者向云端窗口确认项
1. **P03 / P04 验收与微调**：确认两页预览效果；确认书籍标题口径保持封面实印的「走向未来的视觉传达设计」，还是改为「走向世界」。
2. **`BioNest Pillow`（P01）**：红点准确组别（`Design Concept` / `Product Design`）、获奖年份、个人/团队分工，以及是否提供官方 Red Dot Winner 徽标原图。
3. **`BI-VOLADOR` 与 `FogLeaf BioHub`（P02）**：各自获奖年份、赛区（大工赛国赛/省赛）、个人/团队分工。
4. **`04 · Mix&Match` 收纳盒**：按作者要求本轮暂搁置，后续若补充再议。

## 4. 文档、素材与脚本索引
- 规则与方案：`GEMINI.md`、`HANDOFF.md`、`docs/project-facts.md`、`docs/optimization-plan-and-prompts.md`、`docs/style-anchor.md`
- 云端已入库素材：`assets/bionest_pillow/`、`assets/bi_volador/`、`assets/fogleaf_biohub/`、`assets/visual_communication/`
- 生成脚本：`scripts/gen_p03_posters.py`、`scripts/gen_p04_book.py`
- 工具脚本：`scripts/svg_lint.py`、`scripts/render_preview.py`、`scripts/pack_figma.py`、`scripts/figma_text.py`
