# 现状 · 作品集获奖与延展作品（all-other-projects）

> **开工先读这一页**，它是现状的唯一入口。收工推 `main` 时在同一个提交里覆盖更新本页（写现状、下一步、待确认，不追加流水）。
> _Updated: 2026-12-02 · 窗口 20261202-3（完成细密表面版 1920×1080 48 采样 Cycles 高清渲染 `assets/bionest_pillow/hero_pillow_procedural.png`：1,393 组 QuadriFlow 曲率全四边形四瓣封闭表皮 + 缩进 2.0 mm 3D `I-WP` 极小曲面内填充核，474 万三角面、保边去噪并校准至 `#F6F5F2`；已同步无缝融底刷新 `out/lofi/P01_获奖产品精选_lofi.png` 待作者确认直接进高保真）_

## 1. 四个作品集仓库总览
- **主项目一 · 慢牛 Milo**（`gymlog`）：20 页，暂定稿收官
- **主项目二 · 食律 NutriFlow**（`shilv-nutriflow`）：15 页（`f93ca80`），暂定稿收官
- **主项目三 · 莫停泊 MoGimBo**（`MoGimBo`）：17 页（`7082bd5`），暂定稿收官
- **延展模块 · 获奖与视传作品（本仓库 `all-other-projects`）**：收束为 **2 页**（P01 获奖产品精选 + P02 视觉传达精选；暂不含 Mix&Match 收纳盒，全本合计 54 页）

## 2. 作者最新硬偏好（全模块通用）
- **极简文字**：能用画面与视觉层次讲清就不堆说明字，删掉多余页脚与重复标题。
- **严禁使用括号**：全页文案不得出现中英文括号 `()` `（）` `[]` `【】`。
- **结构零失真**：3D 晶格枕头采用「QuadriFlow 曲率流线全封闭四瓣四叶草表皮 + 3D `I-WP` 极小曲面内填充」双层复合架构，杜绝布尔断口、边缘拉伸与 AI 晶格乱纹。

## 3. 当前进度
- [x] **视觉传达单页** `out/figma/P03_视觉传达精选.svg`（作者已暂定，最终全量交付时顺位重命名为 `P02_视觉传达精选.svg`；0 错误 0 警告、零括号）
- [x] **三大获奖项目高清主图全部定版入库**：
  - `assets/bionest_pillow/hero_pillow_procedural.png`（1920×1080、48 采样 Cycles 暖白棚拍、2.4 MB：1,393 组 10.6 mm 中位边长四瓣封闭表皮 + 缩进 2.0 mm 3D `I-WP` 极小曲面内芯，脚本 `scripts/gen_bionest_hybrid.py` + `scripts/render_bionest_hybrid.py`）
  - `assets/bi_volador/hero_bivolador_nb.png`（1800×1344，锁定作者 2.1 `9_30AM` 弧形吊轨连岸+水翼破浪大片）
  - `assets/fogleaf_biohub/hero_fogleaf_nb.png`（1800×1199，锁定作者 2.1 `9_35AM` 3:2 晨雾露珠+真鸣禽饮水大片）
- [x] **单页「获奖产品精选」低保真构图已用高清枕头无缝融底更新**：`out/lofi/P01_获奖产品精选_lofi.svg` / `out/lofi/P01_获奖产品精选_lofi.png`
- [ ] 作者拍板 P01 高清图与低保真构图，并确认是否补充缺失的获奖事实口径
- [ ] 生成高保真 `out/figma/P01_获奖产品精选.svg`，顺位整理 `P02_视觉传达精选.svg`，全量 `svg_lint.py` + `render_preview.py` + `pack_figma.py` 打 2 页终版 zip 交付验收

## 4. 待作者确认项
1. **P01 高清枕头与低保真构图拍板**：确认是否直接进入高保真 `P01_获奖产品精选.svg` 生成与 2 页终版打包。
2. **事实口径补齐**（未确认项绝不编造；若暂不写年份/分工也可按极简纯奖项名出图）：
   - `BioNest Pillow`：红点具体组别（`Design Concept` / `Product Design`）、获奖年份、分工，以及是否有红点官方 Winner 徽标原图。
   - `BI-VOLADOR` 与 `FogLeaf BioHub`：各自获奖年份、大工赛赛区（国赛/省赛）、分工。

## 5. 文档、素材与脚本索引
- 规则与方案：`GEMINI.md`、`HANDOFF.md`、`docs/project-facts.md`、`docs/optimization-plan-and-prompts.md`、`docs/style-anchor.md`
- 3D 建模与渲染脚本：`scripts/gen_bionest_hybrid.py`、`scripts/render_bionest_hybrid.py`、`scripts/gen_bionest_tpms.py`
- 页面生成脚本：`scripts/gen_p01_lofi.py`、`scripts/gen_p03_visuals.py`
- 工具脚本：`scripts/svg_lint.py`、`scripts/render_preview.py`、`scripts/pack_figma.py`、`scripts/figma_text.py`
