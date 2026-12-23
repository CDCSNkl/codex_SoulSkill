<p align="center">
  <img src="docs/cover.svg" width="100%" alt="Codex Companion · 白发小龙和她的本地记忆" />
</p>

<p align="center">
  <strong>聊得熟一点，写代码时少带一点。</strong><br/>
  <a href="#install">安装</a>　·　<a href="#routes">加载规则</a>　·　<a href="#persona">定制人设</a>　·　<a href="docs/guide.md">更新与迁移</a>　·　<a href="docs/checks.md">复测</a>
</p>

# codex_SoulSkill · Codex Companion

一款超轻量的 Codex 中文人格技能。按开场意图加载资料，闲聊和学习带上人设与本地短记忆，艺术创作只读人设，开发和代码审查默认关闭。随包附一份白发小龙的人设，可以整份换掉。运行时无需常驻进程、定时任务、额外模型或数据库。

> **你**　忘了要说啥了。  
> **她**　我退回去，你再叫一遍试试。

### 已通过哪些测试？

| 检查项目 | 本轮结果 |
|:---|:---|
| **安装与升级** | Windows 和 WSL Arch Linux 各通过 **6/6** 项，覆盖重复安装、配置冲突和保留私人笔记 |
| **按需加载** | 7 个新对话共 **11/11** 轮符合预期，开发中途闲聊未补载，另测子代理未读取陪伴资料 |
| **知识问答** | Bash 与知识库检索共 **12/12** 份通过关键事实核对 |
| **代码对照** | 6 份函数各通过 **210** 个用例，实改任务澄清指令后复测 **6/6** 通过 |

创作复测的 16 份文字稿由两位模型评审盲评，仅人设与未加载两组均分都是 **5.00 / 6**。前一轮两道题由未加载组领先。小样本无法证明两种状态等效。[查看测试方法、初测失败与适用范围](docs/checks.md)

<a id="install"></a>
## 安装

需要 Git 和 Python 3.9+。在运行 Codex 的系统里执行。Windows 桌面端与 WSL 通常有各自的用户目录，克隆在哪个系统与最终装到哪里可以分开选。

```bash
git clone git@github.com:CDCSNkl/codex_SoulSkill.git
cd codex_SoulSkill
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
