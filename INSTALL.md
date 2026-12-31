# PRD to PROD Skills 安装指南

**简体中文** · [English](INSTALL.en.md) · [返回首页](README.md)

**第一次用？先看前两节就够了。** 让 AI 帮你安装，再去客户端里找一找刚装好的技能。手头只有 ZIP 包或这台机器没装 Python，直接看第三节。

**只想加月度工作计划？** 使用当前源码中的安装脚本和 `--skill monthly-work-plan`，或从[技能总览](docs/项目技能总览.md#library)下载独立包。已发布的 v0.1.1 安装包仍为原来的 39 项。

**从 v0.1.0 升级？** v0.1.1 更新了原有的 39 项技能。遇到同名冲突时，安装脚本会在写入任何文件前停止。

1. 解压 [v0.1.1 完整安装包](https://github.com/soniclr/prd-to-prod-skills/releases/download/v0.1.1/prd-to-prod-skills-v0.1.1.zip)，按第 4 节用当前客户端和准备升级的技能范围运行预览。
2. 逐项比较冲突，保留自己的修改。确认要替换后，只将选中的旧技能移到技能目录之外备份。其他技能保持原样。
3. 用相同参数重新预览，通过后再安装并执行 `--check`。新开对话确认技能可见，保留备份以便对照自己的修改。

**多端用户请先核对预览中的目标路径。** 默认共享安装把技能文件放在 `~/.agents/skills/`，在 `~/.claude/skills/` 建立目录链接。设置了 `CLAUDE_CONFIG_DIR` 时，Claude Code 使用该目录下的 `skills/`。备份前记下链接指向，连同原文件夹和链接一起移出。若两端是独立副本，分别备份。

## 一、复制一句话发给 AI

自动安装需要 Python 3.10 或更高版本。把下面这句话发给能访问代码仓库、操作本机文件的 Claude Code、Codex 或 Antigravity。默认装到当前客户端的个人目录，你可以跨项目使用。

```text
请帮我安装 https://github.com/soniclr/prd-to-prod-skills 里的全部技能，并按 INSTALL.md 核验。
```

已经下载仓库或解压了 [GitHub Release](https://github.com/soniclr/prd-to-prod-skills/releases) 的完整安装包？打开包含 `skills/` 和 `scripts/` 的文件夹，改用下面这句话。

```text
请帮我安装当前仓库的全部技能，并按 INSTALL.md 核验。
```

**只装一部分，或装到多个客户端**

- **只想先试几项**　把“全部技能”换成“测试类技能”或具体名称，如 `proj-doc-system-prd`。
- **Claude Code 和 Codex 都要用**　在末尾补一句“同时安装到 Claude Code 和 Codex”。

## 二、怎么确认装好了？

1. **看安装汇报**　核对目标目录、所选数量、新增和已存在的数量。只有 `--check` 通过，才能确认这次选中的文件都齐了。
2. **在客户端里找一找**　新开一个对话，试着选中一项刚装好的技能。以原始需求整理为例，按你用的客户端输入对应名称。
   - Claude Code 用 `/proj-doc-intake`。
   - Codex 用 `$proj-doc-intake`。

   能在菜单里选中它，说明客户端已经识别了这一项。只装了部分技能时，请换成自己选的名称。

3. **没出现怎么办？** 检查运行安装命令和使用客户端的环境是否在同一台电脑、同一容器和同一账号下。必要时重启客户端再试。

## 三、手动用 ZIP 包安装（不靠命令行 / 适用于 Antigravity）

不方便运行脚本时，可以手动安装。

- **先选包**　在 [GitHub Release](https://github.com/soniclr/prd-to-prod-skills/releases) 下载完整安装包，或在 [40 项技能总览](docs/项目技能总览.md) 第 3 节找单项包、第 6 节找分类包。
- **再放进技能目录**　完整安装包解压后先进入 `skills/`，单项包或分类包可直接找与技能同名的文件夹。确认文件夹里能直接看到 `SKILL.md`，再把整个文件夹连同参考资料和授权文件一起复制到下表的目标位置。遇到同名项先比较，避免覆盖本地改动。

| 你使用的工具 | 命令行参数 | 默认个人技能目录 |
| --- | --- | --- |
| [Codex](https://developers.openai.com/codex/skills/) | `--target codex` | `~/.agents/skills/`（其他读取该共享目录的工具也可能发现这些技能） |
| [Claude Code](https://code.claude.com/docs/en/skills) | `--target claude` | `~/.claude/skills/`（若设置了绝对路径 `CLAUDE_CONFIG_DIR`，则用其下的 `skills/`） |
| Codex 和 Claude Code | `--target both` | 全新安装时只存一份，Claude Code 通过目录链接引用。系统不支持链接时使用独立副本 |
| [Antigravity](https://antigravity.google/docs/customization-discovery/) | `--target antigravity` | `~/.gemini/config/skills/`，桌面端和命令行共用 |
| 三端共享 | `--target all` | Codex、Claude Code 和 Antigravity 共用一份。无法创建目录链接时使用独立副本 |

## 四、自己在终端里跑安装脚本

脚本只用 Python 3.10+ 标准库，可离线运行。在仓库根目录或解压后含 `scripts/` 的目录中，依次执行预览、安装、核验。每一步成功后再执行下一步。

每次都要指定 `--target`。不加筛选参数就安装全部 40 项。按分类用 `--group`，按名称用 `--skill`，同一参数可重复，二者不能混用。准确名称见 [40 项技能总览](docs/项目技能总览.md) 第 3 节，离线时也可以直接看 `skills/` 下的目录名。

| 技能分类 | 命令行参数 | 包含数量 |
| --- | --- | ---: |
| 项目文档 | `--group doc` | 9 |
| 开发 | `--group dev` | 6 |
| 测试 | `--group test` | 7 |
| 规格驱动开发（SDD） | `--group sdd` | 5 |
| AI 评测 | `--group ai` | 4 |
| 生产发布 | `--group release` | 3 |
| 持续运营 | `--group ops` | 5 |
| 月度规划 | `--group plan` | 1 |

### 示例 1：给 Codex 安装全部 40 项技能

```sh
python3 scripts/install.py --target codex --dry-run
python3 scripts/install.py --target codex
python3 scripts/install.py --target codex --check
```

### 示例 2：只给 Claude Code 安装两项 PRD 技能

```sh
python3 scripts/install.py --target claude --skill proj-doc-system-prd --skill proj-doc-feature-prd --dry-run
python3 scripts/install.py --target claude --skill proj-doc-system-prd --skill proj-doc-feature-prd
python3 scripts/install.py --target claude --skill proj-doc-system-prd --skill proj-doc-feature-prd --check
```

### 示例 3：同时给两端安装开发和测试技能（共 13 项）

```sh
python3 scripts/install.py --target both --group dev --group test --dry-run
python3 scripts/install.py --target both --group dev --group test
python3 scripts/install.py --target both --group dev --group test --check
```

### 示例 4　给三个客户端单独安装月度工作计划

```sh
python3 scripts/install.py --target all --skill monthly-work-plan --dry-run
python3 scripts/install.py --target all --skill monthly-work-plan
python3 scripts/install.py --target all --skill monthly-work-plan --check
```

**退出码说明**：脚本全程输出中文。退出码 `0` 表示预览、安装或核验通过（预览不写入任何文件）；非零退出时请按提示先处理冲突或权限问题，不要把部分成功算作全部通过。

## 五、给 AI 安装助手的执行规范（人类读者可跳过）

当用户把上面的安装请求发给 Claude Code、Codex 或 Antigravity 时，请严格按以下 4 步执行：

1. **确认来源**：已在本地打开本仓库时直接使用本地文件；收到仓库 URL 时，将用户指定的可信仓库克隆到独立临时目录（遵循指定分支或标签），核对 `skills/`、`scripts/install.py` 与本文件来自同一版本。严禁修改用户项目代码、远程配置或推送。
2. **确认目标与范围**：默认只装到发出请求的本机客户端（对当前用户生效），仅在用户明确要求时使用 `--target both` 或 `--target all`。未点名技能或分类时全量安装；来源或目标不明确时先向用户说明缺口。
3. **预览 → 安装 → 核验三步分开跑**：检查脚本后，在仓库根目录用 Python 3.10+ 和同一组目标/范围参数，依次分开执行 `--dry-run`、正式安装和 `--check`；前一步报错立即停下排查。脚本只读本库 `skills/` 文件、不联网、不复制手册、不改动其他客户端配置，也不会运行技能内置脚本。选择 Codex 时会同时检查 `~/.codex/skills/`（或绝对路径 `CODEX_HOME/skills/`）下的同名冲突。
4. **完整汇报结果**：汇报目标路径、所选技能数、新增数、已存在数、冲突项和未验证项（双端全量通常对应 80 个目录入口，三端全量对应 120 个目录入口，均为 40 项独立技能）；文件校验通过后，如客户端支持列举技能，再核对名称可见。

**旧版补齐与冲突保护规则**：
- **旧版补齐**：若已装技能仅缺少本版随附的授权文件（`LICENSE` / `LICENSE-CC-BY-4.0.txt` / `ATTRIBUTION.md`）、其余内容完全一致，重新安装仅补齐缺失文件；`--dry-run` 只预览，补齐前 `--check` 返回非零退出码。
- **冲突保护**：同名且内容完全一致时直接复用；任何内容修改（含授权文件被改）、失效链接、指向源码仓库的链接或旧 Codex 目录存在独立同名项，都会在写入前阻止整批操作。严禁删除、强制覆盖或擅自换目录；若写入中途发生磁盘或权限错误，保留现场并用 `--check` 核对。
- **随包授权**：每个技能目录均含 MIT 许可 `LICENSE`，含 CC BY 4.0 教学材料的目录另附 `LICENSE-CC-BY-4.0.txt` 与 `ATTRIBUTION.md`，转发或安装时请一并保留（详见 [授权范围与署名](ATTRIBUTION.md)）。

[回到首页](README.md) · [查看 40 项技能总览](docs/项目技能总览.md) · [打开离线阅读稿](docs/项目技能总览.html)
