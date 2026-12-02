# 作品集获奖与延展模块 · 全局优化方案与 Nano Banana 提示词工程

> _Updated: 2026-12-02 · 窗口 20261202-2_
> **范围**：暂不含 `04 · Mix&Match` 收纳盒，覆盖 `BioNest Pillow`（红点 Winner）、`BI-VOLADOR`（未来设计师 NCDA 全国二等奖）、`FogLeaf BioHub`（大工赛三等奖）以及个人视觉传达作品（电影/时尚概念海报 +《走向未来》书籍装帧）。
> **锚点**：严格对齐 [`docs/portfolio-manual-2026-10-17.md`](portfolio-manual-2026-10-17.md)（主投互联网 C 端交互 / UX 校招，视觉与动效加分；30 秒 HR 可读）、[`docs/style-anchor.md`](style-anchor.md) 与 [`docs/writing-rules-no-ai-tone.md`](writing-rules-no-ai-tone.md)。

---

## 一、核心战略决断（5 项关键取舍）

### 1. 页数与节奏：**精准 3 页收束**（全本 52 + 3 = 55 页）
- **不拆 5–6 页，也不硬挤 2 页**：前面三套主交互项目已占 52 页，延展模块超过 4 页会冲淡「互联网 C 端交互」主线，被误判为「工业设计学生转行大杂烩」；缩成 2 页则会把红点高光与视觉海报压成邮票。
- **不另加独立扉页**：P01 顶部用克制的模块眉标（`04 · SELECTED HONORS & VISUALS · 获奖与延展作品`）自然承接莫停泊 P17 的留白收尾。
- **总封面前置背书建议**：红点奖含金量极高，务必在整本作品集的**总封面 / 目录页**前置露出 `Red Dot Award Winner`，不要让 HR 在前 30 秒错过最大外部背书。

### 2. 色彩基调与全本闭环：**前两页画廊暖白（P01–P02）+ 末页深炭黑收官（P03）**
- **P01 & P02（`#F6F5F2` 暖白画廊底，深墨主字 `#18191B`）**：顺接莫停泊 P17 的留白呼吸感，完美衬托纯白 3D 打印枕头、红点正红徽标（`#E30613`）、海天蓝跨岛轻轨与晨雾绿仿生集雾器。
- **P03（`#111214` 深炭黑画廊底，暖白主字 `#F4F3EF`）**：暗调电影/时尚海报放在白底上会像笨重黑砖，放进深炭黑展厅墙上瞬间拥有美术馆策展张力；天海蓝《楚门》与克莱因蓝/荧光黄《走向未来》实体书则在深底上自然提亮；同时与整本开头 Milo（深黑）形成**「黑 → 暖白 → 米白 → 暖白 → 深黑」的首尾视觉闭环**。

### 3. 交互岗 HR 叙事转译：**彻底「去竞赛展板化」**
- **砍掉**：工业展板里的长篇大论、材料力学/流体力学公式、CMF 材质四宫格、多余的爆炸图标注与白底卡片框。
- **转译为互联网体验总监看重的 3 种迁移能力**：
  - **P01 `BioNest Pillow`**：证明**「真实痛点洞察 → 结构解法 → 物理原型打样验证」的端到端落地力** + 国际权威审美认证。
  - **P02 `BI-VOLADOR` + `FogLeaf BioHub`**：分别转译为**「消除跨水域通勤换乘断点的场景流转设计」**与**「传感控水 + 生态实况云端服务系统」**，突出体验链路与系统思维而非单纯做造型外壳。
  - **P03 视觉传达画廊**：**图占 85%、字占 15%**，不做理论说教，直接用作品证明审美下限、构图控制力、字体排版与跨媒介表现力。

### 4. 视觉传达选片与海报修改裁决（已按作者 2026-12-02 反馈定稿并落地 P03）

