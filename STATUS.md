# 现状 · 作品集获奖与延展作品（all-other-projects）

> **开工先读这一页**，它是现状的唯一入口。收工推 `main` 时在同一个提交里覆盖更新本页（写现状、下一步、待确认，不追加流水）。
> _Updated: 2026-12-03 · 窗口 20261202-3（作者最终拍板「B1 黑金对角破框 + A2 中轴纪念碑剧场」全域曜石黑双联定稿方案；完成四通道绿幕/粉页 VFX 展开书合成并入库 `assets/visual_communication/book_spread_chroma_rgba.png`；2× 超清 100% Figma 安全 `P01_获奖产品精选.svg` 与 `P02_视觉传达精选.svg` 均已 0 错误 0 警告通过自检、目视验收并打包交付）_

## 1. 四个作品集仓库总览
- **主项目一 · 慢牛 Milo**（`gymlog`）：20 页，暂定稿收官
- **主项目二 · 食律 NutriFlow**（`shilv-nutriflow`）：15 页（`f93ca80`），暂定稿收官
- **主项目三 · 莫停泊 MoGimBo**（`MoGimBo`）：17 页（`7082bd5`），暂定稿收官
- **延展模块 · 获奖与视传作品（本仓库 `all-other-projects`）**：**2 页暂定稿收官（`B1 + A2` 全域曜石黑双联剧场，与主项目 Milo 首尾呼应；全本合计 54 页）**

## 2. 作者拍板的终版构图与事实口径
- **通用规范**：严格遵循前中后三景空间纵深 + **6:3:1** 视觉比例；极简文字、零中英文括号 `()` `（）` `[]` `【】`、零个人信息、100% Figma 安全左对齐 SVG。
- **`P01_获奖产品精选.svg`（方案 B1 · 黑金对角破框）**：
  - 全域曜石黑高定聚光影棚，后景暗金属巨字 `2026`；
  - **60% 右下破框发光主角**：`01 BioNest Pillow`（`RED DOT WINNER 2026` · 愉悦家纺产学研项目 · 两人组），1340px 破框纯程序化 3D 枕头（右缘已精确裁齐 1920 零溢出）+ 前景透明手持 SLA 晶格切片破框叠压 + 婴儿睡姿实拍 + 3 条激光结构引导线；
  - **30% 左侧暗夜发光双奖纵廊**：`02 BI-VOLADOR`（`2024 未来设计师 NCDA 全国二等奖` · 主要设计推进 · 建模渲染，3 张 2.1 同源大片错层叠加）+ `03 FogLeaf BioHub`（`2024 全国大学生工业设计大赛三等奖` · 建模渲染，2 张 2.1 同源大片错层叠加）；
  - **10% 视觉焦点**：红点正红 `#E30613` 徽章与红色晶格激光引导线。
- **`P02_视觉传达精选.svg`（方案 A2 · 中轴纪念碑剧场）**：
  - 曜石黑剧场中心聚光（顶栏与 P01 像素级对齐），后景居中压印 `FUTURE` 巨字 + 左右对称退景《DUNE》/《ARRIVAL》垂幕海报；
  - **60% 正中聚光书籍主舞台**：封面+封底双精装书（`book_covers_rgba.png`）+ 四通道绿幕/粉页 VFX 精确抠图与 4× 曲面贴页展开书（`book_spread_chroma_rgba.png`）；
  - **前景 + 10% 焦距点**：左下高反差《GET OUT》破框切入 + 4 条亮黄 `#E8F458` / 电蓝 `#7FB5FF` 对称封面封底负形结构引导线。

## 3. 完成状态
- [x] `out/figma/P01_获奖产品精选.svg`（B1 2× 高保真，`svg_lint.py` 0 错误 0 警告、零括号、零画布溢出）
- [x] `out/figma/P02_视觉传达精选.svg`（A2 2× 高保真，`svg_lint.py` 0 错误 0 警告、零括号、零画布溢出）
- [x] `out/preview/P01_获奖产品精选.png`、`out/preview/P02_视觉传达精选.png`、`out/preview/总览.jpg` 渲染与逐项目视验收通过
- [x] `out/zip/` 扁平 Figma SVG 压缩包已打包就绪
- [ ] 待作者拖入 Figma 文件 `https://www.figma.com/design/2o6rg4zbPea65HyHOjxHMz` 完成首导验收（如需微调，直接改 `scripts/gen_p01_awards.py` / `scripts/gen_p02_visuals.py` 重出）

## 4. 关键素材与脚本索引
- 透明底精修母版（全部入库可跨机复现）：`assets/bionest_pillow/hero_pillow_dark_rgba.png`、`assets/visual_communication/book_covers_rgba.png`、`assets/visual_communication/book_spread_chroma_rgba.png`
- 3D 建模与渲染脚本：`scripts/gen_bionest_hybrid.py`、`scripts/render_bionest_hybrid.py`、`scripts/gen_bionest_tpms.py`
- 高保真页面生成脚本：`scripts/gen_p01_awards.py`、`scripts/gen_p02_visuals.py`
- 校验与打包脚本：`scripts/svg_lint.py`、`scripts/render_preview.py`、`scripts/pack_figma.py`、`scripts/figma_text.py`
