# 临时交接 · 作品集获奖与延展作品（all-other-projects）

> **只在窗口做到一半、要交给下一个窗口 / 云端 Agent 时才写**；全部页面验收定稿后重置为「无待交接」。
> _Updated: 2026-12-04 · 窗口 20261202-3_

## 当前交接点：作者已拍板 `3A + 4B`，交由新窗口打磨细节并出 2× Figma 安全终稿

### 1. 本窗口已敲定的硬原则（下一窗口必须严格沿用）
- **严禁使用卡通 IP / 扁平插画 AIGC**：`assets/` 中作者早先上传的 `Generated Image December 04, 2026 - *.jpg`（提交 `b33fe8e`）已弃用（保留不动、不要删除，也**不要使用**）。只采用卡通 IP 之前留下的真实摄影 / 3D 渲染 / 2.1 素材与原始无损矢量 LOGO：
  - `assets/bionest_pillow/`：`hero_pillow_dark_rgba.png`、`3d_printer_process.png`、`scene_wash.png`、`scene_bounce.png`、`baby_sleeping_real.png`（严禁 AI 重绘）、`sla_prototype_hand.png`（严禁 AI 重绘）、`logo_bionest.png`
  - `assets/bi_volador/`：`logo_bivolador.svg`（原始无损 Figma 矢量，亦可经 `scripts/brand_vectors.py` 调用）、`hero_bivolador_nb.png`、`scene_transition_nb.png`、`scene_interior_nb.png`
  - `assets/fogleaf_biohub/`：`hero_fogleaf_nb.png`、`scene_ground_cat_nb.png`、`detail_blades_alpha.png`
- **根治「图与代码细节不和谐」的三条视觉底线**：
  1. **媒介彻底分离**：照片与 3D 渲染承担 100% 光影物象；SVG 代码**只画瑞士印刷排版、≤ 1.2px 标尺线、建筑底墙与原始矢量 LOGO**，严禁代码绘制粗丝带、假波浪、假光束、虚线盒或霓虹框。
  2. **拒绝重复叠车贴纸**：`hero_bivolador_nb.png` 里已有吊轨与水翼两列车，**不要**再把透明 3D 列车模型硬贴在海面上制造叠影。
  3. **真实景深与明暗分区**：`3A` 靠上下暖白/深石墨双幕切分 + 枕头与手持 SLA 跨界地平线拉出立体层次；`4B` 靠双全出血电影剧照 + 10px 曜石黑缝 + 预烘焙上下暗角实现零拼贴感。

### 2. 已归档入库的可复现基线（新窗口直接从这里开工）
- 生成脚本：`scripts/gen_awards_3a4b_draft.py`（零外部依赖，直接 `python3 scripts/gen_awards_3a4b_draft.py` 即可 100% 复现）
- 草稿 SVG：`out/lofi/P01_BioNest_3A_draft.svg`（2.28 MB）、`out/lofi/P02_国奖双项目_4B_draft.svg`（4.16 MB）
- 渲染预览：`out/preview_lofi/P01_BioNest_3A_draft.png`、`out/preview_lofi/P02_国奖双项目_4B_draft.png`、`out/preview_lofi/3A_4B_总览.jpg`
- 公共复用工具：`scripts/brand_vectors.py`、`scripts/awards_lib.py`、`scripts/svg_lint.py`、`scripts/render_preview.py`、`scripts/pack_figma.py`
- 现行 `out/figma/` 暂未改动（仍为回退后的曜石黑 B1+A2 双联基线），待 `3A + 4B` 细节与终稿验收后直接替换。

### 3. 新窗口「细节打磨」具体待办清单
开窗后先用 `view_file` 查看 `out/preview_lofi/P01_BioNest_3A_draft.png` 与 `out/preview_lofi/P02_国奖双项目_4B_draft.png`，然后围绕以下细节与作者对齐并打磨：

1. **4B 右栏 `cat_u` 避让麻雀尾巴（优先精修）**：
   - 当前 `scene_ground_cat_nb.png`（`x=1196, y=582, w=296, h=194`）右下角略微靠近 `hero_fogleaf_nb.png` 里的麻雀尾尖；建议上移并略收尺寸（例如 `y=520..540, w=270, h=176`），或微调 `hero_fogleaf_nb.png` 的 `x_bias`（如 `0.78–0.82`），让麻雀与集水盘四周留出充足林间呼吸感。
   - 同时检查是否要在右栏合适位置引入或彻底省略 `detail_blades_alpha.png`（当前零贴纸非常干净，若不加更克制，可询问作者）。
2. **4B 左上 `BI-VOLADOR` 矢量 LOGO 与副标题对比度精修**：
   - `BI` 红色笔画刚好落在远处灰色楼群前，建议在 `img_cinema_panel` 上叠一层极柔和的左上角局部径向暗角（预烘焙进 PNG），让蓝色飞鱼与红白 `BI-VOLADOR` 在 50% 缩放下依然一秒清晰。
3. **3A 细节精修**：
   - 与作者确认 `RED DOT WINNER 2026` 旁是否需要放 `assets/bionest_pillow/logo_bionest.png`（44px 绿色四瓣标）以及左侧三行要点（痛点/仿生/材料）的文案精炼度与字距对齐。
   - 检查白枕头底部在 `y=692` 暖白/深石墨分界线处的投影过渡：目前投影是单一暗色，在暖白墙上自然，越过 `y=692` 进入深石墨带后几乎无接缝；可微调枕头下探幅度与 `sla_prototype_hand.png` 缩放比例，使两处跨界体量主次分明。
   - 检查 3 根标尺引线与文字是否与版心 `x=88..1832`、以及 `docs/style-anchor.md` 的 `100–120px` 边距感更贴合。
4. **去除草稿标记 & 消除 `svg_lint.py` 全部提示**：
   - 把两页顶栏的 `方案 3A · ...` / `SCHEME 3 · 01 / 02`、`方案 4B · ...` / `SCHEME 4 · 02 / 02` 替换为正式作品集页眉与统一页码（`01 / 02`、`02 / 02`，或者按 3 页含视传顺延——**须向作者确认最终是否仅交付这 2 页获奖产品，还是另保留 `P02_视觉传达精选` 作第 3 页**）。
   - 当前 `svg_lint.py` 各有 3 处 `font-size < 14 px` 提示（红点/国奖徽标与小胶囊 13px）；全部提至 **≥ 14 px**（正文 ≥ 16 px），实现 **0 错 0 警 0 提示**。
   - 核对全页文案遵守 `docs/writing-rules-no-ai-tone.md`、事实 100% 对齐 `docs/project-facts.md`、零括号、无个人信息。
5. **升级为 2× 高清生产版并完成交付闭环**：
   - 正式脚本（如新建 `scripts/gen_p01_bionest.py` + `scripts/gen_p02_national.py`，或重构 `scripts/gen_p01_awards.py`）使用 2× 渲染分辨率位图并归档单图到 `out/img/<页名>/`，输出到 `out/figma/`；
   - 控制单页 ≤ 15 MB、两页合并 `out/zip/all-other-projects-figma-SVG.zip` 原始大小 **≤ 13.5 MB**（全出血电影剧照用 2× PNG 时注意用调色板量化或合理分辨率如 1.5×/1.6× 控制体积，同时保证清晰度无损）；
   - 跑 `python3 scripts/svg_lint.py out/figma`、`python3 scripts/render_preview.py`（逐页 `view_file` 目视验收无重叠/裁切/缺字）、`python3 scripts/pack_figma.py`；
   - 交付后请作者做**首导 Figma 1× PNG 像素验收**，定稿后将本文件重置为「无待交接」。
