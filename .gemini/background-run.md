# 后台运行规则（Gemini / Antigravity）

- 所有可以放后台跑的耗时命令一律异步转后台执行，不占用主对话时间：构建、测试、lint、类型检查、安装依赖、长时间脚本、下载等（`run_command` 使用较短 `WaitMsBeforeAsync`，如 `500` ms）
- 常驻支持进程（dev server、file watcher、tunnel 等不会自行退出的命令）必须设置 `IsDaemon: true`，避免命令或本轮结束时被意外中止
- 启动后台任务后继续做别的事，命令结束或产生通知时系统会自动唤醒；不要用 `sleep` 或循环轮询 `manage_task` 的 `status` 等结果
- 互不依赖的后台命令（如 lint 和类型检查）在同一轮里并行启动，不要一个等一个
- 需要查看后台任务、发送输入或终止进程时，使用 `manage_task`（`list` / `status` / `send_input` / `kill`），不前台阻塞
- 只有后面的步骤必须依赖这条命令的结果、且没有别的事可做时，才同步等待（如 `git status`、`ls` 这类瞬时命令直接同步完成）
- 后台任务失败时：先看输出末尾和日志找原因，不要直接重跑；同一命令重跑后仍失败，按 `model-routing.md` 的「修了 2 次」交由 `architect` 排查
- v5 流程的 SVG 自检（`node portfolio/scripts/svg/lint.mjs <文件>`）可以后台跑，但验收结论要等它结果出来再下
- 回复用户之前，确认一次性后台任务都已结束或已汇报，不留没交代的后台进程
- 子代理同理：`invoke_subagent` 默认在后台运行，不需要立刻拿结果的调研/检索任务直接异步启动，等待系统通知即可
