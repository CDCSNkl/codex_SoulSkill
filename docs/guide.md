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

## 在新设备延续记忆

1. 新设备先安装并核对生效目录。
2. 在旧设备的 `skills/companion/` 下，取出 `references/SOUL.md` 与 `memory/`，通过自己的安全文件传输渠道复制。不要传入 Git 仓库。
3. 目标已有资料时先做备份，分别核对、合并。新开日常对话，询问一个只在短记忆中存在的非敏感约定。

只想迁移设置时，安装仓库即可。安装位置需可写才能更新笔记。部分沙箱允许读取但拒绝写入，在这种环境中请确认写入结果。

## 临时关闭和移除

仅当前对话关闭时，在开场明确说“这次不要加载人设和私人记忆”。

彻底停用时，在 Codex 用户目录的 AGENTS.md 中移除 companion 对应的那一行。如有空的 Companion 标题也可移除。然后把 `skills/companion/` 整体移到技能搜索路径之外，保留私人笔记。新开对话确认已不再发现该技能。

## 排查

| 现象 | 优先检查 |
|---|---|
| 新对话找不到技能 | Windows 和 WSL 的目录是否选错，是否命中自定义 CODEX_HOME |
| 能看到技能但读不到内容 | 进程用户、文件权限、沙箱读写范围 |
| 重复出现路由 | 检查项目与全局 AGENTS.md 是否都手动登记过 |
| 关掉人设后仍提起前文 | 已读内容还在旧对话里，原生记忆也可能另有摘要 |
| 只开语音没有变化 | 这是默认行为。实时语音是否转交给主对话需在当前客户端验证 |
