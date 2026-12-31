"""用 Pandoc 3 重建中英文首页、安装指南、发布说明和署名说明。加 --check 可只读核对。"""
import argparse
from html import escape
from pathlib import Path
import re
import subprocess
from urllib.parse import unquote

if __package__:
    from .install import skill_dirs
else:
    from install import skill_dirs

ROOT = Path(__file__).resolve().parents[1]
PAGES = ("README", "README.en", "INSTALL", "INSTALL.en", "CHANGELOG", "CHANGELOG.en", "ATTRIBUTION")
REPO = "https://github.com/soniclr/prd-to-prod-skills"


def skill_options(markdown):
    """Derive the translated option labels from the catalog in this README."""
    table = "\n".join(row for row in markdown.splitlines() if row.startswith("|"))
    rows = re.findall(r"\[([^\]]+)\]\(skills/([a-z0-9-]+)/SKILL\.md\)", table)
    names = {path.name for path in skill_dirs()}
    if len(rows) != len(names) or {key for _, key in rows} != names:
        raise ValueError("Each skill must have exactly one link in the README table.")
    return "\n".join(
        f'<option value="{key}">{escape(label)} · {key}</option>' for label, key in rows
    )


def reading_link(match):
    path = unquote(match[1])
    if not path.startswith("docs/") and path[:-3] not in PAGES:
        return match[0]
    if not (ROOT / path).with_suffix(".html").is_file() and path[:-3] not in PAGES:
        return match[0]
    return 'href="' + match[1][:-3] + '.html"'


def render(stem):
    source = ROOT / f"{stem}.md"
    markdown = source.read_text(encoding="utf-8")
    title = markdown.splitlines()[0].removeprefix("# ")
    if REPO not in markdown:
        raise ValueError(f"Missing repository address in {source.name}")
    depth = 3 if stem.startswith("CHANGELOG") else 2
    command = ["pandoc", "-f", "gfm", "--wrap=none", "--toc", f"--toc-depth={depth}",
               "--template=scripts/readme.template", "--metadata", f"pagetitle={title}",
               "-V", f"repo={REPO}", "-V", f"source={source.name}"]
    if stem.endswith(".en"):
        command += ["-V", "english"]
    if stem.startswith("README"):
        command += ["-V", "home", "-V", "options=" + skill_options(markdown)]
    page = subprocess.check_output([*command, source.name], cwd=ROOT).decode("utf-8")
    # Markdown links stay useful on GitHub. Local reading pages open HTML siblings.
    body, footer = page.split("<footer>", 1)
    body = re.sub(r'href="([^"#?]+\.md)"', reading_link, body)
    return body.replace(".zip?raw=true", ".zip") + "<footer>" + footer


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    for name in PAGES:
        path = ROOT / f"{name}.html"
        output = render(name)
        if not args.check:
            path.write_text(output, encoding="utf-8")
        if path.read_text(encoding="utf-8") != output:
            raise SystemExit(f"Please regenerate {path.name}")
        print(f"{path.name} OK")
