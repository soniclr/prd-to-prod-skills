# PRD to PROD Skills release notes

[简体中文](CHANGELOG.md) · **English** · [Back to the project](README.en.md)

## Unreleased

Added `monthly-work-plan`, bringing the catalog to 40 skills. It can interview you when no roadmap exists, then generate a one-page brief and collapsible checklist. The installer now supports Antigravity and an all-three-client target. The existing `--target both` still selects only Codex and Claude Code.

## v0.1.1 · 2026-12-29

This release focuses on **clearer, more human-readable outputs across all 39 skills**—so generated PRDs, code reviews, evaluation reports, and handovers lead with the takeaway instead of reading like dry audit logs. The opening sentence of the revised handover example answers the first question for the team on duty. Who handles it if the store’s closing totals don’t match tonight?

> **Revised v0.1.1 documentation.** This repack updates the English and Chinese READMEs, installation guides, and release notes. The 39 skills, installation script, and both handbooks are identical to the first v0.1.1 release. If you already installed v0.1.1, there is no need to reinstall. Use the new checksum file for the repackaged installer.

### What changed

- **All 39 skills** now give clearer guidance on reporting results. Decision documents explain viable options, trade-offs, and the reason for a recommendation. Development, test, and evaluation reports lead with what users can do, what was actually verified, and what evidence is still missing.
- **Nine documentation skills** include 12 updated templates and 17 revised examples. Headings on GitHub keep clickable anchors without exposing raw `{#...}` attributes. Offline comparison tables now expand all rows by default, with one-click filtering for any single scenario.
- **Checks and packaging** now keep public examples in sync with the copies bundled in the same release. Existing Markdown files with legacy Pandoc heading attributes still render.

Skill names, trigger descriptions, example prompts, and the installer are unchanged. A recommendation alone grants no permission to act, and an average score never offsets a critical error.

### Installing or upgrading

**Already installed v0.1.0?** All 39 skills have changed since v0.1.0. If a skill with the same name has different contents, the installer stops before writing any files. Compare and back up the affected folders first, then follow the [upgrade steps](INSTALL.en.md) to keep your local edits.

For a fresh install, send this to Claude Code or Codex.

```text
Install all 39 skills from the v0.1.1 tag of https://github.com/soniclr/prd-to-prod-skills. Follow INSTALL.en.md from that tag to preview, install, and verify them.
```

The installer uses Python 3.10 or later. Both handbooks are in Simplified Chinese and retain the exercises from v0.1.0. If you already have those two handbooks, you can keep them.

| [GitHub Release](https://github.com/soniclr/prd-to-prod-skills/releases/tag/v0.1.1) | Where to start after extraction |
| --- | --- |
| [Full installer](https://github.com/soniclr/prd-to-prod-skills/releases/download/v0.1.1/prd-to-prod-skills-v0.1.1.zip) | Open `INSTALL.en.html` for the 39 skills, installation script and bilingual instructions. |
| [Software handbook and exercises](https://github.com/soniclr/prd-to-prod-skills/releases/download/v0.1.1/software-handbook-zh-CN-v0.1.1.zip) | Open `传统软件项目实战手册.html` to investigate a short shipment. |
| [AI handbook and exercises](https://github.com/soniclr/prd-to-prod-skills/releases/download/v0.1.1/ai-handbook-zh-CN-v0.1.1.zip) | Open `AI项目实战手册.html` to check what a support assistant can promise a customer. |
| [SHA-256 checksums](https://github.com/soniclr/prd-to-prod-skills/releases/download/v0.1.1/SHA256SUMS.txt) | Place the three ZIPs and manifest together, then run `shasum -a 256 -c SHA256SUMS.txt`. |

## v0.1.0 · 2026-12-29

**Documentation update.** We repackaged v0.1.0 with a new quick start and clearer distinctions between offline exercises, simulated data, and live operations. All 39 skills and the installation script are unchanged. Existing users can keep their installation. Use the updated checksums below for the new archives.

The first public release includes **39 independent skills** and **two hands-on Chinese handbooks**. Choose one skill for a task, or follow a single case from the initial request to the first post-launch review.

### Download and install

| [GitHub Release](https://github.com/soniclr/prd-to-prod-skills/releases/tag/v0.1.0) | Where to start after extraction |
| --- | --- |
| [Full installer](https://github.com/soniclr/prd-to-prod-skills/releases/download/v0.1.0/prd-to-prod-skills-v0.1.0.zip) | Open `INSTALL.en.html` for the 39 skills, installation script and bilingual instructions. |
| [Software handbook and exercises](https://github.com/soniclr/prd-to-prod-skills/releases/download/v0.1.0/software-handbook-zh-CN-v0.1.0.zip) | Open `传统软件项目实战手册.html` to investigate a short shipment. |
| [AI handbook and exercises](https://github.com/soniclr/prd-to-prod-skills/releases/download/v0.1.0/ai-handbook-zh-CN-v0.1.0.zip) | Open `AI项目实战手册.html` to check what a support assistant can promise a customer. |
| [SHA-256 checksums](https://github.com/soniclr/prd-to-prod-skills/releases/download/v0.1.0/SHA256SUMS.txt) | Place the three ZIPs and manifest together, then run `shasum -a 256 -c SHA256SUMS.txt`. |

You can also send this prompt to Claude Code or Codex with access to the repository and local files.

```text
Install all 39 skills from the v0.1.0 tag of https://github.com/soniclr/prd-to-prod-skills. Use INSTALL.en.md from that tag to preview, install, and verify them.
```

The [installer](INSTALL.en.md) uses the Python 3.10+ standard library. Install one skill, a category, or the whole set for Codex, Claude Code, or both. It checks for conflicts before writing and works offline after extraction. Antigravity requires manual installation.

### What you can do

- **Follow a project through production.** Choose from documentation (9), development (6), testing (7), spec-driven development or SDD (5), AI evaluation (4), release (3), and operations (5).
- **Compare two workflows.** Switch between everyday development, SDD, and a combined view across 15 stages in each handbook. Each stage includes inputs, a prompt, sample output, and handoff criteria. Both ZIPs include Markdown, HTML, case materials, offline exercises, and a CSV handoff sheet.
- **Software.** One store ships five items and another receives four. Decide what can enter inventory, trace the missing item, and check that retries cannot double-count stock.
- **AI.** A customer asks about rescheduling. Decide when the assistant may submit a request, then handle a lost receipt without submitting twice. Check the policy, customer consent, and request status.

The overview, installation guide, and release notes are bilingual. Skill instructions, templates, and handbooks are in Simplified Chinese.

### Verification and licensing

The exercises include before-and-after results. The revised inventory example passed 12/12 checks and the revised AI rules passed 8/8. These are offline examples with fixed inputs. They do not measure live model performance or validate a production deployment.

Skill instructions, code, and reusable templates use [MIT](LICENSE). Original teaching text and illustrations use [CC BY 4.0](LICENSE-CC-BY-4.0.txt). Keep the applicable [notices and attribution](ATTRIBUTION.md) when sharing or adapting the materials.