| 作品 | 裁决 | 原因与已落地修改动作 |
|---|---|---|
| **《逃出绝命镇 Get Out》横版海报** (`515:2684`) | **已上版 · 海报区主视觉** | 作者明确偏爱，原画黑白反转双世界、茶杯颅顶与字穿眼眸构图张力极强。已通过原图字形像素克隆无损修正 `PRODUCERED` → `PRODUCED` 与 `WELCOM.` → `WELCOME.”`，4K 下采样至 `assets/visual_communication/poster_getout.png`。 |
| **《DUNE》纵排时尚海报** (`515:3364`) | **已上版 · 全高视觉锚点** | 已用 Nano Banana 局部精修清除原橙圆内左右截断的弧形字（保留洁净质感赭橙日轮），并锐化底部 Rick Owens 皮革靴与沙地接地接触影。 |
| **《降临 Arrival》七肢桶海报** (`515:2330`) | **已上版 · 墨雾质感与排版升级** | 已用 Nano Banana 将平板灰矢量圆环升级为有机银灰水墨烟雾底图，再用无头 Chrome 精确叠加等比优雅衬线体 `LOUISE HAS WEAPON` 与 6 条语义放射线。 |
| **《走向未来的视觉传达设计》书籍装帧** (`book_01~03`) | **已上版 · 3D 实体精装书 + 8 组负形符号系统** | 封面与封底以「视觉传达」四字外剪影形成负形空间，内部留空抽象为奶酪、靴子、鲸鱼、白鸟、恐龙、卡车、机器人、电脑 8 组物件并全局贯穿。已生成 3D 精装立放 + 摊开跨页摄影，并用原始高清章节页透视替换 AI 模糊中文字，同步从原封面无损提取 8 组符号条置于下方。 |
| **《The Truman Show》/《1984》/《Stilgar Suit》** | **备选留存** | 已全量高清存档于 `raw/05_visual_communication/posters/`，需要替换或加页时可随时调用。 |

### 5. Nano Banana 重渲染铁律：**「材质光影靠 AI，真实实拍与所有文字绝不碰 AI」**
- **✅ 必做 Nano Banana 重渲染（5 项高回报视觉升维）**：
  1. `BioNest Pillow` 棚拍英雄主图（修复 1253×708 分辨率与平灯光，升至红点年鉴级暖白棚拍）
  2. `BI-VOLADOR` 水陆同框英雄主图（彻底告别学生 KeyShot 塑料感、PS 贴图接缝与车头镜像反字 `RODAJOV-IB`）
  3. `FogLeaf BioHub` 清晨薄雾微距生态主图（突出多肉叶片冷凝水珠细节与真实鸣禽光影，去 CG 贴图感）
  4. 《走向未来》3D 精装实体书 + 跨页摄影 Mockup（平面作业 → 艺术书店策展级摄影）
  5. 《Arrival》无字水墨烟雾墨环底图 + 《DUNE》鞋靴接地影局部精修
- **🚫 严禁 Nano Banana 重绘（保真红线）**：
  - `BioNest Pillow` **手持 SLA 光固化 3D 打印样片实拍**（`最终2_05_Im10_2343x2227_alpha.png`）——最硬核的真实落地证据，只调色调与裁切。
  - `BioNest Pillow` **婴儿安睡实景图**（`最终3_03_Im0_2050x1824.png`）——AI 改人脸极易出现假人恐怖谷，只做白平衡统一。
  - **《The Truman Show》整张海报**——原版质感极佳，绝不重绘。
  - **所有页面中文/英文标题、标注与 Red Dot 官方徽标**——全部由 Figma 安全 SVG 脚本用真实字体/矢量精确渲染，Nano Banana 出图一律严格要求 **Zero Text / No Watermark / No Logo**。

---

## 二、三页 1920 × 1080 逐页大框架蓝图

> 统一版心基准：`1920 × 1080`，左右安全边距 `110–120 px`（右缘对齐 `R 1800`，与三主项目一致）；正文 `≥ 16 px`，标签/注释 `≥ 14 px`；中文字体 `Noto Sans SC`，英文与编号 `Outfit` / `Barlow Condensed`；零多余白底卡片框、零个人信息。

### P01 · 红点高光单页：`BioNest Pillow`（浅画廊暖白 `#F6F5F2`）

