# PRD to PROD Skills 发布说明

**简体中文** · [English](CHANGELOG.en.md) · [返回首页](README.md)

## 尚未发布

新增 `monthly-work-plan`，共 40 项技能。没有路线图也可以通过对话制定月度目标，生成一页汇报和可折叠的待办清单。安装脚本支持单独安装到 Antigravity，也能同时安装到 Codex、Claude Code 和 Antigravity。原有 `--target both` 仍只覆盖 Codex 和 Claude Code。

## v0.1.1 · 2026-12-29

本版重点优化了 **39 项技能的输出可读性与协作体验**——让 AI 交付的文档、评测和代码报告不再像冷冰冰的审计清单，而是结论先行、说清利弊、好读易接手。例如在《交付与移交》样稿里，新版开篇第一句就直接回答业务最关心的“今晚门店日结金额对不上该找谁”，不让接班人先翻半天背景。

> **v0.1.1 文档修订版**　与首次发布的 v0.1.1 相比，本次更新了中英文首页、安装指南和发布说明。39 项技能、安装脚本和两套实战手册均未变。已安装 v0.1.1 的用户无需重装。完整安装包已重新打包，请用本次随附的校验清单核对新下载的文件。

### 这次改了什么

- **39 项技能全面优化输出表达。** 遇到方案取舍时，主动列出可行选项、各自影响与推荐理由；开发、测试与评测报告先用大白话交代用户能做什么、实际验了什么、还缺哪些证据，再附编号与明细。
- **9 项文档技能同步升级 12 份模板和 17 份样稿。** 在 GitHub 直接浏览 Markdown 时，标题保留可点击跳转且不再露出 `{#...}` 排版代码；离线阅读稿里的场景对照表改为默认展开全表，也支持按需单选聚焦。
- **打包时自动同步公开样稿。** 指南里的模板和样稿与同版本安装包中的原件保持一致；沿用旧式 Pandoc 标题属性的 Markdown 仍可正常生成阅读稿。

全部技能名称、触发描述、日常调用示例和安装脚本保持不变。待确认的选项不构成授权，严重错误仍须单列，不能用平均分抵消。

### 安装与升级

**已安装 v0.1.0？** 与 v0.1.0 相比，39 项技能均有更新。检测到同名冲突时，脚本会在写入前停止。请先对照差异、备份旧目录以保留自己的修改，再按[升级步骤](INSTALL.md)重新安装与核验。

首次安装可以把下面这句话发给 Claude Code 或 Codex。

```text
请帮我从 https://github.com/soniclr/prd-to-prod-skills 的 v0.1.1 标签安装全部 39 项技能，按该版本的 INSTALL.md 先预览、再安装、最后核验。
```

安装脚本需要 Python 3.10 或更高版本。两套中文实战手册和练习沿用 v0.1.0 的内容，已经下载的读者可以继续使用。

