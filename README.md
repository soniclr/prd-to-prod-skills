# PRD to PROD Skills

**简体中文** · [English](README.en.md) · [安装指南](INSTALL.md) · [发布说明](CHANGELOG.md) · [技能总览](docs/项目技能总览.md) · [离线工具箱](docs/开发技能公开版/离线使用包.zip?raw=true)

![PRD 到 PROD，走完从需求到生产的交付过程](assets/brand.svg)

**从 PRD 到 PROD，只差一个 O，中间有 39 个 Skills。**

让 Claude Code 和 Codex 帮你把一句需求写成产品规则，落到代码和测试，再用真实记录判断能否上线。适用于传统软件和 AI 应用，覆盖 **7 类任务**，支持日常开发和规格驱动开发（SDD）。每项技能都能独立使用。

[![MIT](assets/license-mit.svg)](LICENSE) 技能与代码　[![CC BY 4.0](assets/license-cc-by.svg)](LICENSE-CC-BY-4.0.txt) 手册与插图　[授权范围](ATTRIBUTION.md)

## 一句话安装

复制这一句发给能访问代码仓库、操作本机文件的 Claude Code 或 Codex。

```text
请帮我安装 https://github.com/soniclr/prd-to-prod-skills 里的全部技能，并按 INSTALL.md 核验。
```

默认装到当前客户端的个人技能目录。也可以把“全部技能”换成“测试类技能”或 `proj-doc-system-prd`，需要双端共享时加上“同时安装到 Claude Code 和 Codex”。脚本会先检查同名项，保留已有改动。

