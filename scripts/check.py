"""在本地核对项目技能、离线阅读链接和发布包。仅依赖 Python 标准库。"""
from html.parser import HTMLParser
from pathlib import Path, PurePosixPath
from urllib.parse import unquote, urlsplit
from zipfile import ZipFile
import re

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
DOCS = ROOT / "docs"
PACKS = DOCS / "开发技能公开版"


def require(ok, message):
    if not ok:
        raise SystemExit(f"检查失败　{message}")


def filemap(folder):
    return {
        f.relative_to(folder).as_posix(): f
        for f in folder.rglob("*")
        if f.is_file() and not any(part.startswith((".", "trial-")) or part == "__pycache__"
                                   for part in f.relative_to(folder).parts)
    }


class Links(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.ids = set()
        self.refs = []
        self.feed(path.read_text(encoding="utf-8"))
        self.close()

    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if key == "id":
                self.ids.add(value)
            if key in ("href", "src", "srcset") and value and not value.startswith("data:"):
                self.refs.append(value)


def check_pages():
    front = [ROOT / f"{name}{lang}.html" for name in ("README", "INSTALL") for lang in ("", ".en")]
    pages = {f: Links(f) for f in [*front, *DOCS.rglob("*.html")]}
    for page, contents in pages.items():
        for ref in contents.refs:
            url = urlsplit(ref)
            if url.scheme in ("http", "https", "mailto", "tel"):
                continue
            dest = (page.parent / unquote(url.path)).resolve() if url.path else page
            event = f"{page.relative_to(ROOT)} → {ref}"
            require(not url.scheme and not url.netloc and dest.is_relative_to(ROOT) and dest.exists(), event)
            if url.fragment and dest in pages:
                require(unquote(url.fragment) in pages[dest].ids, event)
    return len(pages)


def check_zip(path, expected):
    with ZipFile(path) as archive:
        names = archive.namelist()
        diff = set(names) ^ expected.keys()
        require(len(names) == len(expected) and not diff, f"{path.name} 文件清单差异 {sorted(diff)[:5]}")
        for name, source in expected.items():
            require(archive.read(name) == source.read_bytes(), f"{path.name} 与源文件不同　{name}")


def check_packages(skills):
    sources = filemap(SKILLS)
    for f in sources.values():
        require(not f.is_symlink(), f"技能需要包含实际文件　{f.relative_to(ROOT)}")
    for skill in skills:
        text = (skill / "SKILL.md").read_text(encoding="utf-8")
        match = re.search(r"^name: +(.+)$", text, flags=re.M)
        require(match and match[1].strip() == skill.name, f"技能名与目录不同　{skill.name}")
        base = DOCS / "公开发布" if skill.name.startswith("proj-doc-") else PACKS
        require((base / "独立包" / (skill.name + ".zip")).is_file(), f"缺独立包　{skill.name}")

    full = PACKS / f"完整项目{len(skills)}项.zip"
    offline = PACKS / "离线使用包.zip"
    exercise = PACKS / "双店调拨练习.zip"
    manuals = {DOCS / (f.stem + "与练习.zip"): f.stem for f in DOCS.glob("*项目实战手册.md")}
    # 早期分类组合单独保留，当前离线包中只提供现行组合。
    omit = {offline, *manuals, DOCS / "公开发布/七个独立技能.zip", DOCS / "公开发布/八个独立技能.zip",
            PACKS / "三个开发技能.zip", PACKS / "完整项目27项.zip"}
    required = {full, offline, exercise, *manuals}
    packages = set(DOCS.rglob("*.zip"))
    require(required <= packages and len(manuals) >= 2, "缺少完整包或手册练习")
    for path in sorted(packages):
        if path == full:
            expected = sources
        elif path == offline:
            expected = {"项目工具箱/" + k: f for k, f in filemap(DOCS).items() if f not in omit}
        elif path == exercise:
            expected = {"双店练习/" + k: f for k, f in filemap(PACKS / "双店练习").items()}
        elif path in manuals:
            name = manuals[path]
            expected = {name + "/" + k: f for k, f in filemap(DOCS).items()
                        if k in (name + ".md", name + ".html") or k.startswith(name + ".assets/")}
        else:
            if path.parent.name == "独立包":
                members = {path.stem}
            else:
                with ZipFile(path) as z:
                    members = {PurePosixPath(k).parts[0] for k in z.namelist()}
            expected = {k: f for k, f in sources.items() if k.split("/")[0] in members}
        require(expected, f"包内没有匹配的文件　{path.name}")
        check_zip(path, expected)
    return len(packages)


if __name__ == "__main__":
    dirs = sorted(s for s in SKILLS.glob("proj-*") if s.is_dir())
    count = check_packages(dirs)
    pages = check_pages()
    print(f"核对通过　{len(dirs)} 项技能，{count} 个压缩包，{pages} 个阅读页面")