```text
+----------------------------------------------------------------------------------+
| 04 · SELECTED HONORS & VISUALS                              RED DOT WINNER [标]  |
| BioNest Pillow · 为 1 岁以上婴幼儿设计的可机洗 3D 打印仿生枕                     |
| [待填：Red Dot: Design Concept · 年份 · 个人/团队角色]                           |
+----------------------------------------------------------------------------------+
|                                           |                                      |
|                                           |  [ 01 真实痛点 ]                     |
|                                           |  偏软塌陷 · 缺包裹易惊跳 · 不可机洗  |
|   [ 左侧超大 60% 主视觉区 ]               |  ----------------------------------  |
|   Nano Banana 重渲染 4K 棚拍英雄主图      |  [ 02 仿生结构与材料 ]               |
|   暖白亚麻质感 + 清晰四瓣角蛋白晶格纵深   |  寿带鸟巢仿生 · 四瓣弹性 3D 晶格     |
|   柔和自然落地接触影（无框浮放）          |  仰睡 0.5–1cm / 侧睡 2–3cm 贴合承托  |
|                                           |  ----------------------------------  |
|                                           |  [ 03 实体打样验证 ]                 |
|                                           |  光固化切片打样实测回弹与透气，整枕  |
|                                           |  可水洗抑螨                          |
|                                           |                                      |
+-------------------------------------------+--------------------------------------+
| [实景小图 A: 婴儿安睡原片]  [实拍小图 B: 手持SLA晶格样片]  [场景小图 C: 水洗/回弹]|
+----------------------------------------------------------------------------------+
```
- **核心设计动作**：
  - 底部三联横向小图条（等高圆角 `12 px`，无多余白框阴影）分别放：**真实婴儿安睡**（温度与使用场景）+ **真实手持 SLA 光固化晶格样片**（工程落地铁证）+ **水中清洗/按压回弹**（一眼看懂可水洗与弹性）。
  - 右上角红点官方 Winner 徽标严格按原比例留足净空（绝不拉伸），成为全页唯一高饱和红色锚点。

---

### P02 · 跨界获奖双星页：`BI-VOLADOR` × `FogLeaf BioHub`（浅画廊暖白 `#F6F5F2`）

```text
+----------------------------------------------------------------------------------+
| 04 · SELECTED HONORS                                     跨界产品与服务系统获奖  |
| 复杂物理场景的体验流转与生态服务系统                                             |
+----------------------------------------------------------------------------------+
|                                          |                                       |
|  [ 左主栏 52% · BI-VOLADOR ]             |  [ 右栏 44% · FogLeaf BioHub ]        |
|  未来设计师 NCDA 全国二等奖 · [年份]     |  全国大学生工业设计大赛三等奖 · [年份]|
|                                          |                                       |
|  +------------------------------------+  |  +---------------------------------+  |
|  | Nano Banana 重渲染：               |  |  | Nano Banana 重渲染：            |  |
|  | 水陆同框电影级英雄渲染主图         |  |  | 清晨薄雾公园树枝悬挂 +          |  |
|  | （前景水翼破浪 + 远景吊轨过渡）    |  |  | 叶片冷凝水珠 + 真实鸣禽饮水     |  |
|  +------------------------------------+  |  +---------------------------------+  |
|                                          |                                       |
|  水陆无缝衔接的跨岛快线                  |  面向城市动物的仿生集雾与微气候节点   |
|  · 痛点：海岛出行需在轨交与轮船间换乘    |  · 痛点：地表水污染致城市动物缺洁净水 |
|  · 解法：借水陆过渡槽自动切换吊轨与水翼  |  · 解法：仿多肉逆蒸腾风力集雾，三模式 |
|    （舟山跨岛环线 / 厦金航线场景）       |    覆盖树冠、绿地与地面动物           |
|                                          |  · 系统：温湿度传感分时控水 + 实况    |
|  [小图1: 过渡槽示意] [小图2: 海景客舱]   |    监测接入城市微气候数据反馈         |
|  [角色职责：待填]                        |  [小图: 地面流浪猫模式 / 底座摄像头]  |
+------------------------------------------+---------------------------------------+
```
- **核心设计动作**：
  - 放弃死板的左右 50:50 对称双卡片，采用**轻微主次错落（52:44）+ 细竖线分割**，上方大图高度齐平或错位 32 px 形成杂志感。
  - `BI-VOLADOR` 底部配 2 张克制小图（`bivolador_34` 水陆过渡槽 + `bivolador_33` 海景客舱内饰），一眼讲透体验闭环；`FogLeaf` 强调硬件背后的「传感控水 + 云端微气候」服务系统。

---

### P03 · 视觉传达与版式精选页：`Editorial & Poster Gallery`（深炭黑画廊 `#111214`）

