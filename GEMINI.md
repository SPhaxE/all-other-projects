# 作品集延展与获奖项目（all-other-projects）· 规则唯一入口

> 本仓库承接三个主项目（`gymlog` 慢牛 Milo 20 页、`shilv-nutriflow` 食律 15 页、`MoGimBo` 莫停泊 17 页，共 52 页）定稿收官后的**「获奖与延展作品」模块**（以及必要时的合集总封面 / 目录页、岗位定制变体）。
> `CLAUDE.md` 与 `AGENTS.md` 均只指向本文件，避免多份规则副本漂移。

## 跨账号 / 本地与云端协作（四个作品集仓库通用）
- 四个仓库（`gymlog` 慢牛 Milo、`shilv-nutriflow` 食律、`MoGimBo` 莫停泊、`all-other-projects` 获奖与延展作品）会在不同本地 / 云端 AI 账号与窗口间切换，**仓库是唯一共享的记忆**。
- **两份根目录文档，分工不同**：
  - [`STATUS.md`](STATUS.md)：记**现状**（长期，实时维护，覆盖更新不追加流水）。
  - [`HANDOFF.md`](HANDOFF.md)：记**临时交接**（短期，做到一半要交棒时写；做完后重置为「无待交接」）。
- **开工顺序**：拉最新 `main` → 先读 `STATUS.md` → 再读 `HANDOFF.md`（有待交接就先接着做）→ 查 [`docs/project-facts.md`](docs/project-facts.md)（事实登记表）与 [`docs/style-anchor.md`](docs/style-anchor.md)（视觉锚点）。
- **默认分支是 `main`**：所有最新内容都合在 `main`，直接从 `main` 开工、改完推回 `main`；不开长期遗留的临时分支。
- **实时记录与收工**：每完成一块（作者拍板的一页、一个决定、一次验收结果）就在推 `main` 的同一个提交里更新 `STATUS.md`；收工若未做完则覆盖写 `HANDOFF.md`，做完则重置为「无待交接」。
- **窗口号**：每个窗口开工第一件事是定窗口号，格式 `YYYYMMDD-N`（开窗日期 + 当天第几个窗口）。取号：`git fetch origin main && git log origin/main --since=<今天 00:00> --format=%an`，四个仓库共用一套序号，能访问另三个仓库时一并查取最大值 + 1（没有就是 1）。定号后：① `git config user.name <窗口号>`（只改本仓库，邮箱不动）；② 能改会话标题的环境改为「`<窗口号> 作品集延展 · 本窗口主题`」，改不了就在第一条回复里告知用户窗口号；③ `STATUS.md` 的 `_Updated_` 行写上窗口号。

## 本地素材与 Git 边界（本仓库专用）
- **`raw/` 是作者本地素材投放区**：`.gitignore` 已忽略 `raw/` 下的图片、PPTX、PDF、PSD、3D 等大文件，只保留目录说明文档。**不要强行 `git add -f` 把几百 MB 原始工程塞进仓库**。
- **本地 Agent 开工读图流程**：
  1. 跑 `python3 scripts/inspect_raw.py` 扫描 `raw/` 下全部本地文件（分辨率、透明通道、PPTX/PSD/PDF 内嵌原图与文字），自动生成盘点报告。
  2. 需要从 `.pptx` / `.pdf` / `.psd` 无损抽图时，跑 `python3 scripts/inspect_raw.py --extract`（输出到 `assets/extracted/`，已 gitignore）。
  3. 仅把最终确定上版的精选图（经裁切、去底或预烘焙投影/alpha 的轻量 PNG/JPG，单张控制体积）复制到 `assets/<项目名>/` 并提交入库，保证换到云端或其他电脑也能复现生成。
- **严禁低画质偷懒**：只要 `raw/` 里有无字原图、透明底 PNG 或可拆层的 PPTX/PSD/PDF，就不许从带文字的压缩展板拼图里硬抠低清图凑数。

