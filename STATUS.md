# 现状 · 作品集获奖与延展作品（all-other-projects）

> **开工先读这一页**，它是现状的唯一入口。收工推 `main` 时在同一个提交里覆盖更新本页（写现状、下一步、待确认，不追加流水）。
> _Updated: 2026-12-04 · 窗口 20261204-1（按作者拍板的选项 A 三页与 3A+4B 克制写实方向，完成全部三页 Figma 安全终稿重构、架构师上线前评审阻断项修复、`svg_lint.py` 零报错零提示验收、预览渲染与双卷 zip 打包，待作者首导 Figma 1× PNG 像素验收）_

## 1. 四个作品集仓库总览
- **主项目一 · 慢牛 Milo**（`gymlog`）：20 页，暂定稿收官
- **主项目二 · 食律 NutriFlow**（`shilv-nutriflow`）：15 页（`f93ca80`），暂定稿收官
- **主项目三 · 莫停泊 MoGimBo**（`MoGimBo`）：17 页（`7082bd5`），暂定稿收官
- **延展模块 · 获奖与延展作品（本仓库 `all-other-projects`）**：**三页终稿（选项 A：`01 / 03` → `02 / 03` → `03 / 03`）已全部生成、通过 `svg_lint.py`（0 错 0 警 0 提示）与独立架构师评审并打包交付**，等待作者对新版式 P01 / P02 执行首导 Figma 1× PNG 像素验收。

## 2. 本轮三页终稿与交付物（`out/figma/`）
- **`P01_红点奖_BioNest.svg`（6.05 MB · `01 / 03`）**：
  - 延展自 `3A` 暖白建筑展墙 `#F3F1EC` × 深石墨台面 `#15171C`（`y=712` 切分），纯用写实摄影 / 3D 渲染素材（零卡通 IP、零草稿标记、零装饰线条）。
  - 上区：官方红点螺旋球标（`assets/bionest_pillow/logo_reddot_sphere.png`，1:1 原比例 3× 透明 PNG，48×48 与右侧标尺共锁 `y=112..160` 基准带）+ `RED DOT AWARD` / `Winner 2026`（官方红 `#E30613`）+ `BioNest Pillow` 86px 标题 + 26px 副标题 + 三段去 AI 味要点 + 主角 3D 白枕头（暖灰接触影预烘焙、边界严格裁齐 `x=1920, y=712`）+ 两条同朝向瑞士工业竖直标尺（`0.5–1 cm` / `2–3 cm`）。
  - 下区：等宽四栏 `424×208` 实证网格（SLA 切片手腕齐边零断口 / 整枕水洗 / 动态回弹 / 1 岁以上婴幼儿睡姿）。
  - 生成脚本：`scripts/gen_awards_final.py`；单图存档：`out/img/P01_红点奖_BioNest/`；预览：`out/preview/P01_红点奖_BioNest.png`。
- **`P02_国奖双项目.svg`（5.14 MB · `02 / 03`）**：
  - 延展自 `4B` 双全出血电影剧照（左 60% `BI-VOLADOR` × 右 40% `FogLeaf BioHub`，中间 10px 曜石黑缝 `x=1147..1157`，两侧对称 48px 内边距），左右栏共用同一套上下基线网格。
  - 左栏：原始无损矢量 LOGO `assets/bi_volador/logo_bivolador.svg`（`h=92`）+ 26px 副标题 + 个人职责 + 预烘焙局部暗角压住海面反光 + `240 人 / 小时`（一对 80 人 / 20 分钟一班）+ 光学细边双缩略图（水陆过渡槽、观海客舱）。
  - 右栏：`FogLeaf BioHub` + 26px 副标题（右图 `x0=550` 留足与绿色叶片的呼吸缝，零文字压挡）+ 个人职责 + `3 种安装形态` + 底部缩略图（地面摆放模式，彻底避让麻雀与集水盘）。
  - 生成脚本：`scripts/gen_awards_final.py`；单图存档：`out/img/P02_国奖双项目/`；预览：`out/preview/P02_国奖双项目.png`。
- **`P03_视觉传达精选.svg`（6.59 MB · `03 / 03`）**：
  - 保留已定稿的中轴纪念碑暗调剧场版式（《DUNE》《GET OUT》《ARRIVAL》与《走向未来的视觉传达设计》全套装帧），页码与输出路径统一为 `03 / 03` 与 `P03_视觉传达精选.svg`。
  - 生成脚本：`scripts/gen_p02_visuals.py`；单图存档：`out/img/P03_视觉传达精选/`；预览：`out/preview/P03_视觉传达精选.png`。
- **总览与 Figma 导入包**：
  - 三页总览：`out/preview/总览.jpg`
  - 扁平 SVG zip（本地 `out/zip/`，按 `pack_figma.py` 规则原始 ≤ 13.5 MB 自动分卷，已 `.gitignore`）：
    - `out/zip/all-other-projects-figma-SVG_1of2.zip`（`P01` + `P02`，原始 11.19 MB，压缩后 8.47 MB）
    - `out/zip/all-other-projects-figma-SVG_2of2.zip`（`P03`，原始 6.59 MB，压缩后 4.98 MB）

## 3. 下一步与待确认
- **作者首导 Figma 1× PNG 像素验收**（针对新版式 `P01_红点奖_BioNest.svg` 与 `P02_国奖双项目.svg`）：拖入 Figma 后导出 1× PNG 与 `out/preview/` 逐像素核对，确认零偏移/零裁切后即定稿并重置 `HANDOFF.md` 为「无待交接」。
- **可选补充（按作者意愿）**：`P01` 目前标注「两人团队 · 愉悦家纺产学研项目」（`project-facts.md` 尚未登记 BioNest 的个人分工），若希望像 P02 一样明确个人职责边界，作者确认后可补入一行并重跑 `scripts/gen_awards_final.py`。