```text
+----------------------------------------------------------------------------------+
| 04 · VISUAL CRAFT & EDITORIAL                                    审美与视觉广度  |
| 概念海报与出版物装帧精选                                                         |
+----------------------------------------------------------------------------------+
|                                                                                  |
|  +-------------+   +-------------+   +-------------+   +----------------------+  |
|  |             |   |             |   |             |   |                      |  |
|  |  THE TRUMAN |   |    DUNE     |   |   ARRIVAL   |   |  《走向未来》        |  |
|  |    SHOW     |   |  (精修版)   |   | (墨雾升级版)|   |  3D 实体精装书 +     |  |
|  |  天海蓝极简 |   | 暖橙时尚纵排|   | 黑白烟雾符号|   |  摊开章节跨页摄影    |  |
|  |  (原版保真) |   |             |   |             |   |  (Nano Banana 摄影)  |  |
|  |             |   |             |   |             |   |                      |  |
|  +-------------+   +-------------+   +-------------+   +----------------------+  |
|  电影概念海报      时尚科幻概念海报   电影符号海报      书籍装帧与版式体系       |
|  极简留白与出口隐喻 虚实穿插纵排构成   七肢桶语义解构    封面·腰封·章节插画系统   |
+----------------------------------------------------------------------------------+
| 个人视觉探索 · 覆盖概念海报、实验字体排布与实体出版物装帧                        |
+----------------------------------------------------------------------------------+
```
- **核心设计动作**：
  - 左三张竖版概念海报按真实比例微错落或齐顶排列（极细 1px 暗灰画框线 `#2A2C30` + 柔和暗展厅底影），右侧占约 36% 宽幅放《走向未来》3D 精装实体书摄影，形成「三竖 + 一横宽幅」的绝佳视觉韵律。
  - 若作者更偏爱《1984》替换《Arrival》，直接同位置等比替换即可。

---

## 三、Nano Banana 提示词工程全集（Prompt Engineering Kit）

### 通用防漂移执行协议（调用 Nano Banana 时必须遵守）
1. **永远带参考底图（Image-to-Image / Multimodal Reference）**：绝不纯文生图捏造产品，确保 100% 保留作者原始 3D 模型轮廓、比例与 CMF（对齐手册 §2：「有自己的模型和 CMF，AI 只是在底图上渲染的手段」）。
2. **严格零文字铁律（Zero-Text Rule）**：除 3D 书籍 Mockup 忠实贴图外，所有工业渲染与海报底图提示词均强制声明 `strictly no text, no typography, no labels, no logos, no watermarks`，避免 AI 吐出乱码字母破坏画质。
3. **抽卡验收红线**：每张图生成 2–4 个候选，用人眼对照原模型逐一检查：① 关键结构是否漂移（如 BioNest 的四瓣孔隙、BI-VOLADOR 的上吊轨与下水翼、FogLeaf 的多肉叶片与摄像头孔）；② 有无多余鬼影文字；③ 光影方向与页面底色是否契合。

---

### Prompt 01 · `BioNest Pillow` 暖白画廊级棚拍英雄主图
- **输入参考图（按序上传）**：
  1. 主轮廓参考：`raw/01_bionest_pillow_reddot/ai_extracted/最终4_03_Im1_1253x708_alpha.png`
  2. 微结构纹理参考：`raw/01_bionest_pillow_reddot/ai_extracted/最终1_08_Im0_849x667_alpha.png`（可选叠加 `最终2_05_Im10_2343x2227_alpha.png` 强化真实 3D 打印半透角蛋白微丝质感）
- **目标比例与用途**：`16:10` 或 `4:3`（高清输出，供 P01 左侧 60% 主视觉区，后期统一融合进 `#F6F5F2` 暖白画廊底）
- **英文提示词（直接复制给 Nano Banana）**：
```text
Editorial industrial design studio hero photograph of the exact ergonomic infant pillow shown in Image 1, strictly preserving its exact curved cloud-like silhouette, central recessed head cradle, neck contour, and overall proportions. Elevate the material and 3D-printed microstructure using Image 2 as the exact lattice texture reference: intricate four-lobed bionic 3D-printed lattice made of matte translucent off-white bio-based keratin filaments, with realistic micro-depth, delicate subsurface scattering, crisp open breathable cavities, and soft tactile elasticity. Place the pillow resting naturally at a clean three-quarter front elevated angle on a seamless warm alabaster off-white studio backdrop (#F6F5F2) with subtle matte linen-paper warmth. Lit by soft directional gallery skylight from upper-left with gentle fill light, revealing fine 3D lattice depth and casting a soft, natural ambient occlusion contact shadow beneath the pillow. Shot on Hasselblad medium-format camera, 80mm macro-studio lens, f/8 crisp focus across the entire pillow lattice, Apple and Muji / Red Dot Design Yearbook commercial photography aesthetic, ultra-clean, calm, pure, minimal. Strictly no text, no labels, no logos, no hands, no baby, no extra props, no harsh plastic glare.
```

