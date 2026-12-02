# 现状 · 作品集获奖与延展作品（all-other-projects）

> **开工先读这一页**，它是现状的唯一入口。收工推 `main` 时在同一个提交里覆盖更新本页（写现状、下一步、待确认，不追加流水）。
> _Updated: 2026-12-02 · 窗口 20261202-3（作者拍板获奖产品部分合为 1 页，全延展模块收束为黄金 2 页：P01 获奖产品精选 + P02 视觉传达精选；已完成 `BioNest Pillow` 暖白画廊级 Nano Banana 主图入库 `assets/bionest_pillow/hero_pillow_nb.png`，`BI-VOLADOR` 与 `FogLeaf BioHub` 因 `gemini-3.1-flash-image` 4 小时配额上限暂待配额恢复或作者外部出图回传，可先出单页低保真构图拍板）_

## 1. 四个作品集仓库总览
- **主项目一 · 慢牛 Milo**（`gymlog`）：20 页，暂定稿收官
- **主项目二 · 食律 NutriFlow**（`shilv-nutriflow`）：15 页（`f93ca80`），暂定稿收官
- **主项目三 · 莫停泊 MoGimBo**（`MoGimBo`）：17 页（`7082bd5`），暂定稿收官
- **延展模块 · 获奖与视传作品（本仓库 `all-other-projects`）**：收束为 **2 页**（P01 获奖产品精选 + P02 视觉传达精选；暂不含 Mix&Match 收纳盒，全本合计 54 页）

## 2. 作者最新硬偏好（全模块通用）
- **极简文字**：能用画面与视觉层次讲清就不堆说明字，删掉多余页脚与重复标题。
- **严禁使用括号**：全页文案不得出现中英文括号 `()` `（）` `[]` `【】`。
- **高密度收束**：获奖工业产品 3 项合为 1 页（暖白画廊底 `#F6F5F2`），视觉传达 4 项合为 1 页（深炭黑 `#0E0F12`）。

## 3. 当前进度
- [x] 全量素材精选压轻入库 `assets/`（`bionest_pillow`、`bi_volador`、`fogleaf_biohub`、`visual_communication`）
- [x] 视觉传达合并收束单页 `out/figma/P03_视觉传达精选.svg`（作者已确认先定当前版本，后续随终版编号顺位整理为 P02 或保留；0 错误 0 警告、零括号；打包在 `out/zip/all-other-projects-figma-SVG.zip`）
- [x] `BioNest Pillow` Nano Banana 暖白画廊棚拍主图已生成并验真入库 `assets/bionest_pillow/hero_pillow_nb.png`（轮廓与四瓣晶格 100% 忠实原模型）
- [ ] `BI-VOLADOR` 与 `FogLeaf BioHub` 两张 Nano Banana 升维主图（当前账号 `gemini-3.1-flash-image` 触 4 小时配额上限，等待恢复或作者用 `docs/optimization-plan-and-prompts.md` Prompt 02/03 外部生成回传）
- [ ] 单页「获奖产品精选」低保真构图方案（`out/lofi/`）拍板 → 高保真 Figma 安全 SVG → 全量自检与 2 页打包交付

## 4. 待作者确认项
1. **单页「获奖产品精选」推进方式**：是否先用已完成的 `BioNest` 新主图 + 另外两项现有高清图先出低保真构图拍板，同时等生图配额恢复（或外部生成回传 `BI-VOLADOR` / `FogLeaf` 两张主图）再无缝替换？
2. **事实口径补齐**（未确认项不编造）：
   - `BioNest Pillow`：红点准确组别（`Design Concept` / `Product Design`）、获奖年份、分工，以及是否有官方 Red Dot Winner 徽标原图。
   - `BI-VOLADOR` 与 `FogLeaf BioHub`：各自获奖年份、大工赛赛区（国赛/省赛）、分工。

## 5. 文档、素材与脚本索引
- 规则与方案：`GEMINI.md`、`HANDOFF.md`、`docs/project-facts.md`、`docs/optimization-plan-and-prompts.md`、`docs/style-anchor.md`
- 已入库素材：`assets/bionest_pillow/`（含新 `hero_pillow_nb.png`）、`assets/bi_volador/`、`assets/fogleaf_biohub/`、`assets/visual_communication/`
- 生成脚本：`scripts/gen_p03_visuals.py`
- 工具脚本：`scripts/svg_lint.py`、`scripts/render_preview.py`、`scripts/pack_figma.py`、`scripts/figma_text.py`