## 内容定位与文案硬规则
- **作品集是做给 HR 看的，不是给作者看的**：拿不准时问「一个不懂设计、30 秒内决定翻不翻的 HR 看得懂吗」。本轮主投定位：**互联网 C 端交互设计师 / UX 设计师（校招），视觉与动效加分**；完整规则见 [`docs/portfolio-manual-2026-10-17.md`](docs/portfolio-manual-2026-10-17.md)（与评审冲突时以手册为准）。
- **页面文案须遵守 [`docs/writing-rules-no-ai-tone.md`](docs/writing-rules-no-ai-tone.md)**：表达类规则（第三节 8、10、11、13、14 口语部分、15、18、19 及第五节速查表）全文适用；不做自相矛盾的口径；不写「不是 A 而是 B」「极其」「彻底」「赋能」「打造」「闭环」「沉浸式」等套话与宣传腔。
- **严格核对事实，不编造奖项与角色**：奖项全称、获奖等级、获奖年份、个人职责、是否有软硬交互均须核实后记入 [`docs/project-facts.md`](docs/project-facts.md)，未核实前标 `[待作者确认]`，绝不替作者编造。
- **项目内页不放任何个人信息**（作者 2026-10-19 明确决定）：姓名、手机号、邮箱、求职方向都不写进任何项目内页（只留给单独的总封面），不要再提议在项目内页加联系方式。
- **篇幅控制与焦距**：三个主项目已 52 页，常规互联网 C 端交互岗版建议收束为 **2–3 页末尾集锦**（例如 1 页 `BioNest Pillow` 红点高光页 + 1 页其他获奖项目集锦 + 可选 1 页视传精选），并在总封面/目录页前置亮出「Red Dot Winner」。避免把偏工业/概念设计做成 10+ 页大杂烩冲淡交互主线；若作者要求出**智能硬件 / IoT / 大健康 / 车企岗位定制版**，再针对含交互链路的项目出 2–3 页扩展变体。

## 版式、低保真先行与 Figma 安全 SVG 规范
- **低保真先行**：每种新版式先出带**真实草稿文案**的低保真构图方案（存 `out/lofi/`）给作者拍板，作者点头后再写高保真生成脚本；**改稿只改生成器脚本，不手改 SVG**。
- **定稿始终以 Figma 为准**：文件「作品集」 https://www.figma.com/design/2o6rg4zbPea65HyHOjxHMz 。不主动调用 Figma MCP（省额度），不直接写入/修改 Figma 已定稿页面；需要比对时请作者导出 SVG，用 `python3 scripts/figma_text.py` 读字比对。
- **仓库生成的 SVG 必须 100% 符合 Figma 安全规范**（保证预览与导入 Figma 一致，做不到就不交付）：
  - 画布 **1920 × 1080**，`width` / `height` 与 `viewBox="0 0 1920 1080"` 一致；单页 **≤ 15 MB**。
  - 文字一律 `<text>`，**一段样式一个 `<text>`**，**不用 `<tspan>` 混排**（Figma 会压成第一段样式并丢字距）；一律**左对齐**（不写 `text-anchor="middle"` / `"end"`），坐标用浏览器实测；连续空格收成一个；只使用 Figma 文件已有字体（`Noto Sans SC`、`Noto Serif SC`、`Barlow Condensed`、`Outfit`、`JetBrains Mono`）。注意：`Noto Serif SC` 粗体在 Figma 导入时基线偏低 `0.166 × 字号 − 1.26` px，无衬线 `Noto Sans SC` 无此偏差。
  - **禁用** `foreignObject`、`<style>` / `class`、`<filter>`、`<mask>`、`mix-blend-mode`、CSS 变量、`@font-face`、`radialGradient` 的 `fx`/`fy`；裁切优先烘进位图 alpha 或仅用 `clipPath`；光效、模糊、投影一律预烘焙进 PNG。
  - **`<image>` 不写 `opacity`**（Figma 会丢掉），透明度预乘进图片自身 alpha；位图一律 PNG（带 alpha），单图存档到 `out/img/<页名>/`。
  - 1920 画布上正文 **≥ 16 px**、注释 **≥ 14 px**；每页给 HR 的核心要点 ≤ 3 个；不滥用卡片白底框；Logo 与奖项徽标**严禁拉伸变形**。
- **自检与交付**：
  1. `python3 scripts/svg_lint.py out/figma` 全部通过（结构安全 + 去 AI 味初筛）。
  2. `python3 scripts/render_preview.py` 生成 1920×1080 预览图与 `out/preview/总览.jpg`，目视检查无重叠/裁切/缺字。
  3. `python3 scripts/pack_figma.py` 打出扁平 SVG zip（单包原始 ≤ 13.5 MB，只放 SVG，不混 PNG/PDF）交给作者。
  4. **首导像素验收**：每种新版式第一次导入 Figma 时，请作者先拖单页进 Figma 并导出 1× PNG，与 `out/preview/` 逐像素比对，确认零布局差异后再批量导入。

## 模型分工与后台运行
@.gemini/model-routing.md

@.gemini/background-run.md