#### Prompt 01B（可选加分图）· `BioNest Pillow` 四瓣角蛋白晶格微距特写
- **输入参考图**：`raw/01_bionest_pillow_reddot/ai_extracted/最终2_05_Im10_2343x2227_alpha.png` + `最终1_08_Im0_849x667_alpha.png`
- **英文提示词**：
```text
Extreme macro architectural product photography close-up of the exact four-lobed modular 3D-printed bionic lattice structure shown in the reference images. Crisp shallow-depth detail of matte off-white bio-based keratin 3D-printed filaments forming repeating four-lobed organic pores, showing multi-layer internal hollow depth and light softly transmitting through the breathable structure. Soft warm raking daylight on a clean alabaster neutral surface (#F6F5F2), clinical yet warm Muji / Dyson design exhibition material study aesthetic, shot on 100mm macro lens, razor-sharp filament edges, zero text, zero logos, zero fingers.
```

---

### Prompt 02 · `BI-VOLADOR` 国际交通事务所级「水陆同框」英雄渲染图
- **输入参考图（按序上传）**：
  1. 主体造型与 CMF 参考：`raw/02_bi_volador_ncda/figma_raw/bivolador_10_b2693ffe.png`（水上展开水翼 4K 模型）
  2. 空中吊轨形态参考：`raw/02_bi_volador_ncda/figma_raw/bivolador_20_08234283.png`（悬挂吊轨 4K 模型）
  3. 氛围构图参考（可选）：`raw/02_bi_volador_ncda/boards/board_03_Frame142_514-1192.png`
- **目标比例与用途**：`16:10`（P02 左栏主视觉大图；彻底解决原图 KeyShot 塑料感、PS 接缝和车头反字 `RODAJOV-IB`）
- **英文提示词（直接复制给 Nano Banana）**：
```text
Ultra-realistic architectural and transport visualization photograph of the futuristic amphibious cross-island transit train from Image 1, strictly preserving its exact sleek aerodynamic twin-car fuselage geometry, flying-fish inspired tapered nose, glossy pearl-white composite body, deep cobalt-blue accent stripes, panoramic dark tinted passenger windows, foldable front and lateral hydrofoils, and sleek top suspension bogies. Remove any mirrored or illegible nose markings; keep the fuselage livery clean and crisp without garbled text. Scene composition: dynamic three-quarter aerial hero shot at crisp coastal morning daylight. In the foreground, the twin-car train glides effortlessly lifted above sparkling deep Nordic-blue ocean water on its deployed hydrofoils, slicing the water surface cleanly with realistic fine white spray, subtle wake trails, and authentic sky-and-water reflections across the glossy composite hull and panoramic windows. In the mid-background across a misty coastal bay, a minimalist concrete suspended monorail viaduct emerges from a modern seaside skyline, gently descending toward a clean water-land transition channel where a second matching train smoothly runs suspended along the overhead rail (matching Image 2), visually telling the seamless land-to-sea transit story in a single unified photograph. PriestmanGoode and Foster + Partners international mobility concept photography style, Sony A7R V 35mm architectural lens, atmospheric coastal depth, natural sunlight, ultra-detailed realism. Strictly no UI overlays, no text, no watermarks, no pasted collage edges, no cartoonish CG plastic look.
```

---

### Prompt 03 · `FogLeaf BioHub` 清晨薄雾生态微距摄影主图
- **输入参考图（按序上传）**：
  1. 场景与姿态参考：`raw/03_bionic_water_device_id/figma_raw/fogleaf_07_3ddb8b17.png`（树枝悬挂+小鸟构图）
  2. 上半集雾叶片造型参考：`raw/03_bionic_water_device_id/figma_raw/fogleaf_13_bf4aec14.png`
  3. 下半底座与摄像头细节参考：`raw/03_bionic_water_device_id/figma_raw/fogleaf_08_6db8076f.png`
