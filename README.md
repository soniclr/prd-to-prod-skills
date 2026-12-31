# PRD to PROD Skills

**简体中文** · [English](README.en.md) · [安装指南](INSTALL.md) · [发布说明](CHANGELOG.md) · [40 项技能总览](docs/项目技能总览.md) · [离线工具箱](docs/开发技能公开版/离线使用包.zip?raw=true)

![PRD 到 PROD，走完从需求到生产的交付过程](assets/brand.svg)

**从 PRD 到 PROD，只差一个 O，中间有 40 个可独立使用的项目 Skills。**

你让 Claude Code 或 Codex “帮我写个 PRD”，最怕它把客户随口一提的想法写成定论。让它“看看能不能上线”，又怕它只测了最顺的那条路，漏掉失败时怎么回退。

这套技能把每一步该问的问题、该做的检查和该交给下一位同事的材料写清楚了。传统软件和 AI 应用都能用。**不用一次学完 40 项，今天卡在哪一步，就挑哪一项。**

[![MIT](assets/license-mit.svg)](LICENSE) 技能与代码　[![CC BY 4.0](assets/license-cc-by.svg)](LICENSE-CC-BY-4.0.txt) 手册与插图　[授权范围](ATTRIBUTION.md)

**新增月度工作计划**　没有路线图时，`monthly-work-plan` 会先问清月底要交付什么、手头有哪些任务、时间够不够，再整理出一页汇报和可勾选的待办。每项都有操作说明和验收条件。[查看交互示例](skills/monthly-work-plan/assets/example.html) · [下载单项包](docs/开发技能公开版/独立包/monthly-work-plan.zip?raw=true)

