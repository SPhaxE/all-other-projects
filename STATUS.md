# 现状 · 作品集获奖与延展作品（all-other-projects）

> **开工先读这一页**，它是现状的唯一入口。收工推 `main` 时在同一个提交里覆盖更新本页（写现状、下一步、待确认，不追加流水）。
> _Updated: 2026-12-02 · 窗口 20261202-3（2 页高保真终版全部生成完毕并打包交付：`out/figma/P01_获奖产品精选.svg` 与 `out/figma/P02_视觉传达精选.svg` 均 0 错误 0 警告、零括号、100% Figma 安全，全量预览目视验收通过，已打包至 `out/zip/` 待作者拖入 Figma 验收）_

## 1. 四个作品集仓库总览
- **主项目一 · 慢牛 Milo**（`gymlog`）：20 页，暂定稿收官
- **主项目二 · 食律 NutriFlow**（`shilv-nutriflow`）：15 页（`f93ca80`），暂定稿收官
- **主项目三 · 莫停泊 MoGimBo**（`MoGimBo`）：17 页（`7082bd5`），暂定稿收官
- **延展模块 · 获奖与视传作品（本仓库 `all-other-projects`）**：**2 页定稿收官**（`P01_获奖产品精选.svg` + `P02_视觉传达精选.svg`；暂不含 Mix&Match 收纳盒，全本合计 54 页）

## 2. 作者已拍板的硬规则与定稿事实口径
- **极简文字 + 严禁使用括号**：全两页文案零中英文括号 `()` `（）` `[]` `【】`，无冗余页脚与个人信息。
- **`01 BioNest Pillow`**：2026 Red Dot Winner · 两人组 · 愉悦家纺产学研项目；1920×1080 纯程序化双层复合 3D 枕头（1,393 组 QuadriFlow 曲率流线四瓣封闭表皮 + 3D `I-WP` 极小曲面内芯，48 采样 Cycles 暖白棚拍）无缝融底 + 3 条结构引导线 + 婴儿实景与 SLA 样片实拍（零 AI 重绘）。
- **`02 BI-VOLADOR`**：2024 未来设计师 NCDA 全国二等奖 · 主要设计推进 · 建模渲染；3 张 Nano Banana 2.1 同源大片（海岸跨岛主图 + 水陆过渡槽 + 海面平视客舱内饰）。
- **`03 FogLeaf BioHub`**：2024 全国大学生工业设计大赛三等奖 · 建模渲染；2 张 Nano Banana 2.1 同源大片（树枝晨雾鸣禽饮水主图 + 城市公园流浪猫地面饮水场景；已按作者决定去掉单独底座图）。
- **`04 视觉传达精选`（`P02`）**：深炭黑画廊底，左侧 3 张电影/时尚概念海报 + 右侧《走向未来的视觉传达设计》封面封底同框与 4× 清晰摊开内页 + 4 条封面/封底负形结构引导线。

## 3. 完成状态
- [x] `out/figma/P01_获奖产品精选.svg`（高保真 1920×1080 暖白画廊底，`svg_lint.py` 0 错误 0 警告、零括号）
- [x] `out/figma/P02_视觉传达精选.svg`（高保真 1920×1080 深炭黑画廊底，已由原 P03 顺位重命名，`svg_lint.py` 0 错误 0 警告、零括号）
- [x] `out/preview/P01_获奖产品精选.png`、`out/preview/P02_视觉传达精选.png`、`out/preview/总览.jpg` 渲染与逐项目视验收通过
- [x] `out/zip/` 扁平 Figma SVG 压缩包已打包就绪
- [ ] 待作者拖入 Figma 文件 `https://www.figma.com/design/2o6rg4zbPea65HyHOjxHMz` 完成首导验收（如需微调，只改对应生成脚本重新导出）

## 4. 文档、素材与脚本索引
- 规则与事实：`GEMINI.md`、`HANDOFF.md`、`docs/project-facts.md`、`docs/style-anchor.md`、`docs/writing-rules-no-ai-tone.md`
- 3D 建模与渲染脚本：`scripts/gen_bionest_hybrid.py`、`scripts/render_bionest_hybrid.py`、`scripts/gen_bionest_tpms.py`
- 高保真页面生成脚本：`scripts/gen_p01_awards.py`、`scripts/gen_p02_visuals.py`
- 工具脚本：`scripts/svg_lint.py`、`scripts/render_preview.py`、`scripts/pack_figma.py`、`scripts/figma_text.py`
