# PRD to PROD Skills 发布说明

**简体中文** · [English](CHANGELOG.en.md) · [返回首页](README.md)

## v0.1.1 · 2026-12-29

**今晚日结金额对不上，该找谁？** 新版交接样稿第一句就说明，仍由原值守组处理。等支持人员能独立补算，双方确认了接管范围和时间，再交给新团队。

### 这次改了什么

- **39 项技能都调整了交付写法。** 需要做决定时，文档给出可行选项和推荐理由。开发和测试报告先说明用户能做什么、实际验证了什么、哪一步还缺证据。
- **9 项文档技能更新了 12 份模板和 17 份样稿。** 在 GitHub 阅读时，标题保留跳转位置，排版参数不再露出。离线阅读稿默认展示全部场景，可以单独查看一行，再切回全表。
- **打包时同步公开样稿。** 指南里的模板和样稿与安装到本机的版本保持一致。沿用旧式 Pandoc 标题属性的 Markdown 仍可生成阅读稿。

技能名、触发描述、默认提示词和安装脚本保持不变。待确认的选项不能视为授权，严重错误仍须单列，不能用平均分抵消。

### 安装与升级

**已安装 v0.1.0？** 脚本遇到同名但内容不同的技能会停下。请先对照差异，备份需要替换的旧目录，再按[升级步骤](INSTALL.md)操作，保留自己的修改。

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