[按步骤安装](INSTALL.md) · [下载 v0.1.0 完整安装包](https://github.com/soniclr/prd-to-prod-skills/releases/download/v0.1.0/prd-to-prod-skills-v0.1.0.zip) · [手动安装包](docs/开发技能公开版/完整项目39项.zip?raw=true) · [在 Antigravity 中手动安装](https://antigravity.google/docs/skills/)

## 从一句需求开始

**东店发了 5 件，西店只收到 4 件。能不能先卖收到的 4 件？**

先试 [原始需求整理](skills/proj-doc-intake/SKILL.md)。在 Claude Code 输入 `/proj-doc-intake`，或在 Codex 输入 `$proj-doc-intake`，再给出这段材料。

> 东店说已发 5 件，西店只收到 4 件。店员希望先入库，主管担心剩下 1 件没人跟。请保留原话，列出已知事实、分歧和需要谁确认的问题。

一个值得追问的问题是，谁有权把少到的那件货记作损失？确认后，再选适合本轮工作的方式。

- **日常开发**　规则已经确认时，直接实现短收确认。用一次重试验证实收只增加 4 件，待核仍为 1 件。
- **规格驱动开发（SDD）**　多团队一起改规则时，给“少收须确认”编号，关联实现任务、反例和实测记录。下次改规则时能追到哪些测试需要重跑。

## 选择一套实战手册

两套手册都用 15 个阶段走完从原始需求到上线运营的过程。每一步提供输入材料、可复制的请求、输出示例和交接条件。

| 项目 | 可以亲手验证什么 | 配套材料 |
| --- | --- | --- |
| [多门店库存调拨](docs/传统软件项目实战手册.md) | 切换收货员和主管，分别走补收、核损，检查并发请求和旧单升级 | [阶段交接表](docs/传统软件项目实战手册.assets/阶段交接表.csv) · [练习包](docs/传统软件项目实战手册与练习.zip?raw=true) |
| [AI 售后助手](docs/AI项目实战手册.md) | 顾客要求改期，助手能否区分“已提交申请”和“预约已更改”？再比较两个版本的回答和实际写入 | [阶段交接表](docs/AI项目实战手册.assets/阶段交接表.csv) · [练习包](docs/AI项目实战手册与练习.zip?raw=true) |

**离线阅读**　完整解压[离线工具箱](docs/开发技能公开版/离线使用包.zip?raw=true)，用浏览器打开 `项目技能总览.html`。进入手册后可以切换路线、搜索技能、复制请求。练习使用虚构数据，生产发布与故障处置为教学推演。

## 39 项技能速查

点名称查看对应的 `SKILL.md`。按今天需要交付的结果选用即可。

| 分类 | 数量 | 技能 |
| --- | --- | --- |
| 项目文档 | 9 | [原始需求](skills/proj-doc-intake/SKILL.md) · [需求分析](skills/proj-doc-analysis/SKILL.md) · [功能 PRD](skills/proj-doc-feature-prd/SKILL.md) · [系统 PRD](skills/proj-doc-system-prd/SKILL.md) · [专项方案](skills/proj-doc-tech-design/SKILL.md) · [系统架构](skills/proj-doc-system-design/SKILL.md) · [测试方案](skills/proj-doc-test-plan/SKILL.md) · [项目管理](skills/proj-doc-management/SKILL.md) · [交付移交](skills/proj-doc-handover/SKILL.md) |
| 开发 | 6 | [系统开发](skills/proj-dev-system/SKILL.md) · [模块开发](skills/proj-dev-module/SKILL.md) · [功能开发](skills/proj-dev-feature/SKILL.md) · [故障修复](skills/proj-dev-fix/SKILL.md) · [重构](skills/proj-dev-refactor/SKILL.md) · [代码审查](skills/proj-dev-review/SKILL.md) |
| 测试 | 7 | [单元](skills/proj-test-unit/SKILL.md) · [功能](skills/proj-test-feature/SKILL.md) · [集成](skills/proj-test-integration/SKILL.md) · [系统](skills/proj-test-system/SKILL.md) · [回归](skills/proj-test-regression/SKILL.md) · [性能](skills/proj-test-performance/SKILL.md) · [版本验收](skills/proj-test-release/SKILL.md) |
| 规格驱动 | 5 | [规格定义](skills/proj-sdd-specify/SKILL.md) · [任务拆解](skills/proj-sdd-plan/SKILL.md) · [按规格实施](skills/proj-sdd-implement/SKILL.md) · [规格核验](skills/proj-sdd-verify/SKILL.md) · [变更归档](skills/proj-sdd-change/SKILL.md) |
| AI 评测 | 4 | [评测集](skills/proj-ai-dataset/SKILL.md) · [回答质量](skills/proj-ai-eval/SKILL.md) · [检索与引用](skills/proj-ai-rag/SKILL.md) · [智能体执行](skills/proj-ai-agent/SKILL.md) |
| 生产发布 | 3 | [上线准备](skills/proj-release-readiness/SKILL.md) · [分批发布](skills/proj-release-rollout/SKILL.md) · [发布回退](skills/proj-release-rollback/SKILL.md) |
| 持续运营 | 5 | [监控告警](skills/proj-ops-monitor/SKILL.md) · [事故响应](skills/proj-ops-incident/SKILL.md) · [恢复演练](skills/proj-ops-recovery/SKILL.md) · [事故复盘](skills/proj-ops-postmortem/SKILL.md) · [运营回顾](skills/proj-ops-review/SKILL.md) |

[图文文档样稿](docs/公开发布/图文技能选用指南.md) · [研发与测试指南](docs/开发技能公开版/开发技能选用指南.md) · [评测、发布与运营指南](docs/评测发布与运营指南.md)

## 授权与署名

两种许可按内容分别适用。第三方材料遵循各自的许可。

- **[MIT](LICENSE)** 适用于技能指令、代码、脚本和可复用工程模板，包括教学示例中的代码。允许商用和修改。复制或分发这些材料的副本或实质性部分时，请保留版权声明和许可声明。
- **[CC BY 4.0](LICENSE-CC-BY-4.0.txt)** 适用于原创手册、教学案例正文和插图，包括技能内 `assets/example/` 的示例内容及《好PRD怎么写》教程。允许商用和改编。分享时请适当署名、附上来源和许可链接，注明修改并保留已有的修改说明。

[署名指南](ATTRIBUTION.md)提供完整范围。将手册节选改编为培训讲义时，可以这样写。

> 改编自 [PRD to PROD Skills](https://github.com/soniclr/prd-to-prod-skills)《传统软件项目实战手册》，© 2026 soniclr，采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。本讲义节选并重排了库存调拨案例。

## 在本地维护

[skills/](skills/) 保存独立技能源码，[docs/](docs/) 保存手册、模板、示例和分发包。安装和核对脚本使用 Python 3.10+ 标准库。修改首页或安装说明后，使用 Pandoc 3 重新生成中英文阅读稿。

```sh
python3 scripts/render.py
python3 scripts/package.py
python3 scripts/check.py
python3 -B tests/test_install.py
```

打包脚本会同步各技能的授权文件，重建独立包、分类包、完整包、练习包和离线工具箱。提交示例时请使用脱敏材料。欢迎在 [Issues](https://github.com/soniclr/prd-to-prod-skills/issues) 中附上示例请求、预期行为与实际结果。
