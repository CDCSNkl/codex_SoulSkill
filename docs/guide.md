# 使用与迁移

[返回首页](../README.md) · [查看测试](checks.md)

## 选对安装位置

仓库是分发源，生效的是用户级 Codex 目录中的副本。安装时用运行 Codex 的账号。建议把 Git 工作区和生效目录分开。

| 使用位置 | 未设置 CODEX_HOME 时的默认目录 |
|---|---|
| Windows 桌面端 | `%USERPROFILE%\.codex` |
| WSL / Linux / macOS | `~/.codex` |

想指定位置，先预览再写入。以下示例使用 Bash。

```bash
python3 install.py --home "$HOME/.codex" --check
python3 install.py --home "$HOME/.codex"
```

如果在 WSL 里用 SSH 拉取代码，目标却是 Windows 桌面端，可以在 PowerShell 中打开同一份仓库，用 Windows 的 `python install.py --check` 和 `python install.py` 安装。用 `--home` 指定其他位置时，确认 Codex 也使用该目录。

## 升级已有安装

```bash
git pull --ff-only
python3 install.py --update --check
python3 install.py --update
```

- 规则文件有差异时，普通安装停止。显式使用 `--update` 后，在 Codex 目录的 `companion-backups/` 中保存旧版 SKILL.md，再升级规则。
- 已有 SOUL.md 原样保留。需要新版人设时，手动比较仓库版与本地版，将喜欢的变化合并进去。
- 私人笔记只在缺少时初始化。安装器不会清空笔记，也不读取其中的故事。
- 自定义路由有冲突时，手动对照 [route.md](../route.md) 合并自己希望保留的规则。不要用整个文件替换 AGENTS.md。

<a id="compact"></a>
## 可选的 Codex 压缩提醒

默认安装无回调。经常长聊的用户可以单独启用。请在实际运行 Codex 的系统里使用 Python 3.9+，先核对[脚本](../adapters/codex/compact.py)和安装预览。以下示例使用默认安装位置。自定义目录请替换最后一行中的路径，并给安装命令传入相同的 `--home`。

```bash
python3 install.py --compact --update --check
python3 install.py --compact --update
python3 -I "$HOME/.codex/skills/companion/compact.py" config
```

PowerShell 可将 `python3` 换成 `python`。前两步分别预览、安装带登记规则的技能和脚本。最后一行只打印 JSON，使用本机 Python 和脚本的绝对路径。

1. 确认命令路径指向自己信任的文件。将 JSON 加入 Codex 用户目录的 `hooks.json`。已有配置时仅合并 `hooks.SessionStart` 数组中的新条目，保留其他项，避免重复注册。
2. 在 CLI 的 `/hooks` 或桌面端的 Hooks 设置中审查并信任该条目。新开对话验证。安装器不会更改 hooks.json、config.toml 或信任状态。升级时若脚本不同，先停用该条目并对照、移走旧脚本，再显式安装和复核。
3. 完整加载一次后，查看技能目录的 `.compact-sessions/` 是否出现当前线程 ID 命名的空文件。开发、仅人设、只开语音和子代理不登记。确认有写入权限，登记失败时仍可按普通规则聊天。

按 [Codex 官方的 SessionStart 约定](https://learn.chatgpt.com/docs/hooks#sessionstart)，主对话自动或手动压缩后，下一次模型请求前执行脚本。每次压缩只检查该线程的标记。未登记时没有输出，已登记时只返回固定的整理提醒。脚本不打开会话日志或笔记，不调用模型。实际取舍和写入由当前模型完成。开场判断仍可能出错，已经被摘要丢掉的细节也无法靠提醒恢复。

标记会保留以便原线程续聊。对话内关闭时由技能执行 `off`。可以清理已结束线程的空文件，不要迁移它们。彻底停用回调时先移除上述 hook 条目，再移走 `compact.py` 和标记目录，执行普通的 `install.py --update` 恢复基础规则。人设和笔记保留。

## 其他 Agent 如何复用

在 DSH 等客户端，可移植的部分是[开场判断](../route.md)、[基础技能](../skills/companion/SKILL.md)、人设和笔记格式。按目标端的技能入口接入，保留按需读取，避免把整份私人笔记放进全局提示。仅当宿主能区分主线程、提供稳定会话 ID 并在压缩后向原会话送提示时，才为它另接回调。缺少这些能力就沿用话题收尾和告别整理。未在 DSH 上验证。

## 在新设备延续记忆

1. 新设备先安装并核对生效目录。
2. 在旧设备的 `skills/companion/` 下，取出 `references/SOUL.md` 与 `memory/`，通过自己的安全文件传输渠道复制。不要传入 Git 仓库。
3. 目标已有资料时先做备份，分别核对、合并。新开日常对话，询问一个只在短记忆中存在的非敏感约定。

只想迁移设置时，安装仓库即可。安装位置需可写才能更新笔记。部分沙箱允许读取但拒绝写入，在这种环境中请确认写入结果。

## 临时关闭和移除

仅当前对话关闭时，在开场明确说“这次不要加载人设和私人记忆”。

彻底停用时，若曾配置压缩提醒，先从 hooks.json 移除对应条目。再在 Codex 用户目录的 AGENTS.md 中移除 companion 对应的那一行。如有空的 Companion 标题也可移除。然后把 `skills/companion/` 整体移到技能搜索路径之外，保留私人笔记。新开对话确认已不再发现该技能。

## 排查

| 现象 | 优先检查 |
|---|---|
| 新对话找不到技能 | Windows 和 WSL 的目录是否选错，是否命中自定义 CODEX_HOME |
| 能看到技能但读不到内容 | 进程用户、文件权限、沙箱读写范围 |
| 重复出现路由 | 检查项目与全局 AGENTS.md 是否都手动登记过 |
| 关掉人设后仍提起前文 | 已读内容还在旧对话里，原生记忆也可能另有摘要 |
| 只开语音没有变化 | 这是默认行为。实时语音是否转交给主对话需在当前客户端验证 |
