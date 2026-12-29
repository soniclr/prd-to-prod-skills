# PRD to PROD Skills release notes

[简体中文](CHANGELOG.md) · **English** · [Back to the project](README.en.md)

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
