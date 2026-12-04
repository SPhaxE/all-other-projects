# 现状 · 作品集获奖与延展作品（all-other-projects）

> **开工先读这一页**，它是现状的唯一入口。收工推 `main` 时在同一个提交里覆盖更新本页（写现状、下一步、待确认，不追加流水）。
> _Updated: 2026-12-03 · 窗口 20261202-3（作者拍板重构方案：取消主投版无背景视传页、将获奖产品拓展为 2 页，并从 4 套非常规构图方案中拍板「**A1 一根尾羽贯穿全页 + B2 12° 斜切三层海拔横剖**」；已完成阶段 1：原始 Figma 矢量 BI-VOLADOR LOGO 入库、公共工具库/自动抠图切分脚本/A1+B2 100% Figma 安全低保真 SVG 落地并通过自检；等待作者回传 10 张 Kurzgesagt 风格 IP 与底板 AIGC 素材进入阶段 2 高保真）_

## 1. 四个作品集仓库总览
- **主项目一 · 慢牛 Milo**（`gymlog`）：20 页，暂定稿收官
- **主项目二 · 食律 NutriFlow**（`shilv-nutriflow`）：15 页（`f93ca80`），暂定稿收官
- **主项目三 · 莫停泊 MoGimBo**（`MoGimBo`）：17 页（`7082bd5`），暂定稿收官
- **延展模块 · 获奖产品两页重构（本仓库 `all-other-projects`）**：**进行中（阶段 1 完成，待作者回传 10 张 AIGC 素材后进入阶段 2 高保真；全本维持 54 页）**；原视传精选页保留作岗位变体备选。

## 2. 作者已拍板的终版方向（A1 + B2 · IP 插画 × 写实产品）
- **核心策略**：产品主体保持作者写实 3D 渲染（3D 枕头、吊轨/水翼列车、FogLeaf 本体），IP 角色与叙事世界采用作者自定的 Kurzgesagt 风格科普插画；反差将真实产品顶到视觉中心。
- **P01 · `BioNest Pillow` 整页（方案 A1 · 一根尾羽贯穿全页）**：
  - `RED DOT WINNER 2026 · 愉悦家纺产学研项目 · 两人组`；
  - 左上寿带鸟 IP 栖枝，双条矢量白色尾羽一笔贯穿全页，依次串起「① 寿带鸟巢 → ② 四瓣地衣 → ③ 四瓣晶格」仿生转译三站，再托起右侧破框 3D 枕头（躺在巨型地衣巢剖面里，前景巢前沿压枕底形成真遮挡），末端串起婴儿睡姿实拍与光固化 SLA 切片两枚圆形实拍舷窗；左下大留白放标题块与红点红焦点。
- **P02 · 国奖双项目 6:4（方案 B2 · 12° 斜切双界 · 三层海拔基准对齐）**：
  - 12° 斜切光刃划分左 60% `BI-VOLADOR`（`2024 NCDA 全国二等奖 · 主要设计推进 · 建模渲染`）与右 40% `FogLeaf BioHub`（`2024 全国大学生工业设计大赛三等奖 · 建模渲染`）；
  - 三条贯通左右的海拔基准线对齐两项目：`+18m 空中轨 / 树冠层`（吊轨列车 vs 悬挂式 FogLeaf + 麻雀）、`0m 海平面 / 绿地层`（过渡槽与水翼滑行 vs 刺入式/摆放式与鸽子/松鼠/流浪猫）、`-4m 水翼升力 / 传感云`（水下升力流线与潮汐能 vs 温湿度传感晨昏控水与微气候回传）；
  - 左上使用无损原始 Figma 矢量 `BI-VOLADOR` LOGO（`assets/bi_volador/logo_bivolador.svg`）+ 飞鱼三步推演，左下单一大数字 `240 人 / 小时`。
- **视传页处理**：暂保留当前 `out/figma/P02_视觉传达精选.svg` 直到阶段 2 切换完成，阶段 2 正式挪至 `out/variants/V01_视觉传达精选.svg` 作 UI/视觉岗变体备选，不进默认 Figma 打包。

## 3. 完成状态
- [x] `assets/bi_volador/logo_bivolador.svg`（来自作者上传 `Group_237720.zip` 的原始无损 Figma `<path>` 矢量 LOGO，7.9 KB）
- [x] `scripts/brand_vectors.py`（原比例等比缩放封装，支持深底冷白适配与原色版）
- [x] `scripts/awards_lib.py`（Figma 安全 SVG/PNG 烘焙公共库，含环境边缘光 `rim_tint`、圆形舷窗、调色板量化与浏览器实测字宽）
- [x] `scripts/key_ip_sheet.py`（绿幕/品红幕自动抠图 + 去溢色 + 多姿态角色板连通切分 + 核对表生成）
- [x] `out/lofi/P01_获奖产品_BioNest_lofi.svg` 与 `out/lofi/P02_获奖产品_国奖双项目_lofi.svg`（`svg_lint.py` 0 错误 0 警告、零括号、零画布溢出，目视验收通过）
- [ ] 待作者生成并回传 A1+B2 专属 10 张 AIGC 素材（`S0` + `K1/K3/K4/K5/K7/K8/F0` + `K2-A` + `K6-B`）
- [ ] 阶段 2：运行 `scripts/key_ip_sheet.py` 抠图入库 → 编写高保真 `gen_p01_bionest.py` / `gen_p02_national.py` → 归档旧版与视传变体 → `svg_lint.py` + 预览验收 + 打包交付

## 4. 关键素材与脚本索引
- 原始矢量与精修母版：`assets/bi_volador/logo_bivolador.svg`、`assets/bionest_pillow/hero_pillow_dark_rgba.png`、`assets/bionest_pillow/baby_sleeping_real.png`、`assets/bionest_pillow/sla_prototype_hand.png`、`assets/bi_volador/model_monorail_alpha.png`、`assets/bi_volador/model_hydrofoil_alpha.png`、`assets/bi_volador/scene_transition_nb.png`、`assets/bi_volador/scene_interior_nb.png`
- 重构阶段 1 脚本：`scripts/brand_vectors.py`、`scripts/awards_lib.py`、`scripts/key_ip_sheet.py`、`scripts/gen_awards_v2_lofi.py`
- 上一轮暂定稿脚本（阶段 2 归档前保留）：`scripts/gen_p01_awards.py`、`scripts/gen_p02_visuals.py`
- 校验与打包脚本：`scripts/svg_lint.py`、`scripts/render_preview.py`、`scripts/pack_figma.py`、`scripts/figma_text.py`