**[v0.1.1 更新了什么？](https://github.com/soniclr/prd-to-prod-skills/releases/tag/v0.1.1)**　39 项技能的输出更注重结论先行与可读性：遇到方案取舍会列出选项、影响和推荐理由，研发与测试报告先交代用户能做什么、实际验了什么、还缺哪些证据（可参考新版[交接样稿](docs/公开发布/样稿/交付与移交/示例.md)）。

## 第一次来？先看这四个场景

| 你手头想干的事 | 容易踩的坑 | 用哪项技能，重点看什么 |
| --- | --- | --- |
| **整理零散需求** | 把客户随口提的建议直接当成拍板需求 | 保留原话、出处与分歧，拆清“已确认”和“待谁拍板”（`proj-doc-intake`） |
| **写需求文档（PRD）** | 堆砌“简洁智能”空话，研发看了没法开工 | 写清范围边界、角色权限、异常拒绝提示和可验收标准（`proj-doc-system-prd`） |
| **修 Bug** | 修好一处，老功能却坏了 | 先复现，再修复。复测原场景和受影响的老功能，标出还没测的部分（`proj-dev-fix`） |
| **评估 AI 回答，判断能否上线** | 平均分涨了，却漏看了编造答案或越权操作 | 同题逐轮对照，单列严重错误和未测项，说明还缺哪些上线依据（`proj-ai-eval` / `proj-release-readiness`） |

## 第一步　用一句话安装

把下面这句话发给能访问代码仓库并操作本机文件的 Claude Code、Codex 或 Antigravity。自动安装需要 Python 3.10 或更高版本。

```text
请帮我安装 https://github.com/soniclr/prd-to-prod-skills 里的全部技能，并按 INSTALL.md 核验。
```

- 默认装到你当前客户端的个人技能目录，供当前用户跨项目使用。
- 只想先装一小部分？把“全部技能”换成“测试类技能”或具体名称（如 `proj-doc-system-prd`）。
- 同时用两个客户端？在末尾加上“同时安装到 Claude Code 和 Codex”。脚本会先查同名项，遇到内容冲突就停下来，保留你的本地修改。

[查看新手安装指南](INSTALL.md) · [v0.1.1 安装包（原 39 项）](https://github.com/soniclr/prd-to-prod-skills/releases/download/v0.1.1/prd-to-prod-skills-v0.1.1.zip) · [当前 40 项技能包](docs/开发技能公开版/完整项目40项.zip?raw=true) · [Antigravity 手动导入说明](https://antigravity.google/docs/customization-discovery/)

**已安装 v0.1.0？** 本次技能内容有更新。遇到同名冲突时，安装脚本会在写入任何文件前停止。请按[安装指南](INSTALL.md)里的升级步骤备份旧目录并保留本地修改。

## 第二步　拿一张调拨单试试

装完后新开一个对话，试试这个门店常见的问题。**东店发了 5 件货，西店拆箱只收到 4 件，今天能不能先把收到的 4 件卖出去？**

在 Claude Code 里输入 `/proj-doc-intake`，或在 Codex 里输入 `$proj-doc-intake`，选中[原始需求整理](skills/proj-doc-intake/SKILL.md)，再发下面这段话。

> 东店发货员说已经发出 5 件，西店收货员拆箱只收到 4 件。西店收货员想先把 4 件入库开卖，区域主管担心少了的那 1 件没人跟进。请保留各方说法，列出分歧、还需要核实的事实，以及要找谁拍板的问题。先不要设计功能。

**先看它有没有分清“听到的说法”和“已经核实的事实”。** 下面是一段示例。

```text
【各方说法】东店发货员说发了 5 件，西店收货员说只收到 4 件。
【还要核实】请两店核对发货单和收货记录。相差的 1 件还在路上，还是确实丢失了？
【各方分歧】西店收货员希望先将 4 件入库开卖；区域主管担心先入库会导致少的 1 件无人跟进。
【待找谁拍板】
1. 业务负责人：少收货时，能否先按实收 4 件入可售、另 1 件单独挂账追踪？
2. 业务负责人：若最终确认货已丢损，谁有权执行核损？
```

等业务方确认允许先收 4 件，再挑一条适合团队的路线。

- **日常开发**　规则清楚就直接写用例、改代码。比如，未确认时库存不能变，确认后西店可售库存增加 4 件，另有 1 件待核。重复提交也只能记一次账。
- **规格驱动开发（SDD）**　多人协作或规则常变时，给“少收必须显式确认”编个固定号，关联开发任务、反例和实测记录。以后规则改了，就能顺着编号查到受影响的代码和测试。

## 第三步　挑一本实战手册，从需求走到上线运营

第一次用，**挑一本跟着做就够了**。两本手册各有 15 个阶段，每一步都写了要带什么材料、怎么向 AI 提问、拿到什么结果才能往下走。想直接动手，就下载对应的离线练习包。

| 实战手册（挑一本读即可） | 你能在里面亲手验证什么 | 配套练习材料 |
| --- | --- | --- |
| **[传统软件项目实战手册](docs/传统软件项目实战手册.md)**（多门店库存调拨） | 在浏览器里切换东店、西店和主管，试试少收、补收与核损。用本机脚本另测并发抢单和老单升级 | [阶段交接表](docs/传统软件项目实战手册.assets/阶段交接表.csv) · [离线练习包](docs/传统软件项目实战手册与练习.zip?raw=true) |
| **[AI 项目实战手册](docs/AI项目实战手册.md)**（AI 售后助手） | 客户要求改期时，AI 售后助手怎样区分“已提交申请”和“预约已更改”？在本机验证确认卡满 5 分钟后能否新建申请，再给三组模拟回答打分 | [阶段交接表](docs/AI项目实战手册.assets/阶段交接表.csv) · [离线练习包](docs/AI项目实战手册与练习.zip?raw=true) |

**想要更好的交互式离线阅读体验？** 下载并完整解压 [离线工具箱](docs/开发技能公开版/离线使用包.zip?raw=true)，直接用浏览器打开里面的 `项目技能总览.html`，搜索 40 项技能、复制请求。再打开对应的手册，就能切换日常开发、SDD 和对照阅读。

## 40 项技能完整目录

点下方名称可直接查看对应 `SKILL.md`。如果想看大白话说明、直接复制模板和术语速查表，先看 [40 项技能总览](docs/项目技能总览.md)。

| 分类 | 数量 | 技能清单 |
| --- | --- | --- |
| 项目文档 | 9 | [原始需求](skills/proj-doc-intake/SKILL.md) · [需求分析](skills/proj-doc-analysis/SKILL.md) · [功能 PRD](skills/proj-doc-feature-prd/SKILL.md) · [系统 PRD](skills/proj-doc-system-prd/SKILL.md) · [专项方案](skills/proj-doc-tech-design/SKILL.md) · [系统架构](skills/proj-doc-system-design/SKILL.md) · [测试方案](skills/proj-doc-test-plan/SKILL.md) · [项目管理](skills/proj-doc-management/SKILL.md) · [交付移交](skills/proj-doc-handover/SKILL.md) |
| 开发 | 6 | [系统开发](skills/proj-dev-system/SKILL.md) · [模块开发](skills/proj-dev-module/SKILL.md) · [功能开发](skills/proj-dev-feature/SKILL.md) · [故障修复](skills/proj-dev-fix/SKILL.md) · [重构](skills/proj-dev-refactor/SKILL.md) · [代码审查](skills/proj-dev-review/SKILL.md) |
| 测试 | 7 | [单元](skills/proj-test-unit/SKILL.md) · [功能](skills/proj-test-feature/SKILL.md) · [集成](skills/proj-test-integration/SKILL.md) · [系统](skills/proj-test-system/SKILL.md) · [回归](skills/proj-test-regression/SKILL.md) · [性能](skills/proj-test-performance/SKILL.md) · [版本验收](skills/proj-test-release/SKILL.md) |
| 规格驱动（SDD） | 5 | [规格定义](skills/proj-sdd-specify/SKILL.md) · [任务拆解](skills/proj-sdd-plan/SKILL.md) · [按规格实施](skills/proj-sdd-implement/SKILL.md) · [规格核验](skills/proj-sdd-verify/SKILL.md) · [变更归档](skills/proj-sdd-change/SKILL.md) |
| AI 评测 | 4 | [评测集](skills/proj-ai-dataset/SKILL.md) · [回答质量](skills/proj-ai-eval/SKILL.md) · [检索与引用](skills/proj-ai-rag/SKILL.md) · [智能体执行](skills/proj-ai-agent/SKILL.md) |
| 生产发布 | 3 | [上线准备](skills/proj-release-readiness/SKILL.md) · [分批发布](skills/proj-release-rollout/SKILL.md) · [发布回退](skills/proj-release-rollback/SKILL.md) |
| 持续运营 | 5 | [监控告警](skills/proj-ops-monitor/SKILL.md) · [事故响应](skills/proj-ops-incident/SKILL.md) · [恢复演练](skills/proj-ops-recovery/SKILL.md) · [事故复盘](skills/proj-ops-postmortem/SKILL.md) · [运营回顾](skills/proj-ops-review/SKILL.md) |
| 月度规划 | 1 | [月度目标与工作计划](skills/monthly-work-plan/SKILL.md) |

**按需查阅**　[图文文档样稿库](docs/公开发布/图文技能选用指南.md) · [研发、测试与 SDD 深读](docs/开发技能公开版/开发技能选用指南.md) · [评测、发布与运营练习](docs/评测发布与运营指南.md)

## 授权与署名

两种许可按内容分别适用，第三方材料遵循各自许可。

- **[MIT](LICENSE)** 适用于技能指令、代码、脚本和可复用工程模板（含示例中的代码）。允许商用与修改，分发副本或实质部分时请保留版权与许可声明。
- **[CC BY 4.0](LICENSE-CC-BY-4.0.txt)** 适用于原创手册、案例正文与插图（含技能内 `assets/example/` 示例与《好PRD怎么写》教程）。允许商用与改编，分享时请署名、附来源与许可链接并注明所做修改。

完整范围见 [署名指南](ATTRIBUTION.md)。下面是一份培训讲义的署名示例。

> 改编自 [PRD to PROD Skills](https://github.com/soniclr/prd-to-prod-skills)《传统软件项目实战手册》，© 2026 soniclr，采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。本讲义节选并重排了库存调拨案例。

## 在本地维护仓库

[skills/](skills/) 保存 40 项独立技能源码，[docs/](docs/) 保存实战手册、样稿、模板与分发包。安装与校验脚本只用 Python 3.10+ 标准库。修改首页、安装指南或发布说明后，用 Pandoc 3 重建双语阅读稿。样稿和模板请改 `skills/` 下的原件，打包时会同步到 `docs/公开发布/样稿/`。

```sh
python3 scripts/render.py
python3 scripts/package.py
python3 scripts/check.py
python3 -B tests/test_install.py
python3 -B tests/test_readers.py
```

准备发布时，再运行 `python3 scripts/release.py`，在 `dist/v<版本号>/` 中生成完整安装包、两套手册和 SHA-256 校验清单。脚本只在本地打包。

提交示例或反馈问题时请务必脱敏，欢迎在 [Issues](https://github.com/soniclr/prd-to-prod-skills/issues) 里附上原始请求、预期行为与实际结果。
