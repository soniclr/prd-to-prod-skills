# PRD to PROD Skills

[简体中文](README.md) · **English** · [Installation guide](INSTALL.en.md) · [Release notes](CHANGELOG.en.md) · [Skill catalog](#all-39-skills) · [Offline toolkit](docs/开发技能公开版/离线使用包.zip?raw=true)

![PRD to PROD, from product requirements to production](assets/brand.svg)

**One letter separates PRD from PROD. These 39 agent skills cover the work in between.**

Use Claude Code or Codex to turn a request into a product requirements document (PRD), implement the behavior, test it, and decide whether the evidence supports a release. Pick any skill independently across **seven categories**. Both software and AI projects can follow everyday development or spec-driven development (SDD).

This overview and the installation guide are bilingual. The skill instructions, templates, and practice handbooks are in Simplified Chinese.

[![MIT](assets/license-mit.svg)](LICENSE) Skills and code · [![CC BY 4.0](assets/license-cc-by.svg)](LICENSE-CC-BY-4.0.txt) Handbooks and illustrations · [License scope](ATTRIBUTION.md)

## Install with one prompt

Send this to a Claude Code or Codex session that can access the repository and work with local files.

```text
Install all skills from https://github.com/soniclr/prd-to-prod-skills for me and verify the installation using INSTALL.en.md.
```

By default, installation targets the client you ask, across projects for your user account. Replace “all skills” with “the testing skills” or `proj-doc-system-prd` to narrow the scope. To share the skills, ask for both Claude Code and Codex. The installer reuses identical files and stops on conflicts to preserve local changes.

[Installation steps](INSTALL.en.md) · [Full installer v0.1.0](https://github.com/soniclr/prd-to-prod-skills/releases/download/v0.1.0/prd-to-prod-skills-v0.1.0.zip) · [Manual ZIP](docs/开发技能公开版/完整项目39项.zip?raw=true) · [Manual setup for Antigravity](https://antigravity.google/docs/skills/)

## Start with one decision

**One store ships five items. The other gets four. Can it sell those four today?**

Try [Intake](skills/proj-doc-intake/SKILL.md). Type `/proj-doc-intake` in Claude Code or `$proj-doc-intake` in Codex, then give it this request.

> The sending store says it shipped five units. The receiving store got four. The clerk wants to book those four now. The manager is worried nobody will follow up on the missing unit. Keep each account intact, flag disagreements, and identify who can resolve each open question.

Who can write off the missing item? Once the business owner confirms the rule, choose how to carry the decision into the software.

- **Everyday development** works well when the rule is clear. Implement confirmation for a partial receipt. Submit it again and check that sellable stock increased by exactly four and one unit still awaits resolution.
- **Spec-driven development (SDD)** helps several teams change the same rule. Give the confirmation requirement an ID and connect it to a task, a counterexample, and a test result. When the rule changes, you can see which tests to rerun.

## Two hands-on projects

Both handbooks cover 15 stages from the first interview to a post-launch review. Each step gives you inputs, a prompt, a sample deliverable, and criteria for handing off the work.

| Project | What you can verify | Practice materials |
| --- | --- | --- |
| [Inventory transfers](docs/传统软件项目实战手册.md) | Switch roles to receive the missing unit or write it off. Test competing requests and migrate existing transfers. | [Handoff sheet](docs/传统软件项目实战手册.assets/阶段交接表.csv) · [Lab ZIP](docs/传统软件项目实战手册与练习.zip?raw=true) |
| [AI support assistant](docs/AI项目实战手册.md) | Can the assistant distinguish “request submitted” from “appointment changed”? Compare responses and actual writes across versions. | [Handoff sheet](docs/AI项目实战手册.assets/阶段交接表.csv) · [Lab ZIP](docs/AI项目实战手册与练习.zip?raw=true) |

**Read offline.** Extract the [offline toolkit](docs/开发技能公开版/离线使用包.zip?raw=true) and open `项目技能总览.html` in a browser. Inside each handbook you can switch development modes, search for a skill, and copy prompts. Exercises use fictional data. Production rollouts and incident responses are simulations.

## All 39 skills

Choose the outcome you need today. Each link opens the corresponding `SKILL.md`.

| Category | Count | Skills |
| --- | --- | --- |
| Project docs | 9 | [Intake](skills/proj-doc-intake/SKILL.md) · [Analysis](skills/proj-doc-analysis/SKILL.md) · [Feature PRD](skills/proj-doc-feature-prd/SKILL.md) · [System PRD](skills/proj-doc-system-prd/SKILL.md) · [Technical design](skills/proj-doc-tech-design/SKILL.md) · [Architecture](skills/proj-doc-system-design/SKILL.md) · [Test plan](skills/proj-doc-test-plan/SKILL.md) · [Project planning](skills/proj-doc-management/SKILL.md) · [Handover](skills/proj-doc-handover/SKILL.md) |
| Development | 6 | [Systems](skills/proj-dev-system/SKILL.md) · [Modules](skills/proj-dev-module/SKILL.md) · [Features](skills/proj-dev-feature/SKILL.md) · [Debugging](skills/proj-dev-fix/SKILL.md) · [Refactoring](skills/proj-dev-refactor/SKILL.md) · [Code review](skills/proj-dev-review/SKILL.md) |
| Testing | 7 | [Unit](skills/proj-test-unit/SKILL.md) · [Feature](skills/proj-test-feature/SKILL.md) · [Integration](skills/proj-test-integration/SKILL.md) · [System](skills/proj-test-system/SKILL.md) · [Regression](skills/proj-test-regression/SKILL.md) · [Performance](skills/proj-test-performance/SKILL.md) · [Release acceptance](skills/proj-test-release/SKILL.md) |
| SDD | 5 | [Specification](skills/proj-sdd-specify/SKILL.md) · [Planning](skills/proj-sdd-plan/SKILL.md) · [Implementation](skills/proj-sdd-implement/SKILL.md) · [Verification](skills/proj-sdd-verify/SKILL.md) · [Change tracking](skills/proj-sdd-change/SKILL.md) |
| AI evaluation | 4 | [Datasets](skills/proj-ai-dataset/SKILL.md) · [Response quality](skills/proj-ai-eval/SKILL.md) · [Retrieval and citations](skills/proj-ai-rag/SKILL.md) · [Agent actions](skills/proj-ai-agent/SKILL.md) |
| Release | 3 | [Readiness](skills/proj-release-readiness/SKILL.md) · [Rollout](skills/proj-release-rollout/SKILL.md) · [Rollback](skills/proj-release-rollback/SKILL.md) |
| Operations | 5 | [Monitoring](skills/proj-ops-monitor/SKILL.md) · [Incident response](skills/proj-ops-incident/SKILL.md) · [Recovery drills](skills/proj-ops-recovery/SKILL.md) · [Postmortems](skills/proj-ops-postmortem/SKILL.md) · [Service reviews](skills/proj-ops-review/SKILL.md) |

[Document examples](docs/公开发布/图文技能选用指南.md) · [Development and testing](docs/开发技能公开版/开发技能选用指南.md) · [Evaluation, releases, and operations](docs/评测发布与运营指南.md)

## Licensing and attribution

Each license applies to specific materials. Third-party materials retain their own terms.

- **[MIT](LICENSE)** covers skill instructions, code, scripts, and reusable engineering templates, including code in examples. Commercial use and modification are permitted. Keep the copyright and permission notices in all copies or substantial portions.
- **[CC BY 4.0](LICENSE-CC-BY-4.0.txt)** covers original handbooks, case studies, and illustrations, including the teaching material in `assets/example/` and the “好PRD怎么写” tutorial. Commercial use and adaptation are permitted. When sharing, credit the author, link to the source and license, indicate any changes, and retain prior change notices.

See the [attribution guide](ATTRIBUTION.md) for the full scope. Here is a sample credit for a workshop handout.

> Adapted from the inventory handbook (《传统软件项目实战手册》) in [PRD to PROD Skills](https://github.com/soniclr/prd-to-prod-skills), © 2026 soniclr, licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). This handout excerpts and rearranges the inventory transfer case study.

## Local maintenance

[skills/](skills/) contains the standalone skill sources. [docs/](docs/) holds handbooks, templates, examples, and distribution packages. Installation and checks use the Python 3.10+ standard library. Rebuild both languages of the overview and installation guide with Pandoc 3 after editing them.

```sh
python3 scripts/render.py
python3 scripts/package.py
python3 scripts/check.py
python3 -B tests/test_install.py
```

The packaging script syncs license files for each skill and rebuilds individual, category, full, and exercise archives as well as the offline toolkit. Use sanitized examples. To report a problem, include the request, expected behavior, and observed result in an [issue](https://github.com/soniclr/prd-to-prod-skills/issues).