- **目标比例与用途**：`4:3` 或 `16:10`（P02 右栏主视觉大图；一眼传达「多肉仿生逆蒸腾集雾 + 城市动物饮水 + 隐形摄像头」）
- **英文提示词（直接复制给 Nano Banana）**：
```text
Authentic editorial wildlife and industrial design photograph of the exact hanging bionic fog-collecting animal water feeder shown in Image 1, strictly faithful to the product geometry and CMF in Images 2 and 3: vertical cluster of matte sage-green succulent-inspired curved collector blades with fine micro-grooves, a translucent frosted glass cylindrical water core inside, a matte speckled off-white bio-composite lower funnel with a discreet small dark circular camera lens on the front face, and a shallow sage-green drinking basin at the bottom, suspended by a thin brushed dark-metal rod from a natural mossy park tree branch. Key storytelling upgrade: early morning cool-golden misty park light; delicate glistening micro water droplets and fresh morning dew visibly condensing along the matte sage-green bionic blades and collecting into clear shimmering water inside the shallow drinking dish. A lifelike wild songbird (oriental magpie-robin / sparrow-sized urban bird) is naturally perched on the rim of the green dish, leaning gently to drink with completely authentic feathers, feet grip, and natural shadow contact. Soft misty green urban park foliage softly blurred in creamy natural telephoto bokeh behind. Shot on Leica SL3 90mm f/2.8, National Geographic meets Red Dot sustainable product photography aesthetic, organic natural lighting, tactile realistic surfaces. Strictly no floating icons, no H2O arrows, no text, no overlays, no artificial CG plastic sheen.
```

---

### Prompt 04 · 《走向未来 · Visual Design》3D 实体精装书 + 跨页展陈摄影 Mockup
- **输入参考图（按序上传）**：
  1. 封面原图：`raw/05_visual_communication/book_design/book_01_cover_514-1657.png`
  2. 第 1 章节页原图：`raw/05_visual_communication/book_design/book_02_chapter1_514-1805.png`
  3. 第 2 章节页原图：`raw/05_visual_communication/book_design/book_03_chapter2_514-1908.png`
- **目标比例与用途**：`4:3` 或 `3:4`（P03 右侧宽幅主位，完美融入 `#111214` 深炭黑画廊背景）
- **英文提示词（直接复制给 Nano Banana）**：
```text
High-end editorial book design studio photography showcasing the physical printed hardcover art book using the EXACT artwork from the reference images without altering or inventing any graphics or typography. Scene composition on a dark matte charcoal basalt stone gallery surface (#111214): on the left-back, one thick matte cloth-and-paper hardcover book stands slightly angled at 15 degrees displaying the exact vivid Klein-blue and acid-yellow cover artwork from Image 1 faithfully printed onto real uncoated matte art paper with subtle paper grain, crisp spine edge, and sharp hardcover corners. In the right-foreground, a second copy of the same book lies open flat at a natural gentle perspective angle showing a clean double-page spread featuring Image 2 on the left page and Image 3 on the right page, with realistic natural page curvature toward the center binding gutter, fine matte paper texture, and realistic multi-layered page block thickness along the edges. Soft overhead museum exhibition gallery spotlight illuminating the vibrant blue, yellow, red, and white book pages so they glow tastefully against the deep dark charcoal background with soft, refined directional shadows. Shot on Hasselblad 120mm lens, f/5.6, Japanese Graphic Design Annual / Taschen art book photography style, ultra-sharp print fidelity. Strictly preserve every original character, icon, color block, and layout from Images 1–3; do not distort Chinese characters, do not add extra props, pens, coffee cups, or watermarks.
```

---

