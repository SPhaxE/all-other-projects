# 模型与子代理分工（Gemini / Antigravity）

模型策略：主会话与子代理默认跟随当前会话模型（`inherit`），不在未获作者明确要求时擅自切换档位；若作者显式要求按复杂度分层（如轻量检索用 `flash`、深度评审用 `pro`），再按指定档位调用。子代理角色说明存放在 `.gemini/agents/`（Antigravity 环境下可使用内置 `research` / `self`，或通过 `define_subagent` + `invoke_subagent` 按下列角色委派）。

## 交给只读调研子代理（只要结论，不要原文）
- 在仓库里找文件、找组件/路由/符号、了解目录结构 → `research`（或按 `.gemini/agents/explore.md` 定义的 `explore`）
- 查文档、库用法、API、版本差异 → `doc-reader`（`.gemini/agents/doc-reader.md`）
- 查引用和调用方、依赖关系、改名或重构的影响范围 → `ast-analyst`（`.gemini/agents/ast-analyst.md`）
- 规划阶段需要搜代码时，同样交给只读子代理，不要主会话大范围读文件
- 门槛：已知路径、或只需读 1–2 个文件，就自己读；要搜 3 个以上文件、或不知道东西在哪，才派子代理

## 主会话自己做
- 写代码、改代码、跑测试和构建、修普通 bug
- 作品集的 SVG 生成脚本、文案和版式改动（规范见 `GEMINI.md` 的 Figma 一节）

## 交给架构师子代理（`architect`，独立规划与评审）
- 新功能或大改动开工前：先让 `architect`（`.gemini/agents/architect.md`）出方案，按它的分步计划执行
- 同一个问题修了 2 次仍失败（同一报错或同一现象，两次改动后仍在）：停下来，先请 `architect` 审视前提与根因，不要第 3 次盲改
- 合并到主分支或上线前：让 `architect` 做最终评审，阻断项修完再提交；涉及 SVG 时重点查 `tspan`、`filter`、`mask`、`foreignObject`、`<image opacity>`、画布尺寸
- 委派给 `architect` 时，它看不到主会话的对话历史，按固定格式写任务描述：
  目标 / 已尝试的方法 / 报错信息 / 相关文件路径 / 想要的输出
