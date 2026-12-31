# PRD to PROD Skills

[简体中文](README.md) · **English** · [Installation guide](INSTALL.en.md) · [Release notes](CHANGELOG.en.md) · [Skill catalog](#all-40-skills) · [Offline toolkit](docs/开发技能公开版/离线使用包.zip?raw=true)

![PRD to PROD, from product requirements to production](assets/brand.svg)

**One letter separates PRD from PROD. These 40 standalone skills cover the work in between.**

Ask Claude Code or Codex to write a product requirements document (PRD), and a passing suggestion can become a firm requirement. Ask whether a build is ready to ship, and it’s easy to overlook how to roll it back.

These skills guide the questions, checks, and handoffs at each stage of a software or AI project. **Start with the one that fits today’s task.**

The overview, installation guide, and release notes are bilingual. The skill instructions, templates, and practice handbooks are in Simplified Chinese.

[![MIT](assets/license-mit.svg)](LICENSE) Skills and code · [![CC BY 4.0](assets/license-cc-by.svg)](LICENSE-CC-BY-4.0.txt) Handbooks and illustrations · [License scope](ATTRIBUTION.md)

**New monthly planner**  If you have no roadmap, `monthly-work-plan` asks about outcomes, open work and available time. It turns your answers into a one-page brief and an interactive checklist with steps and acceptance criteria. [Interactive example](skills/monthly-work-plan/assets/example.html) · [Standalone ZIP](docs/开发技能公开版/独立包/monthly-work-plan.zip?raw=true)

**[What changed in v0.1.1](https://github.com/soniclr/prd-to-prod-skills/releases/tag/v0.1.1)** All 39 skills now emphasize clear outcomes. When a decision is needed, the guidance calls for options and a recommendation with reasons. Development and test reports explain what users can do, what was verified, and what evidence is missing. See the updated [handover example in Chinese](docs/公开发布/样稿/交付与移交/示例.md).

## Which skill fits your task?

| Task in front of you | Common pitfall | Which skill to use and what to check |
| --- | --- | --- |
| **Organize raw feedback** | Turns casual wishes into confirmed requirements | Preserves exact quotes, sources, conflicts, and open decisions (`proj-doc-intake`) |
| **Write a PRD** | Produces vague prose developers cannot test | Defines clear scope, role permissions, rejection behavior, and acceptance checks (`proj-doc-system-prd`) |
| **Fix a bug** | Breaks old flows or claims “fixed” without proof | Reproduces failures first, verifies fixes with tests, and guards existing behavior (`proj-dev-fix`) |
| **Evaluate AI or ship** | Approves a release from one average score | Compares matched runs, flags critical regressions separately, and lists missing evidence (`proj-ai-eval` / `proj-release-readiness`) |

## Step 1. Install with one prompt

Send this prompt to a Claude Code, Codex or Antigravity session that can access the repository and local files. The installer requires Python 3.10 or later.

```text
Install all skills from https://github.com/soniclr/prd-to-prod-skills for me and verify the installation using INSTALL.en.md.
```

By default, skills install into your personal user directory for the client you ask. Replace “all skills” with “the testing skills” or a single name such as `proj-doc-system-prd` to install a subset, or add “for both Claude Code and Codex” to share across both clients. The installer preserves local changes and stops on conflicts.

[Beginner installation guide](INSTALL.en.md) · [v0.1.1 installer (original 39 skills)](https://github.com/soniclr/prd-to-prod-skills/releases/download/v0.1.1/prd-to-prod-skills-v0.1.1.zip) · [Current 40-skill ZIP](docs/开发技能公开版/完整项目40项.zip?raw=true) · [Manual setup for Antigravity](https://antigravity.google/docs/customization-discovery/)

**Already using v0.1.0?** The installer stops if a skill with the same name has different contents. Follow the [upgrade instructions](INSTALL.en.md) to keep your local changes.

## Step 2. Try a stock transfer

Open a fresh session and consider this question. **East Store shipped five items, but West Store received only four. Can West Store sell those four today?**

Type `/proj-doc-intake` in Claude Code or `$proj-doc-intake` in Codex (see [Intake skill](skills/proj-doc-intake/SKILL.md)), then send the following request.

> The East Store shipping clerk says five units were shipped. The West Store receiving clerk counted only four. The receiving clerk wants to book those four as sellable stock right away, while the regional manager worries nobody will track the missing unit. Preserve each account, identify disagreements, and list what still needs checking and who needs to decide. Leave feature design for later.

**Check whether the summary separates reported claims from verified facts.** Here is a sample.

```text
[Reported] East Store reports shipping 5 units. West Store reports receiving 4.
[To verify] Ask both stores to compare dispatch and receipt records. Is the missing unit still in transit or lost?
[Disagreement] West Store wants to book 4 sellable units immediately; the manager fears the missing unit will be forgotten.
[Open decisions]
1. Business owner: May West Store book 4 sellable units now while tracking the missing 1 separately?
2. Business owner: Who is authorized to write off the missing unit if it is confirmed lost?
```

Once the business owner approves partial receipts, choose a workflow that fits your team.

- **Everyday development.** Write tests and implement the rule. Without confirmation, stock stays unchanged. After confirmation, sellable stock increases by four and one item stays pending. A retry must never count twice.
- **Spec-driven development (SDD).** When teams share requirements or rules change often, give each rule a stable ID. Link it to tasks, counterexamples, and test records so you can trace a change to the code and tests it affects.

## Step 3. Pick a handbook (Simplified Chinese)

First-time readers only need **one** of the two handbooks below. Each covers 15 stages with inputs, prompts, and handoff criteria. Download the exercises to try the examples offline.

| Hands-on handbook (pick one) | What you can verify yourself | Companion files |
| --- | --- | --- |
| **[Traditional software handbook](docs/传统软件项目实战手册.md)** (multi-store inventory transfers) | Switch roles in the browser to test partial receipts, follow-up receipts, and write-offs. Use the local scripts to test concurrent requests and legacy data upgrades | [Handoff sheet](docs/传统软件项目实战手册.assets/阶段交接表.csv) · [Lab ZIP](docs/传统软件项目实战手册与练习.zip?raw=true) |
| **[AI project handbook](docs/AI项目实战手册.md)** (AI support assistant) | Distinguish “request submitted” from “appointment changed.” Test the five-minute cutoff and score three sets of simulated responses offline | [Handoff sheet](docs/AI项目实战手册.assets/阶段交接表.csv) · [Lab ZIP](docs/AI项目实战手册与练习.zip?raw=true) |

**Prefer an interactive offline reader?** Extract the [offline toolkit](docs/开发技能公开版/离线使用包.zip?raw=true) and open `项目技能总览.html` in a browser to search all 40 skills and copy prompts. Open either handbook to switch between everyday development, SDD, and comparison views.

## All 40 skills

Pick the outcome you need today. Each link opens its `SKILL.md` (for plain-language guidance and copyable templates in Chinese, see [the 40-skill overview](docs/项目技能总览.md)).

| Category | Count | Skills |
| --- | --- | --- |
| Project docs | 9 | [Intake](skills/proj-doc-intake/SKILL.md) · [Analysis](skills/proj-doc-analysis/SKILL.md) · [Feature PRD](skills/proj-doc-feature-prd/SKILL.md) · [System PRD](skills/proj-doc-system-prd/SKILL.md) · [Technical design](skills/proj-doc-tech-design/SKILL.md) · [Architecture](skills/proj-doc-system-design/SKILL.md) · [Test plan](skills/proj-doc-test-plan/SKILL.md) · [Project planning](skills/proj-doc-management/SKILL.md) · [Handover](skills/proj-doc-handover/SKILL.md) |
| Development | 6 | [Systems](skills/proj-dev-system/SKILL.md) · [Modules](skills/proj-dev-module/SKILL.md) · [Features](skills/proj-dev-feature/SKILL.md) · [Debugging](skills/proj-dev-fix/SKILL.md) · [Refactoring](skills/proj-dev-refactor/SKILL.md) · [Code review](skills/proj-dev-review/SKILL.md) |
| Testing | 7 | [Unit](skills/proj-test-unit/SKILL.md) · [Feature](skills/proj-test-feature/SKILL.md) · [Integration](skills/proj-test-integration/SKILL.md) · [System](skills/proj-test-system/SKILL.md) · [Regression](skills/proj-test-regression/SKILL.md) · [Performance](skills/proj-test-performance/SKILL.md) · [Release acceptance](skills/proj-test-release/SKILL.md) |
| SDD | 5 | [Specification](skills/proj-sdd-specify/SKILL.md) · [Planning](skills/proj-sdd-plan/SKILL.md) · [Implementation](skills/proj-sdd-implement/SKILL.md) · [Verification](skills/proj-sdd-verify/SKILL.md) · [Change tracking](skills/proj-sdd-change/SKILL.md) |
| AI evaluation | 4 | [Datasets](skills/proj-ai-dataset/SKILL.md) · [Response quality](skills/proj-ai-eval/SKILL.md) · [Retrieval and citations](skills/proj-ai-rag/SKILL.md) · [Agent actions](skills/proj-ai-agent/SKILL.md) |
| Release | 3 | [Readiness](skills/proj-release-readiness/SKILL.md) · [Rollout](skills/proj-release-rollout/SKILL.md) · [Rollback](skills/proj-release-rollback/SKILL.md) |
| Operations | 5 | [Monitoring](skills/proj-ops-monitor/SKILL.md) · [Incident response](skills/proj-ops-incident/SKILL.md) · [Recovery drills](skills/proj-ops-recovery/SKILL.md) · [Postmortems](skills/proj-ops-postmortem/SKILL.md) · [Service reviews](skills/proj-ops-review/SKILL.md) |
| Monthly planning | 1 | [Monthly goals and work plan](skills/monthly-work-plan/SKILL.md) |

**Optional guides (in Chinese)** · [Document sample gallery](docs/公开发布/图文技能选用指南.md) · [Development, testing, and SDD guide](docs/开发技能公开版/开发技能选用指南.md) · [Evaluation, release, and operations exercises](docs/评测发布与运营指南.md)

## Licensing and attribution

Each license applies to specific materials. Third-party materials retain their own terms.

- **[MIT](LICENSE)** covers skill instructions, code, scripts, and reusable engineering templates, including code in examples. Commercial use and modification are permitted. Keep the copyright and permission notices in all copies or substantial portions.
- **[CC BY 4.0](LICENSE-CC-BY-4.0.txt)** covers original handbooks, case studies, and illustrations, including the teaching material in `assets/example/` and the “好PRD怎么写” tutorial. Commercial use and adaptation are permitted. When sharing, credit the author, link to the source and license, indicate any changes, and retain prior change notices.

See the [attribution guide](ATTRIBUTION.md) for the full scope. Here is a sample credit for a workshop handout.

> Adapted from the inventory handbook (《传统软件项目实战手册》) in [PRD to PROD Skills](https://github.com/soniclr/prd-to-prod-skills), © 2026 soniclr, licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). This handout excerpts and rearranges the inventory transfer case study.

## Local maintenance

[skills/](skills/) contains the standalone skill sources. [docs/](docs/) holds handbooks, templates, examples, and distribution packages. Installation and checks use the Python 3.10+ standard library. Use Pandoc 3 to rebuild the overview, installation guide, and release notes in both languages. Edit examples and templates under `skills/`. Packaging refreshes the public copies in `docs/公开发布/样稿/`.

```sh
python3 scripts/render.py
python3 scripts/package.py
python3 scripts/check.py
python3 -B tests/test_install.py
python3 -B tests/test_readers.py
```

To prepare a release, run `python3 scripts/release.py`. It builds the full installer, both handbook ZIPs, and SHA-256 checksums locally in `dist/v<version>/`.

Use sanitized examples when contributing. To report a problem, include the request, expected behavior, and observed result in an [issue](https://github.com/soniclr/prd-to-prod-skills/issues).
