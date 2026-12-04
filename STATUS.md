# 现状 · 作品集获奖与延展作品（all-other-projects）

> **开工先读这一页**，它是现状的唯一入口。收工推 `main` 时在同一个提交里覆盖更新本页（写现状、下一步、待确认，不追加流水）。
> _Updated: 2026-12-04 · 窗口 20261202-3（完成「**A1 一根尾羽贯穿全页 + B2 12° 斜切三层海拔横剖**」IP 插画 × 写实产品两页高保真定稿；全部 10 张作者 Kurzgesagt 风格 AIGC 素材已完成 VFX 绿/品红幕抠图、内孔清空、F0 磨砂玻璃去粉与 26 枚透明精灵入库；两页 2× Figma 安全 SVG 共 12.57 MB，0 错误 0 警告通过自检、目视验收并打入单个 9.50 MB 扁平 zip 交付；视传页迁至 `out/variants/V01_视觉传达精选.svg` 作岗位变体备选）_

## 1. 四个作品集仓库总览
- **主项目一 · 慢牛 Milo**（`gymlog`）：20 页，暂定稿收官
- **主项目二 · 食律 NutriFlow**（`shilv-nutriflow`）：15 页（`f93ca80`），暂定稿收官
- **主项目三 · 莫停泊 MoGimBo**（`MoGimBo`）：17 页（`7082bd5`），暂定稿收官
- **延展模块 · 获奖产品两页（本仓库 `all-other-projects`）**：**2 页高保真交付收官（`A1 + B2` IP 插画 × 写实产品双联方案；全本 54 页）**；原视传精选保留在 `out/variants/V01_视觉传达精选.svg` 作 UI / 视觉岗变体备选。

## 2. 定稿构图与验收指标
- **通用规范**：前中后三景空间真遮挡 + 6:3:1 视觉比例；写实产品主图与 Kurzgesagt 风格 IP 世界反差混排；零中英文括号、零个人信息、100% Figma 安全左对齐实测字宽 SVG。
- **`out/figma/P01_获奖产品_BioNest.svg`（方案 A1 · 7.81 MB）**：
  - `RED DOT WINNER 2026 · 愉悦家纺产学研项目 · 两人组`；
  - 后景无损 24-bit `K2-A` 巨月地衣巢底板 → 中景破框写实 3D 枕头（烘暖月边缘光，右缘精准裁齐 `x=1920`）→ 前景 `K1` 寿带鸟栖枝延伸双条矢量发光尾羽贯穿三仿生站（`K3` 鸟巢 / 四瓣地衣 / 四瓣晶格）+ `K3_nest_lip` 巨型地衣巢前沿压枕底形成真遮挡 + 婴儿睡姿与 SLA 切片两枚实拍圆形舷窗 + `K4` 痛点小场景 + 红点正红焦点引线配 `K3_flow` 机洗透气微件。
- **`out/figma/P02_获奖产品_国奖双项目.svg`（方案 B2 · 4.76 MB）**：
  - 无损 24-bit `K6-B` 12° 斜切双世界底板，精确贴合三条海拔基准线（`+18m 空中轨 / 树冠层`、`0m 海平面 / 绿地层`、`-4m 水翼升力 / 传感云`）；
  - 左 60% `BI-VOLADOR`（`2024 NCDA 全国二等奖 · 主要设计推进 · 建模渲染`）：原始 Figma 矢量 LOGO + `K5` 飞鱼三步演化 + 实景吊轨/过渡槽/水翼踏浪/观海客舱 + 水下升力标注 + 红字大数字 `240 人 / 小时`；
  - 右 40% `FogLeaf BioHub`（`2024 全国大学生工业设计大赛三等奖 · 建模渲染`）：写实 `F0` 集雾器悬于树冠雾流中（顶杆渐隐融树影）+ `K7` 麻雀停盘饮水与松鼠/流浪猫漫步石板路 + `K8` 悬挂/刺入/摆放三枚椭圆模式徽章 + 底部无框传感控水与微气候回传说明。

## 3. 完成状态
- [x] `assets/ip/` 26 枚透明精灵 + 2 张 1920×1080 底板（经 `scripts/process_ip_assets.py` 绿/品红幕抠图、内孔清空与 F0 磨砂玻璃去粉精修，1:1 深浅双底目视零溢色）
- [x] `out/figma/P01_获奖产品_BioNest.svg`（7.81 MB，`svg_lint.py` 0 错误 0 警告，25 `<text>`，零括号、零溢画布）
- [x] `out/figma/P02_获奖产品_国奖双项目.svg`（4.76 MB，`svg_lint.py` 0 错误 0 警告，34 `<text>`，零括号、零溢画布）
- [x] `out/variants/V01_视觉传达精选.svg`（6.6 MB，`svg_lint.py` 通过，UI/视觉岗定制变体独立保留）
- [x] `out/preview/P01_获奖产品_BioNest.png`、`out/preview/P02_获奖产品_国奖双项目.png`、`out/preview/总览.jpg` 渲染与逐项目视验收通过
- [x] `out/zip/all-other-projects-figma-SVG.zip` 单包扁平双页打包完成（原始合计 12.57 MB ≤ 13.5 MB，压缩后 9.50 MB）
- [ ] 待作者拖入 Figma 文件 `https://www.figma.com/design/2o6rg4zbPea65HyHOjxHMz` 完成首导像素核对（如需微调直接改 `scripts/gen_p01_bionest.py` / `scripts/gen_p02_national.py` 重出）

## 4. 关键脚本索引
- VFX 抠图与精修：`scripts/process_ip_assets.py`、`scripts/key_ip_sheet.py`
- 公共与矢量库：`scripts/awards_lib.py`、`scripts/brand_vectors.py`
- 高保真生成器：`scripts/gen_p01_bionest.py`、`scripts/gen_p02_national.py`
- 变体与归档生成器：`scripts/gen_p02_visuals.py`（→ `out/variants/`）、`scripts/gen_p01_awards.py`（→ `out/archive/`）
- 校验与打包：`scripts/svg_lint.py`、`scripts/render_preview.py`、`scripts/pack_figma.py`
