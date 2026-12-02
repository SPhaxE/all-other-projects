# raw/ · 本地原始素材投放区

本目录里的所有图片、PPTX、PDF、PSD、3D 等二进制大文件均已被 `.gitignore` 忽略，**只在你本机保存，不会被 `git push` 推爆仓库**。

请按下面 5 个子目录直接放入你的原始文件（无需手动重命名，本地 Agent 会自动运行 `python3 scripts/inspect_raw.py` 盘点）：

1. `01_bionest_pillow_reddot/` — **BioNest Pillow**（红点 Winner）
2. `02_bi_volador_ncda/` — **BI-VOLADOR 水陆轻轨概念设计**（未来设计师 NCDA 全国二等奖）
3. `03_bionic_water_device_id/` — **仿生积水/集水设备概念设计**（全国大学生工业设计大赛三等奖）
4. `04_mix_and_match_kitchen/` — **Mix&Match 模块化厨房收纳盒**（上图杯）
5. `05_visual_communication/` — **个人视觉传达作业**

## 放什么最方便本地 Agent 拿无损原图？
- **首选**：无文字的高清原始渲染图 / 透明底 PNG（长边 ≥ 2000 px） + 原展板 PDF / PPTX（看逻辑和文案用） + 获奖证书截图或官方徽标。
- **次选**：未合并图层的 `.psd`、`.pptx`、带 `Links` 文件夹的 `.ai` / `.pdf`、Figma 导出的 SVG + PNG（脚本会自动无损拆出里面的原图）。
- **不用放**：Rhino / KeyShot / C4D / Blender 等 3D 工程文件（只放渲染出的高清静帧图即可）。
