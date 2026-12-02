# 现状 · 作品集获奖与延展作品（all-other-projects）

> **开工先读这一页**，它是现状的唯一入口。收工推 `main` 时在同一个提交里覆盖更新本页（写现状、下一步、待确认，不追加流水）。
> _Updated: 2026-12-02 · 窗口 20261202-3（按作者最新反馈将视觉传达合并收束为单页 `P03_视觉传达精选.svg`：重制封面/封底双书同框与 4× 清晰度摊开内容跨页，取消单页书籍与 8 组形象底栏，改用 4 条极细矢量引导线直接在封面与封底指明负形创意，全页极简文案且零括号；全绿通过 `svg_lint.py` 并重新打包）_

## 1. 四个作品集仓库总览
- **主项目一 · 慢牛 Milo**（`gymlog`）：20 页，暂定稿收官
- **主项目二 · 食律 NutriFlow**（`shilv-nutriflow`）：15 页（`f93ca80`），暂定稿收官
- **主项目三 · 莫停泊 MoGimBo**（`MoGimBo`）：17 页（`7082bd5`），暂定稿收官
- **延展模块 · 获奖与视传作品（本仓库 `all-other-projects`）**：收束为 **3 页**（P01 红点高光 + P02 双奖延展 + P03 视觉传达精选；暂不含 Mix&Match 收纳盒，全本合计 55 页）

## 2. 作者最新硬偏好（全模块通用）
- **极简文字**：能用画面与视觉层次讲清就不堆说明字，删掉多余页脚与重复标题。
- **严禁使用括号**：全页文案不得出现中英文括号 `()` `（）` `[]` `【】`。
- **书籍装帧呈现**：不单占一页，与 3 张概念海报合并为 P03；仅用 2 张清晰实体书摄影同时呈现封面、封底与高清晰度内容页，不用单独拆出 8 组形象条，直接在封面与封底上用细引导线指明。

## 3. 当前进度
- [x] 全量素材精选压轻入库 `assets/`（`bionest_pillow`、`bi_volador`、`fogleaf_biohub`、`visual_communication`）
- [x] 核实事实写入 `docs/project-facts.md`，全盘方案与 Nano Banana 提示词见 `docs/optimization-plan-and-prompts.md`
- [x] 视觉传达合并收束为单页 `out/figma/P03_视觉传达精选.svg`（`7.66 MB`，`svg_lint.py` 0 错误 0 警告，零括号）：
  - 左半精确齐边三联概念海报：《Get Out》（16:9 拼写精修）+ 《DUNE》（9:16 精修）+ 《Arrival》（2:3 银灰墨雾精修）
  - 右半无缝暗炭展台书籍双景：
    - 上：`assets/visual_communication/book_covers_dual_hq.png`（封面 + 无腰封遮挡封底双书同框，封底白字已高清重印，4 条 Figma 矢量引导线直接指向封面外剪影/字内衍生形象与封底负形镂空/8 组剪影）
    - 下：`assets/visual_communication/book_spread_hq.png`（4× 真实字体排版重绘的第 1 章章节页 + 历史回顾正文版式页，沿真实书页拱弧与纸面光影贴合，小字清晰可读）
  - 预览：`out/preview/P03_视觉传达精选.png`；Figma 扁平包：`out/zip/all-other-projects-figma-SVG.zip`（`5.79 MB`）
- [ ] 作者目视验收新版单页 P03（并拖单页进 Figma 做首导 1× PNG 像素比对）
- [ ] 推进 **P01 `BioNest Pillow`** 与 **P02 `BI-VOLADOR × FogLeaf BioHub`**（Nano Banana 主图重渲染 → 低保真拍板 → 高保真 SVG → 全量打包验收）

## 4. 待作者确认项
1. **新版单页 P03 验收**：确认海报+书籍合并版构图、内容页清晰度、4 条封面/封底引导线与极简文案是否满意；是否需微调书名口径。
2. **`BioNest Pillow`（P01）**：红点准确组别（`Design Concept` / `Product Design`）、获奖年份、个人/团队分工，以及是否提供官方 Red Dot Winner 徽标原图。
3. **`BI-VOLADOR` 与 `FogLeaf BioHub`（P02）**：各自获奖年份、赛区（大工赛国赛/省赛）、个人/团队分工。
4. **`04 · Mix&Match` 收纳盒**：本轮暂搁置，后续若补充再议。

## 5. 文档、素材与脚本索引
- 规则与方案：`GEMINI.md`、`HANDOFF.md`、`docs/project-facts.md`、`docs/optimization-plan-and-prompts.md`、`docs/style-anchor.md`
- 已入库素材：`assets/bionest_pillow/`、`assets/bi_volador/`、`assets/fogleaf_biohub/`、`assets/visual_communication/`
- 生成脚本：`scripts/gen_p03_visuals.py`
- 工具脚本：`scripts/svg_lint.py`、`scripts/render_preview.py`、`scripts/pack_figma.py`、`scripts/figma_text.py`
