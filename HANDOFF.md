# 临时交接 · 作品集获奖与延展作品（all-other-projects）

> **只在窗口做到一半、要交给下一个窗口 / 云端 Agent 时才写**；全部页面验收定稿后重置为「无待交接」。
> _Updated: 2026-12-03 · 窗口 20261202-3_

## 当前交接点：阶段 1 已完结，等待作者回传 A1+B2 的 10 张 AIGC 素材

### 1. 作者已拍板决定
- **页面结构重构**：主投版取消无背景视传页（挪至 `out/variants/V01_视觉传达精选.svg` 作 UI/视觉岗备选），获奖产品拓展为 **2 页**：
  - **P01**：`BioNest Pillow` 整页 — **方案 A1（一根尾羽贯穿全页）**
  - **P02**：国奖双项目左右 6:4 — **方案 B2（12° 斜切双界 · 三层海拔基准对齐）**
- **美学定位**：产品主体保持作者写实 3D 渲染，IP 角色与叙事底板使用作者自定 Kurzgesagt 风格插画（美术风格与生图全部由作者完成）。
- **已入库的阶段 1 基础设施**：
  - `assets/bi_volador/logo_bivolador.svg`（原始无损 Figma 矢量 LOGO，7.9 KB）
  - `scripts/brand_vectors.py`、`scripts/awards_lib.py`、`scripts/key_ip_sheet.py`、`scripts/gen_awards_v2_lofi.py`
  - `out/lofi/P01_获奖产品_BioNest_lofi.svg` 与 `out/lofi/P02_获奖产品_国奖双项目_lofi.svg`（已 0 错误 0 警告通过 `svg_lint.py`）

### 2. 收到作者 AIGC 素材 zip 后的阶段 2 执行清单
1. **抠图与切分**：跑 `python3 scripts/key_ip_sheet.py <作者上传的 zip>`，生成透明单图到 `assets/ip/`，先目视检查 `out/img/ip_contact_sheet.png`（确认绿幕/品红幕零溢色、多姿态切分完整，如某张需微调阈值或人工拆分再精修）。
2. **提取作者色板**：从作者定稿的 `S0` / `K2-A` / `K6-B` 吸取实际背景深色与强调色，让文字、顶栏、海拔线、尾羽渐变与 `rim_tint` 环境光与作者的 `S0` 色板严丝合缝。
3. **写高保真生成器**：
   - `scripts/gen_p01_bionest.py` → `out/figma/P01_获奖产品_BioNest.svg`（A1：铺 `K2-A` 底板 + 矢量化尾羽丝带 + `K1` 寿带鸟 + `K4` 痛点 + `K3` 三仿生站与前景巢沿真遮挡 + 2× 写实 3D 枕头与圆形实拍舷窗）
   - `scripts/gen_p02_national.py` → `out/figma/P02_获奖产品_国奖双项目.svg`（B2：铺 `K6-B` 底板 + 12° 斜切三海拔基准线 + 原始矢量 `BI-VOLADOR` LOGO + `K5` 飞鱼三步推演 + 吊轨/过渡槽/水翼/客舱 + `240 人 / 小时` + `F0` 写实 FogLeaf + `K7` 动物 IP + `K8` 三模式）
4. **归档旧版与变体**：
   - 将 `scripts/gen_p01_awards.py` 输出改到 `out/archive/`；
   - 将 `scripts/gen_p02_visuals.py` 输出改到 `out/variants/V01_视觉传达精选.svg`；
   - 清理 `out/figma/` 中旧的 `P01_获奖产品精选.svg`、`P02_视觉传达精选.svg`。
5. **自检、体积控制与交付**：
   - `python3 scripts/svg_lint.py out/figma` 必须 0 错误 0 警告；
   - XML 校验零括号、零画布溢出；
   - 控制两页总原始体积 ≤ 13.5 MB（用 `awards_lib.quantize_png` / 合理密度），跑 `python3 scripts/pack_figma.py` 打成单个扁平 zip；
   - 跑 `python3 scripts/render_preview.py` 目视 1:1 检查抠图边缘、光影融合与字距；
   - 更新 `docs/project-facts.md`、`docs/style-anchor.md`、`STATUS.md`，重置 `HANDOFF.md` 为「无待交接」，推回 `main`。