| [GitHub Release](https://github.com/soniclr/prd-to-prod-skills/releases/tag/v0.1.1) | 解压后从哪里开始 |
| --- | --- |
| [完整安装包](https://github.com/soniclr/prd-to-prod-skills/releases/download/v0.1.1/prd-to-prod-skills-v0.1.1.zip) | 打开 `INSTALL.html`。包含全部技能、安装脚本和中英文指南。 |
| [传统软件项目实战手册与练习](https://github.com/soniclr/prd-to-prod-skills/releases/download/v0.1.1/software-handbook-zh-CN-v0.1.1.zip) | 打开 `传统软件项目实战手册.html`，试着处理一次库存短收。 |
| [AI 项目实战手册与练习](https://github.com/soniclr/prd-to-prod-skills/releases/download/v0.1.1/ai-handbook-zh-CN-v0.1.1.zip) | 打开 `AI项目实战手册.html`，检查售后助手能对客户承诺什么。 |
| [SHA-256 校验清单](https://github.com/soniclr/prd-to-prod-skills/releases/download/v0.1.1/SHA256SUMS.txt) | 三个 ZIP 与清单放在同一目录后，可运行 `shasum -a 256 -c SHA256SUMS.txt`。 |

## v0.1.0 · 2026-12-29

**本次重新打包**　首页和安装指南按新手上手顺序重新编排。两套手册补清了离线练习、模拟数据和真实执行的边界。39 项技能与安装脚本未变，已安装的用户无需重装。旧压缩包与本页新版的校验值不同，下载新版请使用本页的校验清单。

首个正式版把 **39 项独立技能**和**两套中文实战手册**放在一起。可以只选一项解决眼前的问题，也可以跟着同一个案例，从原始需求走到上线后的第一次复盘。

### 下载与安装

| [GitHub Release](https://github.com/soniclr/prd-to-prod-skills/releases/tag/v0.1.0) | 解压后从哪里开始 |
| --- | --- |
| [完整安装包](https://github.com/soniclr/prd-to-prod-skills/releases/download/v0.1.0/prd-to-prod-skills-v0.1.0.zip) | 打开 `INSTALL.html`。包含全部技能、安装脚本和中英文指南。 |
| [传统软件项目实战手册与练习](https://github.com/soniclr/prd-to-prod-skills/releases/download/v0.1.0/software-handbook-zh-CN-v0.1.0.zip) | 打开 `传统软件项目实战手册.html`，试着处理一次库存短收。 |
| [AI 项目实战手册与练习](https://github.com/soniclr/prd-to-prod-skills/releases/download/v0.1.0/ai-handbook-zh-CN-v0.1.0.zip) | 打开 `AI项目实战手册.html`，检查售后助手能对客户承诺什么。 |
| [SHA-256 校验清单](https://github.com/soniclr/prd-to-prod-skills/releases/download/v0.1.0/SHA256SUMS.txt) | 三个 ZIP 与清单放在同一目录后，可运行 `shasum -a 256 -c SHA256SUMS.txt`。 |

也可以把这句话发给能访问仓库和本机文件的 Claude Code 或 Codex。

```text
请帮我从 https://github.com/soniclr/prd-to-prod-skills 的 v0.1.0 标签安装全部 39 项技能，按该版本的 INSTALL.md 先预览、再安装、最后核验。
```

[安装脚本](INSTALL.md)使用 Python 3.10+ 标准库，支持 Codex、Claude Code 或两端共享。可以按单项、分类或全量安装。检测到同名技能内容冲突时，会在写入前停止。安装包解压后可离线使用。Antigravity 需手动安装。

### 这一版能做什么

- **从需求到运营**　文档 9 项、开发 6 项、测试 7 项、规格驱动开发（SDD）5 项、AI 评测 4 项、生产发布 3 项、持续运营 5 项。
- **用同一案例比较两种做法**　每套手册都有 15 个阶段，可在日常开发、SDD 和对照视图间切换。每步都给出输入材料、可复制的请求、产出示例和交接条件。随包附 Markdown、HTML、案例材料、离线练习与 CSV 交接表。
- **传统软件**　东店发出 5 件，西店只收到 4 件。跟着调拨单查明哪些可以入库、哪一件仍在途，再验证重复操作会不会多记库存。
- **AI 应用**　客户问能否改期，助手何时能提交申请？如果回执丢失，如何避免重复建单？用样例核对政策依据、客户确认和申请状态。

### 验证与授权

离线练习保留了修复前后的结果。库存新版通过 12/12 项，AI 新版规则通过 8/8 项。AI 练习使用固定样例，未调用在线模型。实际项目仍需用自己的数据和环境验收。

技能指令、代码和可复用模板采用 [MIT](LICENSE)。原创教学正文和配图采用 [CC BY 4.0](LICENSE-CC-BY-4.0.txt)。转发或改编时请保留相应的[许可与署名](ATTRIBUTION.md)。
