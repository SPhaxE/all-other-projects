# 现状 · 作品集获奖与延展作品（all-other-projects）

> **开工先读这一页**，它是现状的唯一入口。收工推 `main` 时在同一个提交里覆盖更新本页（写现状、下一步、待确认，不追加流水）。
> _Updated: 2026-12-04 · 窗口 20261202-3（作者从纯写实克制四方案中拍板 **`3A + 4B`** 组合并要求先存档交接，换新窗口精细打磨细节并出 2× Figma 安全终稿；已将 `3A + 4B` 可复现生成脚本与预览图归档入库，`out/figma/` 保持安全基线待下窗口替换）_

## 1. 四个作品集仓库总览
- **主项目一 · 慢牛 Milo**（`gymlog`）：20 页，暂定稿收官
- **主项目二 · 食律 NutriFlow**（`shilv-nutriflow`）：15 页（`f93ca80`），暂定稿收官
- **主项目三 · 莫停泊 MoGimBo**（`MoGimBo`）：17 页（`7082bd5`），暂定稿收官
- **延展模块 · 获奖与延展作品（本仓库 `all-other-projects`）**：**作者已拍板两页克制写实方向 `3A + 4B`（纯用卡通 IP 前素材 + 原始矢量 LOGO，零卡通 IP、零新增 AIGC、零伪装饰代码线条）**，已归档草稿与预览至 `scripts/gen_awards_3a4b_draft.py`、`out/lofi/` 与 `out/preview_lofi/`；下窗口直接在此基线上打磨细节并生成 2× Figma 安全终稿替换 `out/figma/`。

## 2. 已拍板方向（`3A + 4B`）与归档资产
- **P01 · `BioNest Pillow` 整页（拍板 `3A` · 冷暖双幕切分）**：
  - 上 64% 暖白建筑展墙 `#F5F4F0`（红点 2026 标 + 极简三段叙事 + `BIONEST` 浅底字 + 3D 白枕头 + 3 根 ≤1.2px 标尺线）；
  - 下 36% 深石墨工艺实证带 `#14171F`（`y=692` 切分，白枕头与真实手持 SLA 切片跨越明暗地平线 + 3D 打印 / 水洗 / 回弹 / 真实婴幼儿睡姿 4 帧实证）。
  - 草稿文件：`out/lofi/P01_BioNest_3A_draft.svg`（2.28 MB，`svg_lint.py` 通过，仅 3 处 13px 标签待提至 ≥14px）与 `out/preview_lofi/P01_BioNest_3A_draft.png`。
- **P02 · `BI-VOLADOR` 60% × `FogLeaf BioHub` 40%（拍板 `4B` · 全出血双电影剧照）**：
  - 左 60% 全出血 `hero_bivolador_nb.png` + 右 40% 全出血 `hero_fogleaf_nb.png`，中间 10px 曜石黑呼吸缝（`x=1147..1157`），上下预烘焙丝滑暗角压字，零重复叠车贴纸、零文字压挡产品。
  - 左栏使用原始无损 Figma 矢量 LOGO `assets/bi_volador/logo_bivolador.svg` + 水陆过渡槽与观海客舱双小图 + `240 人 / 小时`；右栏在左侧林间虚化区嵌 `scene_ground_cat_nb.png` 并于底部暗角排 3 行核心说明。
  - 草稿文件：`out/lofi/P02_国奖双项目_4B_draft.svg`（4.16 MB，`svg_lint.py` 通过，仅 3 处 13px 标签待提至 ≥14px）与 `out/preview_lofi/P02_国奖双项目_4B_draft.png`。
- **双页对照总览**：`out/preview_lofi/3A_4B_总览.jpg`；可复现脚本：`scripts/gen_awards_3a4b_draft.py`。
- **现行 `out/figma/` 安全基线（待下窗口定稿替换）**：仍保留回退后的曜石黑双联版本（`P01_获奖产品精选.svg` + `P02_视觉传达精选.svg`），下窗口完成 `3A + 4B` 终稿验收后再覆盖更新并重打 `out/zip/`。

## 3. 下一步（交给新窗口执行，详见 `HANDOFF.md`）
- **不要引入任何卡通 IP 图或新增 AIGC**，严格遵守「媒介彻底分离（照片/3D 负责光影物象，代码只做印刷排版、≤1px 标尺线、建筑底墙与原始矢量 LOGO）」。
- 按 `HANDOFF.md` 清单打磨 `3A + 4B` 细节 → 升格为 2× 高保真 Figma 安全生产脚本 → 通过 `svg_lint.py`（0 错 0 警）、`render_preview.py` 目视验收与 `pack_figma.py`（≤ 13.5 MB）→ 交作者首导 Figma 1× PNG 像素验收。
