# 临时交接 · 作品集获奖与延展作品（all-other-projects）

> **只在窗口做到一半、要交给下一个窗口 / 云端 Agent 时才写**；全部页面验收定稿后重置为「无待交接」。
> _Updated: 2026-12-02 · 窗口 20261202-2_

## 当前状态：有待交接（本地窗口 20261202-2 → 云端托管窗口接力）

### 在做什么
作者已完成三套主项目（慢牛 Milo 20p、食律 15p、莫停泊 17p，共 52 页），本仓库承接末尾**获奖与延展模块（4 页收束，暂不管 Mix&Match 收纳盒）**：
- **P01**：`BioNest Pillow`（红点 Winner，暖白画廊底 `#F6F5F2`）——**待云端制作**
- **P02**：`BI-VOLADOR`（未来设计师 NCDA 全国二等奖）× `FogLeaf BioHub`（大工赛三等奖）（暖白画廊底 `#F6F5F2`）——**待云端制作**
- **P03**：`视觉传达 · 概念海报展墙`（深炭黑 `#0E0F12`）——**本地已完成高保真 SVG + 预览**
- **P04**：`视觉传达 · 书籍装帧全景`（深炭黑 `#0E0F12`）——**本地已完成高保真 SVG + 预览**

### 做到哪了
1. **本地大素材已拆图精选并全部压轻入库 `assets/`（云端无需 `raw/` 或本地 `.ai` 文件即可直接继续）**：
   - `assets/bionest_pillow/`（14 个文件）：棚拍主图轮廓参考 `hero_pillow_studio.png`、晶格微距 `macro_lattice.png`、**真实现场照（严禁 AI 重绘）** `baby_sleeping_real.png` 与 `sla_prototype_hand.png`、3D 打印过程 `3d_printer_process.png`、按压/水洗/透气/枕套 4 场景图、透明 Logo `logo_bionest.png`、以及 4 张原展板 JPG 速查 `ref_board_01~04.jpg`。
   - `assets/bi_volador/`（8 个文件）：透明底 3D 渲染模型 `model_hydrofoil_alpha.png`、`model_monorail_alpha.png`、`model_angle_alpha.png`、水陆过渡槽 `scene_transition.png`、海景客舱 `scene_interior.png`、海湾全景 `scene_bay_overview.png`、原展板速查 `ref_board_main.jpg` & `ref_board_dual_scene.jpg`。
   - `assets/fogleaf_biohub/`（5 个文件）：树枝悬挂+小鸟场景 `hero_hanging_bird.png`、地面+流浪猫 `scene_ground_cat.png`、多肉集雾叶片透明特写 `detail_blades_alpha.png`、底座摄像头透明特写 `detail_base_camera_alpha.png`、原展板速查 `ref_board_fogleaf.jpg`。
   - `assets/visual_communication/`（12 个文件）：精修完毕的 `poster_getout.png`（已无损修 `PRODUCED`/`WELCOME.”`）、`poster_dune.png`、`poster_arrival.png`；3 套暗炭展台 3D 书籍摄影 `book_3d_mockup.png`（已透视替换为锐利真实中文字）、`book_3d_back_obi.png`、`book_3d_toc.png`；护封全展开 `book_jacket_unfold.png`、正文与章节平面 `book_body_flat.png`、`book_ch1_flat.png`；无损提取的 8 组负形符号条 `book_motifs_strip.png`；另留备选 `alt_poster_truman.jpg`、`alt_poster_1984.png`。
2. **视觉传达两页成品已生成、自检全绿并目视验收**：
   - `scripts/gen_p03_posters.py` → `out/figma/P03_视觉传达_概念海报.svg` + `out/preview/P03_视觉传达_概念海报.png`
   - `scripts/gen_p04_book.py` → `out/figma/P04_视觉传达_书籍装帧.svg` + `out/preview/P04_视觉传达_书籍装帧.png`
   - `python3 scripts/svg_lint.py out/figma` 两页均 **0 错误 0 警告通过**。
3. **优化总方案与完整 Nano Banana 提示词工程已就绪**：见 [`docs/optimization-plan-and-prompts.md`](docs/optimization-plan-and-prompts.md)（其中 Prompt 01 / 02 / 03 直接对应下一阶段 P01 / P02，参考图路径请对应改指 `assets/` 下的入库文件）。

### 云端 Agent 接手第一步（按顺序照做）
1. **定新窗口号**：按 `GEMINI.md` 取新窗口号，更新 `git config user.name`。
2. **先等/问作者确认 3 件事**（边聊边开工，不阻塞可先试跑 P01/P02 的 Nano Banana 主图）：
   - 对 `out/preview/P03_视觉传达_概念海报.png` 和 `out/preview/P04_视觉传达_书籍装帧.png` 的修改意见（含书籍标题口径「走向未来」vs「走向世界」，以及作者首导单页进 Figma 的像素比对结果）。
   - `BioNest Pillow` 的红点准确组别（`Design Concept` / `Product Design`）、获奖年份、分工，以及官方 Red Dot Winner 徽标原图（若作者有）。
   - `BI-VOLADOR`（NCDA 二等奖）与 `FogLeaf BioHub`（大工赛三等奖，国赛/省赛？）的准确获奖年份与分工。
