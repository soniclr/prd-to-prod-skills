# PRD to PROD Skills 安装指南

**简体中文** · [English](INSTALL.en.md) · [返回首页](README.md)

把下面这句话发给能操作本机文件的 Claude Code 或 Codex。默认安装到当前客户端，供你在本机各个项目中使用。

```text
请帮我安装 https://github.com/soniclr/prd-to-prod-skills 里的全部技能，并按 INSTALL.md 核验。
```

已打开本仓库或解压了 [GitHub Release](https://github.com/soniclr/prd-to-prod-skills/releases) 的完整安装包时，请在包含 `skills/` 和 `scripts/` 的目录中使用本地文件。

```text
请帮我安装当前仓库的全部技能，并按 INSTALL.md 核验。
```

只想试用一部分时，把“全部技能”换成“测试类技能”或具体名称，例如 `proj-doc-system-prd`。需要两个客户端共用时，在请求中注明“同时安装到 Claude Code 和 Codex”。

## 给安装助手的步骤

1. **确认来源。** 已打开本仓库时直接使用本地文件。收到仓库地址时，将用户指定的可信仓库克隆到独立的临时目录，遵循用户指定的分支或版本。先核对 `skills/`、`scripts/install.py` 和本文是否来自同一版本。不要修改用户项目或其远程配置，也不要推送。
2. **确定范围。** 默认只装到提出请求的本机客户端，对当前用户生效。只在用户要求两端时选择 `both`。未指定技能范围时选全部，点名或指定分类时仅选对应项。缺少明确来源或无法识别目标时先说明缺口。
3. **预览再安装。** 检查脚本后，从仓库根目录调用 Python 3.10+。使用同一组目标和范围参数，先加 `--dry-run`，无冲突再执行安装，最后加 `--check`。三次分开执行，前一步失败时先处理原因。脚本只读本库技能文件，不联网，不执行技能中的脚本。
4. **交代结果。** 报告安装位置、所选技能数、新增、已存在、冲突和未验证项。双端全量安装通常有 78 个目录入口，对应 39 项技能。文件通过后，若客户端可列出技能，再核对所选名称是否可见。无权写入或无法列举时说明实际验证到哪一步。

**旧版升级**　如果已装技能只缺少本版附带的授权文件，其余内容完全一致，重新安装只补齐缺失文件。`--dry-run` 仅预览，`--check` 在文件补齐前返回非零退出码。两者都不会写入。

**冲突保护**　同名且内容一致时复用。其他内容差异（含已有授权文件被修改）、链接失效、链接指向源码仓库或旧 Codex 目录中另有独立的同名项，都会阻止本批写入。不要删除、强制覆盖或自动改用其他目录。若写入中途发生磁盘或权限错误，保留现场，用 `--check` 核对已写入的部分。

## 选择目标

| 发给谁 | 目标参数 | 默认个人目录 |
| --- | --- | --- |
| [Codex](https://developers.openai.com/codex/skills/) | `--target codex` | `~/.agents/skills/`，其他支持该共享目录的工具也可能发现这些技能 |
| [Claude Code](https://code.claude.com/docs/en/skills) | `--target claude` | `~/.claude/skills/`，如已设置 `CLAUDE_CONFIG_DIR` 则使用其下的 `skills/`，请提供绝对路径 |
| 明确要求双端 | `--target both` | 新装时只保留一份共享文件，Claude Code 通过目录链接引用。不支持链接时使用独立副本 |

脚本只安装 `skills/proj-*/` 内的文件，不链接临时下载目录，不复制仓库里的手册，也不更改其他客户端配置。选择 Codex 时还会检查 `~/.codex/skills/` 下的同名项。设置了 `CODEX_HOME` 时，会检查该绝对路径下的 `skills/`。

**[Antigravity](https://antigravity.google/docs/skills/)**　只提供手动选装说明。请按所用版本支持的方式导入完整技能目录。本脚本没有 Antigravity 安装目标。

## 选择技能范围

不加范围参数即可安装全部。指定分类使用 `--group`，指定单项使用 `--skill`。同一参数可以重复，两种参数不能混用。可从[技能总览](docs/项目技能总览.md)查找准确名称。

| 分类 | 参数 | 本版数量 |
| --- | --- | ---: |
| 文档 | `--group doc` | 9 |
| 开发 | `--group dev` | 6 |
| 测试 | `--group test` | 7 |
| 规格驱动开发 | `--group sdd` | 5 |
| AI 评测 | `--group ai` | 4 |
| 生产发布 | `--group release` | 3 |
| 持续运营 | `--group ops` | 5 |

### 给 Codex 安装全部 39 项技能

```sh
python3 scripts/install.py --target codex --dry-run
python3 scripts/install.py --target codex
python3 scripts/install.py --target codex --check
```

### 只给 Claude Code 安装两项 PRD 技能

```sh
python3 scripts/install.py --target claude --skill proj-doc-system-prd --skill proj-doc-feature-prd --dry-run
python3 scripts/install.py --target claude --skill proj-doc-system-prd --skill proj-doc-feature-prd
python3 scripts/install.py --target claude --skill proj-doc-system-prd --skill proj-doc-feature-prd --check
```

### 为两端安装开发和测试技能，共 13 项

```sh
python3 scripts/install.py --target both --group dev --group test --dry-run
python3 scripts/install.py --target both --group dev --group test
python3 scripts/install.py --target both --group dev --group test --check
```

## 如何知道安装成功

**检查文件**　脚本输出为中文。退出码 0 表示本次预览、安装或核验成功。预览不会写入文件。核验会比对所选目录的入口、参考资料、模板、脚本和授权文件。非零退出时查看提示，不把成功的部分算成全部通过。

**检查客户端**　新开会话，选择一项实际装过的技能。以原始需求整理为例，在 Claude Code 输入 `/proj-doc-intake`，或在 Codex 输入 `$proj-doc-intake`，观察名称能否被选中。没有出现时检查客户端与脚本是否在同一台机器、同一账号或容器中，必要时重启客户端。

**使用 ZIP 安装**　GitHub Release 的完整安装包内含安装脚本，可在解压目录中离线执行上面的命令。单项包和分类包可手动安装，解压后按上表将所需的 `proj-…` 目录连同全部配套文件放入目标位置。

**随包授权**　每个技能目录都有 MIT 许可文件 `LICENSE`。含 CC BY 4.0 教学材料的目录还附有 `LICENSE-CC-BY-4.0.txt` 和 `ATTRIBUTION.md`。安装或转发时请一并保留，详见[授权范围与署名](ATTRIBUTION.md)。

[回到首页](README.md) · [查看技能总览](docs/项目技能总览.md) · [打开离线阅读稿](docs/项目技能总览.html)
