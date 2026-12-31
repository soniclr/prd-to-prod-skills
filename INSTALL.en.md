# Install PRD to PROD Skills

[简体中文](INSTALL.md) · **English** · [Back to the project](README.en.md)

**New here? Start with sections 1 and 2.** If you prefer a ZIP or don’t have Python installed, skip to section 3.

**Adding the monthly planner?** Use the current checkout with `--skill monthly-work-plan` or get the standalone ZIP from the [skill catalog](docs/项目技能总览.md#library). The published v0.1.1 installer contains the original 39 skills.

**Upgrading from v0.1.0?** Version 0.1.1 updated all 39 original skills. If a skill with the same name has different contents, the installer stops before writing any files.

1. Extract the [v0.1.1 installer](https://github.com/soniclr/prd-to-prod-skills/releases/download/v0.1.1/prd-to-prod-skills-v0.1.1.zip). Run the preview in section 4 for the same client and set of skills you use today.
2. Compare the reported conflicts and save your edits. Once you have chosen which skills to replace, move just those old folders to a backup outside the skills directories. Keep unrelated skills in place.
3. Repeat the preview. Once it passes, install and run `--check` with the same options. Open a fresh session and check that your skills appear. Keep the backup until you have reviewed your local edits.

**Using multiple clients? Check the paths in the preview first.** By default, a shared installation stores the files under `~/.agents/skills/` and creates directory links under `~/.claude/skills/`. If you set `CLAUDE_CONFIG_DIR`, Claude Code uses the `skills/` folder there. Record each link target before moving both the links and their original folders to the backup. If each client has its own copy, back up both copies.

## 1. Send one prompt to your AI client

The installer requires Python 3.10 or later. Send this prompt to Claude Code, Codex or Antigravity with access to the repository and local files. By default, skills are available across projects for your account in that client.

```text
Install all skills from https://github.com/soniclr/prd-to-prod-skills for me and verify the installation using INSTALL.en.md.
```

Already have a local clone or the full installer from [GitHub Releases](https://github.com/soniclr/prd-to-prod-skills/releases)? Open the extracted folder containing `skills/` and `scripts/` and use the following prompt.

```text
Install all skills from the current repository and verify the installation using INSTALL.en.md.
```

- **Install only a subset**: replace “all skills” with “the testing skills” or a specific name such as `proj-doc-system-prd`.
- **Share across both clients**: add “for both Claude Code and Codex” to the prompt.

## 2. Verify the installation

1. **Check the summary.** Confirm the target directory and counts for selected, added, and reused skills. A successful `--check` verifies the files for all selected skills.
2. **Try a skill in a fresh session.** Type `/proj-doc-intake` in Claude Code or `$proj-doc-intake` in Codex. If you installed a subset, use a name you selected. Seeing it in the menu confirms that the client recognizes that skill.
3. **Not showing up?** Check that the installer and your client ran on the same computer, user account, or container, then restart the client if needed.

## 3. Manual installation from a ZIP (including Antigravity)

Download the full installer from [GitHub Releases](https://github.com/soniclr/prd-to-prod-skills/releases), or use the [Chinese skill catalog](docs/项目技能总览.md) for individual ZIPs (section 3) and category ZIPs (section 6).

Extract the archive. In the full installer, open `skills/` first. Look for the skill folder with `SKILL.md` directly inside it. Copy the entire folder, including references and licenses, to the appropriate directory below. Compare any existing copy before replacing it.

| Client | CLI target | Default personal skills directory |
| --- | --- | --- |
| [Codex](https://developers.openai.com/codex/skills/) | `--target codex` | `~/.agents/skills/` (other tools reading this shared path may also discover them) |
| [Claude Code](https://code.claude.com/docs/en/skills) | `--target claude` | `~/.claude/skills/` (or `$CLAUDE_CONFIG_DIR/skills/` when set to an absolute path) |
| Codex and Claude Code | `--target both` | Keeps one shared copy on fresh installs and links Claude Code to it (falls back to a copy if symlinks are unavailable) |
| [Antigravity](https://antigravity.google/docs/customization-discovery/) | `--target antigravity` | `~/.gemini/config/skills/` for the app and CLI |
| All three clients | `--target all` | Codex, Claude Code and Antigravity share one copy when symlinks are available |

## 4. Advanced: run the installer script yourself

The script uses only the Python 3.10+ standard library and works offline. Start in the repository root or the extracted folder containing `scripts/`. Run each step separately and proceed only if it succeeds.

Always specify `--target`. Omit scope flags for all 40 skills or repeat either `--group` or `--skill` to select a subset. The two filters cannot be combined. See section 3 of the [Chinese skill catalog](docs/项目技能总览.md) or use the directory names in `skills/` offline.

| Category | Flag | Skills |
| --- | --- | ---: |
| Documentation | `--group doc` | 9 |
| Development | `--group dev` | 6 |
| Testing | `--group test` | 7 |
| Spec-driven development | `--group sdd` | 5 |
| AI evaluation | `--group ai` | 4 |
| Production releases | `--group release` | 3 |
| Operations | `--group ops` | 5 |
| Monthly planning | `--group plan` | 1 |

### Install all 40 skills for Codex

```sh
python3 scripts/install.py --target codex --dry-run
python3 scripts/install.py --target codex
python3 scripts/install.py --target codex --check
```

### Install only the two PRD skills for Claude Code

```sh
python3 scripts/install.py --target claude --skill proj-doc-system-prd --skill proj-doc-feature-prd --dry-run
python3 scripts/install.py --target claude --skill proj-doc-system-prd --skill proj-doc-feature-prd
python3 scripts/install.py --target claude --skill proj-doc-system-prd --skill proj-doc-feature-prd --check
```

### Install 13 development and testing skills for both clients

```sh
python3 scripts/install.py --target both --group dev --group test --dry-run
python3 scripts/install.py --target both --group dev --group test
python3 scripts/install.py --target both --group dev --group test --check
```

### Install the monthly planner for all three clients

```sh
python3 scripts/install.py --target all --skill monthly-work-plan --dry-run
python3 scripts/install.py --target all --skill monthly-work-plan
python3 scripts/install.py --target all --skill monthly-work-plan --check
```

**Exit codes**: the script prints status messages in Chinese. Exit code `0` means the preview, install, or check passed (preview writes nothing). A nonzero exit code means you should inspect the reported conflict or error before continuing.

## 5. Instructions for the installing AI agent (human readers may skip)

When a user asks Claude Code, Codex or Antigravity to install skills using this guide, follow these four steps:

1. **Verify the source**: use the open local repository when available. If given a trusted Git URL, clone into a separate temporary directory (honoring any specified branch or tag) and confirm `skills/`, `scripts/install.py`, and this file come from the same revision. Never modify the user's project, remotes, or push changes.
2. **Select target and scope**: default to the requesting client for the current user; use `--target both` or `--target all` only when explicitly requested. Install all skills unless specific skills or groups are named. Stop and ask if the source or target is unclear.
3. **Preview, install, and verify separately**: inspect the script, then run it from the repository root with Python 3.10+ using identical flags across three separate calls: `--dry-run`, install, and `--check`. Stop on any error. The script copies only `skills/`, works offline, never runs bundled skill scripts, never copies handbooks, and never alters other client settings. For Codex, it also checks `~/.codex/skills/` (or `$CODEX_HOME/skills/` when set to an absolute path) for conflicts.
4. **Report the outcome**: state destination paths, selected count, added vs. reused items, any conflicts, and unverified steps (a full dual-client install typically creates 80 directory entries for 40 skills, or 120 entries with all three clients). Where possible, confirm the client lists the installed skill names.

**Upgrades, conflict safety, and bundled licenses**:
- **License backfill upgrades**: if an installed skill differs only by missing bundled license/attribution files, reinstalling adds just those missing files (`--dry-run` previews without writing; `--check` exits nonzero until backfilled).
- **Conflict safety**: identical copies are reused; any content edits (including modified license files), broken symlinks, symlinks pointing into the source repo, or separate same-name entries in the legacy Codex directory block the entire batch before any write. Never delete, force-overwrite, or switch destinations automatically; on disk/permission errors mid-write, keep the partial state and inspect with `--check`.
- **Bundled licenses**: every skill includes MIT `LICENSE`, and skills with CC BY 4.0 teaching materials also include `LICENSE-CC-BY-4.0.txt` and `ATTRIBUTION.md`. Keep these files with the skill when installing or redistributing (see [license scope and attribution](ATTRIBUTION.md)).

[Back to the project](README.en.md) · [Skill catalog in Chinese](docs/项目技能总览.md) · [Offline catalog in Chinese](docs/项目技能总览.html)
