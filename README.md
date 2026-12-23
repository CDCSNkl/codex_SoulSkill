<p align="center">
  <img src="docs/cover.svg" width="100%" alt="Codex Companion · 白发小龙和她的本地记忆" />
</p>

<p align="center">
  <strong>聊得熟一点，写代码时少带一点。</strong><br/>
  <a href="#install">安装</a>　·　<a href="#routes">加载规则</a>　·　<a href="#persona">定制人设</a>　·　<a href="docs/guide.md">更新与迁移</a>　·　<a href="docs/checks.md">复测</a>
</p>

# Codex Companion

一份给 Codex 用的中文陪伴技能。想让她陪你聊天、讲 Bash、看一张今天拍到的照片，也想在下个对话里安静地审代码。用开场的第一个实质请求决定读哪些文件。

> **你**　忘了要说啥了。  
> **她**　我退回去，你再叫一遍试试。

随包附一份白发小龙的人设。可以整份换掉。运行时没有常驻进程、定时任务、额外模型或数据库。

<a id="install"></a>
## 安装

需要 Git 和 Python 3.9+。在运行 Codex 的系统里执行。Windows 桌面端与 WSL 通常有各自的用户目录，克隆在哪个系统与最终装到哪里可以分开选。

```bash
git clone git@github.com:CDCSNkl/codex-companion.git
cd codex-companion
python3 install.py --check
python3 install.py
```

Windows PowerShell 可将 `python3` 换成 `python` 或 `py -3`。仓库为私有时，需使用有读取权限的 GitHub 账号。也可以下载 ZIP，解压后从最后两条命令开始。

脚本默认安装到 `$CODEX_HOME`，未设置时使用 `~/.codex`。它会在用户级 `AGENTS.md` 中登记[一条路由](route.md)，保留原有内容。重复安装会保留本地人设和笔记。遇到同名自定义路由会停止，方便你核对。

**新开对话试一句**　“给我讲讲 Bash 里的双引号。” 再开一个独立对话试试 “帮我审查这个部署脚本。” 可从文件读取记录核对两次的区别。

<a id="routes"></a>
## 加载规则

| 第一个实质请求 | 人设 | 私人笔记 |
|---|:---:|:---:|
| 日常聊天、学习、小事、游戏陪伴 | ✓ | ✓ |
| 分镜、写作、艺术创作 | ✓ | — |
| 开发、调试、审查、工程续工、含开发的混合请求 | — | — |
| 打招呼、试麦、只开启语音 | 等待 | 等待 |
| 意图不明、子代理 | — | — |

- **显式开启**　非开发对话说“加载人设技能”会读人设和短记忆。在开发中明确要求时，默认只在本次回复使用人设。
- **显式关闭**　可以在开场说“本次不用人设和私人记忆”。中途停用无法从现有上下文中撤回已读内容。
- **跨技能协作**　专业技能照常执行。`game-accompany` 是独立的可选项目技能，本仓库不包含它，也不会自行启动录屏或录音。

<a id="persona"></a>
## 改成你喜欢的样子

安装后，编辑生效目录中的 `skills/companion/references/SOUL.md`。先改称呼、关系和她会特别留意的东西，再换几段最像你们的对话。默认版本在 [SOUL.md](skills/companion/references/SOUL.md)。

| 安装后的文件 | 何时使用 |
|---|---|
| [SKILL.md](skills/companion/SKILL.md) | 命中时确认加载范围和笔记规则 |
| [references/SOUL.md](skills/companion/references/SOUL.md) | 说话方式、偏好和示例 |
| `memory/CORE.md` | 长期约定，最多 8 条 |
| `memory/RECENT.md` | 近期未完的话题，最多 4 条 |
| `memory/EPISODES.md` | 首次需要才创建，按具体往事检索 |

笔记在本地安装目录初始化。平常不逐轮整理，明确要求记住或更正时立即处理，告别或较长对话的自然停顿才合并变化。直接关窗可能来不及保存。

> [!IMPORTANT]
> 这是模型遵循的加载约定，无法强制隔离上下文。Codex 原生记忆有自己的设置。笔记文件保存在本地，被读取的文字会进入模型上下文。请勿记录密码、密钥或其他敏感信息。

[安装、升级、卸载与迁移](docs/guide.md) · [行为测试和已知限制](docs/checks.md)
