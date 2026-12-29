# Install PRD to PROD Skills

[简体中文](INSTALL.md) · **English** · [Back to the project](README.en.md)

Send this prompt to Claude Code or Codex in a session that can work with local files. By default, skills are available to your user account across projects in the client you ask.

```text
Install all skills from https://github.com/soniclr/prd-to-prod-skills for me and verify the installation using INSTALL.en.md.
```

If you have the repository or the full installer from [GitHub Releases](https://github.com/soniclr/prd-to-prod-skills/releases), open the extracted folder containing `skills/` and `scripts/` and use the local copy.

```text
Install all skills from the current repository and verify the installation using INSTALL.en.md.
```

To try a smaller set, replace “all skills” with “the testing skills” or a name such as `proj-doc-system-prd`. To install for both clients, add “for both Claude Code and Codex” to the prompt.

## Steps for the installing agent

1. **Check the source.** Use the open local repository when available. If given a trusted Git URL, clone it into a separate temporary directory and honor any requested branch or version. Check that `skills/`, `scripts/install.py` and this guide come from the same revision. Do not change the user’s project or its remotes or push any changes.
2. **Select the target and scope.** Use the requesting client by default. Select `both` only when requested. Install all skills unless the user names specific skills or groups. If you cannot determine the source or client, explain what is missing before proceeding.
3. **Preview, install and verify.** Review the installer and run it from the repository root with Python 3.10 or later. Keep the same target and scope throughout. Run with `--dry-run` first. If the preview succeeds, run without that flag, then run with `--check`. Stop on errors. The installer works offline and never runs scripts bundled with individual skills.
4. **Report the outcome.** Give the destination paths, the number of skills selected, what was added or already present, any conflicts and what remains unverified. A full installation for both clients typically has 78 directory entries for 39 distinct skills. After checking files, confirm that the client lists the selected names if possible. If you cannot write files or list skills, report how far you got.

**Upgrading an older copy.** If the only difference is missing license or attribution files, the installer adds just those files. `--dry-run` previews the additions. `--check` returns a nonzero exit code until the missing files are in place. Neither mode writes files.

**Conflict handling.** The installer reuses identical copies. Any other content differences (including edits to existing license files), broken links, links into the source repository or a separate same-name entry in the legacy Codex directory block the entire batch before any writes. Do not delete or overwrite existing files or switch destinations automatically. After a disk or permissions error during installation, preserve the files and use `--check` to inspect the partial result.

## Choose a client

| Client | Target | Default user directory |
| --- | --- | --- |
| [Codex](https://developers.openai.com/codex/skills/) | `--target codex` | `~/.agents/skills/`. Other tools that read this shared directory may also discover the skills. |
| [Claude Code](https://code.claude.com/docs/en/skills) | `--target claude` | `~/.claude/skills/`. If you set `CLAUDE_CONFIG_DIR`, use an absolute path. The installer uses its `skills/` subdirectory. |
| Both clients | `--target both` | On a fresh install, Claude Code links to the shared copy. If directory links are unavailable, the installer creates a separate copy. |

The installer copies files from `skills/proj-*/` only. It never links to the temporary checkout, copies the project handbooks or changes other client settings. For Codex it also checks for matching names under `~/.codex/skills/` or, if `CODEX_HOME` is set to an absolute path, its `skills/` subdirectory.

**[Antigravity](https://antigravity.google/docs/skills/)** For manual installation, import the complete directory for each selected skill using the method supported by your version. The installer has no Antigravity target.

## Choose which skills to install

Omit scope flags to install everything. Use `--group` to select a category or `--skill` for an exact name. Repeat either flag to select multiple items. The two flags are mutually exclusive. See the [skill catalog in Chinese](docs/项目技能总览.md) for exact names.

| Category | Flag | Skills |
| --- | --- | ---: |
| Documentation | `--group doc` | 9 |
| Development | `--group dev` | 6 |
| Testing | `--group test` | 7 |
| Spec-driven development | `--group sdd` | 5 |
| AI evaluation | `--group ai` | 4 |
| Production releases | `--group release` | 3 |
| Operations | `--group ops` | 5 |

### Install all 39 skills for Codex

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

## Verify the installation

**Check the files.** The installer prints messages in Chinese. Exit code 0 means the requested step succeeded. A preview writes nothing. Verification compares each selected skill’s entry file, references, templates, scripts, and license files. A nonzero exit code means you should review the output for errors or missing files.

**Check the client.** Open a new session and look for a skill you installed. If you installed the intake skill, type `/proj-doc-intake` in Claude Code or `$proj-doc-intake` in Codex and check whether it appears in the selector. If it is missing, check that the installer and client used the same computer, account and container. Restart the client if needed.

**Installing from a ZIP file.** The full installer on GitHub Releases includes the script. Run the commands above offline from the extracted folder. For individual or category ZIPs, extract the archive and copy each selected `proj-…` directory to the appropriate location above. Keep all supporting files together.

**Bundled licenses.** Every skill directory includes the MIT `LICENSE`. Skills containing CC BY 4.0 teaching materials also include `LICENSE-CC-BY-4.0.txt` and `ATTRIBUTION.md`. Keep these files with the skill when installing or redistributing it. See [license scope and attribution](ATTRIBUTION.md).

[Back to the project](README.en.md) · [Skill catalog in Chinese](docs/项目技能总览.md) · [Offline catalog in Chinese](docs/项目技能总览.html)