3. **为 P01 & P02 执行 Nano Banana 主图升维（img2img 严格锁定原模型几何与 CMF）**：
   - **P-01 `BioNest Pillow` 暖白棚拍主图**：参考 `assets/bionest_pillow/hero_pillow_studio.png` + `macro_lattice.png`（Prompt 见 `docs/optimization-plan-and-prompts.md` Prompt 01），出图存入 `assets/bionest_pillow/hero_pillow_nb.png`。
   - **P-02 `BI-VOLADOR` 水陆同框电影级主图**：参考 `assets/bi_volador/model_hydrofoil_alpha.png` + `model_monorail_alpha.png`（Prompt 02，**务必消除原展板车头镜像反字 `RODAJOV-IB`**），存入 `assets/bi_volador/hero_bivolador_nb.png`。
   - **P-03 `FogLeaf BioHub` 清晨薄雾微距主图**：参考 `assets/fogleaf_biohub/hero_hanging_bird.png` + `detail_blades_alpha.png` + `detail_base_camera_alpha.png`（Prompt 03，突出叶片冷凝水珠与真实鸣禽），存入 `assets/fogleaf_biohub/hero_fogleaf_nb.png`。
4. **低保真先行 → 高保真生成 P01 & P02**：
   - 先出带真实草稿文案的 P01 / P02 低保真版式给作者拍板（记住作者最新审美要求：**少堆大段解释文字、页面本身也要有强烈设计感与留白呼吸感，彻底去掉竞赛展板与 PPT 卡片框感**）。
   - 写 `scripts/gen_p01_bionest.py` & `scripts/gen_p02_awards.py`，产出 `out/figma/P01_BioNest_红点高光.svg` & `out/figma/P02_跨界获奖双星.svg`。
   - 全量跑 `python3 scripts/svg_lint.py out/figma` → 渲染 `out/preview/` 目视检查 → `python3 scripts/pack_figma.py` 打扁平 SVG 包 → 作者首导单页像素验收无误后更新 `STATUS.md` 并重置本页为「无待交接」。

### 坑和判断（务必牢记，少走弯路）
- **不要再调用 Figma MCP**：作者的 Figma Starter 套餐月度 MCP 额度已在本次导出时耗尽，所需原图均已本地提取并入库 `assets/`，后续完全在仓库内闭环工作即可。
- **严禁 AI 重绘清单**：`assets/bionest_pillow/baby_sleeping_real.png`（婴儿安睡实景）与 `assets/bionest_pillow/sla_prototype_hand.png`（手持光固化 3D 打印样片实拍）绝对不要用 Nano Banana 重绘，只做白平衡/裁切统一，保住真实落地可信度；所有页面中英文文字与 Red Dot 官方标全部由 SVG 脚本精确排版，绝不交给 AI 生字。
- **作者视觉传达偏好（已确认）**：
  - 极简文案、页面本身具备强烈平面/展览设计感（参考已定型的 P03 / P04 极简展览风格，零长段说明、零 01/02/03 汇报要点框）。
  - 书籍装帧核心巧思是封面/封底「视觉传达」四字外剪影负形衍生 8 组全局物件形象，已完整展现在 P04。
  - 作者明确更喜欢《Get Out》胜过《楚门的世界》，P03 已以精修无错字的《Get Out》16:9 为头号主视觉。
- **字体宽度防碰撞**：`Barlow Condensed` 在未装该字体的无头浏览器里会回退成普通宽体无衬线，导致英文大标变宽撞击右侧；请尽量用短词（如 `POSTERS`、`BOOK`）或预留充足右边距。
- **渲染器兼容**：本机未装 Playwright，`gen_p03_posters.py` / `gen_p04_book.py` 使用 macOS Chrome headless 渲染预览；云端若装有 Playwright 可直接跑 `scripts/render_preview.py`，或自动回退 Chromium headless。

### 怎么验证
- `python3 scripts/svg_lint.py out/figma` 全部页面退出码为 0（0 错误，无 AI 味警告）。
- 所有 `out/preview/P01~P04*.png` 逐页肉眼检查无重叠、无裁切、无文字撞线、无 AI 糊字。
- `python3 scripts/pack_figma.py` 输出单包原始 ≤ 13.5 MB 的扁平 SVG zip；作者拖单页进 Figma 导出 1× PNG 逐像素比对无偏差。