### Prompt 05A · 《Arrival》无字银灰有机烟雾七肢桶墨环底图（文字由脚本矢量叠加）
- **输入参考图**：`raw/05_visual_communication/posters/poster_04_Arrival_515-2330.png`
- **目标比例与用途**：`2:3` 竖版（P03 第 3 张海报底图；**刻意清空全部文字**，拿到纯净墨雾底图后，由我们的 SVG/Python 脚本精准叠加清晰克制的居中标题 `LOUISE HAS WEAPON` 与 6 个放射状语义标签！）
- **英文提示词（直接复制给 Nano Banana）**：
```text
Minimalist fine-art movie poster background artwork inspired by the exact circular heptapod ink logogram silhouette in the reference image, centered on a deep obsidian matte black background (#090A0C) with very subtle analog film grain. Transform the flat grey vector shape from the reference into an ethereal, hyper-detailed organic silver-white and pale-ash calligraphy ink ring suspended in dark mist—featuring delicate wispy ink tendrils, smoky atmospheric diffusion, varied ink density, and crisp calligraphic splatters while maintaining the exact split-circle composition with a clean horizontal negative-space band across the exact center of the ring (leaving empty black space in the middle for typography to be added later). Criterion Collection / Denis Villeneuve fine-art print aesthetic, museum-grade monochrome contrast, dramatic calm elegance. Strictly NO text, NO letters, NO words, NO lines, NO icons anywhere in the image—pure centered organic ink ring on matte black only.
```

---

### Prompt 05B · 《DUNE》鞋靴锐化与沙地落地影局部精修（随后脚本重排完整环形文字）
- **输入参考图**：`raw/05_visual_communication/posters/poster_02_Dune_515-3364.png`
- **目标比例与用途**：`9:16` 或 `2:3`（P03 第 2 张海报；如果只需无损修补，先用 Figma/Python 去掉被裁断的旧环形文字、保留干净橙圆+人物，再用本 Prompt 微调底部鞋靴清晰度与沙地真实接地影，最后由脚本叠回完整不截断的环形排版与精致右下角标注）
- **英文提示词（直接复制给 Nano Banana）**：
```text
Faithful high-fashion editorial poster retouching of the reference image, keeping the exact composition, sage-grey textured concrete desert background, matte burnt-ochre sun circle behind the model, crisp white solid-and-outline vertical letters "D U N E", and the exact hooded avant-garde desert streetwear figure, goggles, layered brown cloak, and dark cargo trousers unchanged. Only perform two clean refinements: (1) sharpen and clarify the black Rick Owens boots at the bottom with realistic leather texture, crisp edges, and grounded soft contact shadows resting naturally on the dusty sand-swept studio floor; (2) remove the clipped curved white lettering inside the orange circle so the burnt-ochre circle is completely clean and smooth (ready for clean vector typography). Preserve the editorial film grain and muted desert palette identically. Do not change the pose, colors, cloak folds, or vertical DUNE letters.
```

---

### Prompt 05C（备选：若选《1984》替代《Arrival》）· 《1984》暗室胶片颗粒与柔和监控光束质感底图
- **输入参考图**：`raw/05_visual_communication/posters/poster_05_1984_515-2115.png`
- **英文提示词**：
```text
Swiss-constructivist minimalist art-house poster refinement based strictly on the reference layout: matte dark charcoal-slate paper background (#242322) with subtle tactile fine-art risograph/screenprint paper grain and an ultra-faint atmospheric surveillance grid texture in the upper negative space. Keep the exact angled vintage CCTV camera on the right projecting a sharp diagonal muted-crimson geometric light beam forming the giant condensed slab numerals "1984" anchored at the bottom edge. Remove all clipped small diagonal text along the top edge of the red beam and remove the tiny corner signature so the graphic silhouette is razor-clean (clean typography will be typeset in vector afterwards). Keep the composition strictly graphic, bold, understated, and museum-print flat with authentic ink-on-paper texture—no 3D photorealistic rendering, no lens flare, no garbled letters.
```

---

## 四、拍板后的落地流水线

1. **确认框架与事实缺口**（你拍板本方案 + 补充获奖年份/分工/红点徽标与选片偏好）。
2. **视觉升维出图**（按第三节 5 组 Nano Banana Prompt 批量生成高清底图，放入 `raw/_nanobanana/` 并逐张核对几何/CMF 忠实度）。
3. **低保真构图拍板**（输出带**真实草稿文案**的 3 页低保真草图至 `out/lofi/`，确认信息层级与留白节奏）。
4. **高保真 Figma 安全 SVG 生成与验收**：
   - 精选压轻后的单图入库 `assets/<项目名>/`
   - 编写 Python 生成脚本输出 1920×1080 `out/figma/P01~P03.svg`
   - 跑 `python3 scripts/svg_lint.py out/figma` 全绿 → `python3 scripts/render_preview.py` 目视验收 → `python3 scripts/pack_figma.py` 打包给你做单页首导像素比对。
