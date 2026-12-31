"""从技能与文档原件同步公开样稿，重建可独立使用的 ZIP。用 --check 只读验证。"""
import argparse
from io import BytesIO
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.parse import quote, unquote
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import re

if __package__:
    from .install import skill_dirs, skill_group
else:
    from install import skill_dirs, skill_group

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
DOCUMENTS = DOCS / "公开发布"
PACKS = DOCS / "开发技能公开版"
MIT = ("LICENSE",)
MIXED = MIT + ("LICENSE-CC-BY-4.0.txt", "ATTRIBUTION.md")
BOOKS = ("AI项目实战手册", "传统软件项目实战手册")
GALLERY = {
    "analysis": "需求分析", "feature-prd": "图文 PRD 协作", "handover": "交付与移交",
    "intake": "原始需求整理", "management": "项目管理", "system-design": "系统级图文技术方案",
    "system-prd": "系统级图文 PRD", "tech-design": "图文技术方案", "test-plan": "测试方案",
}


def require(ok, message):
    if not ok:
        raise SystemExit(f"检查失败　{message}")


def files(folder):
    result = {}
    for path in folder.rglob("*"):
        rel = path.relative_to(folder)
        if any(s.startswith((".", "trial-")) or s == "__pycache__" for s in rel.parts):
            continue
        require(not path.is_symlink(), f"不能发布符号链接　{path}")
        if path.is_file() and path.suffix not in (".pyc", ".pyo") and path.name != "Thumbs.db":
            result[rel.as_posix()] = path
    return result


def write_if_changed(dest, data):
    require(not dest.is_symlink(), f"目标为链接　{dest}")
    if dest.is_file() and dest.read_bytes() == data:
        return
    dest.parent.mkdir(exist_ok=True, parents=True)
    with NamedTemporaryFile(dir=dest.parent, delete=False) as f:
        f.write(data)
    tmp = Path(f.name)
    try:
        tmp.chmod(0o644)
        tmp.replace(dest)
    finally:
        tmp.unlink(missing_ok=True)


def skill_trees(build):
    trees = {}
    for skill in skill_dirs():
        require(skill.is_dir() and not skill.is_symlink(), skill)
        name = skill.name
        skill_group(name)
        text = (skill / "SKILL.md").read_text(encoding="utf-8")
        match = re.search(r"^name: +(.+)$", text, flags=re.M)
        require(match and match[1].strip() == name, f"技能名与目录不同　{name}")
        teaching = any((skill / file).exists() for file in
                       ("assets/example", "assets/example.md", "references/好PRD怎么写.md"))
        for item in MIXED if teaching else MIT:
            dest = skill / item
            data = (ROOT / item).read_bytes()
            if build:
                write_if_changed(dest, data)
            require(dest.is_file() and dest.read_bytes() == data, f"许可文件缺失或不一致　{dest}")
        trees[name] = files(skill)
    return trees


def check_gallery(trees, build):
    """公开样稿与安装后的示例和模板共用同一份来源。"""
    folder = DOCUMENTS / "样稿"
    actual = files(folder)
    expected = {}
    for slug, title in GALLERY.items():
        tree = trees["proj-doc-" + slug]
        templates = {"template.md": "模板.md"}
        if slug in ("feature-prd", "system-prd"):
            templates["review.md"] = "评审模板.md"
        if slug == "system-prd":
            templates["module.md"] = "分册模板.md"
        if slug == "system-design":
            templates.update({"module.md": "模块模板.md", "adr.md": "决策模板.md"})
        for source, name in templates.items():
            expected[f"{title}/{name}"] = tree["assets/" + source]
        for name, source in tree.items():
            if name.startswith("assets/example/"):
                expected[title + "/" + name.removeprefix("assets/example/")] = source
    extra = actual.keys() - expected.keys()
    require(not extra, f"请核对样稿目录里的额外文件　{sorted(extra)}")
    for name, source in expected.items():
        path = folder / name
        data = source.read_bytes()
        if build:
            write_if_changed(path, data)
        require(path.is_file() and path.read_bytes() == data, f"公开样稿与技能原件不同　{name}")


def prefixed(prefix, tree):
    return {f"{prefix}/{key}": value for key, value in tree.items()}


def notices(mixed):
    return {name: ROOT / name for name in (MIXED if mixed else MIT)}


def skill_packages(trees):
    for name, tree in trees.items():
        base = DOCUMENTS if name.startswith("proj-doc-") else PACKS
        yield base / "独立包" / f"{name}.zip", prefixed(name, tree)

    def group(*keys):
        return {name for name in trees if skill_group(name) in keys}

    docs = group("doc")
    # 保留旧版子集的原成员，以当前原件和许可重建。
    bundles = {
        DOCUMENTS / "七个独立技能.zip": docs - {"proj-doc-system-design", "proj-doc-system-prd"},
        DOCUMENTS / "八个独立技能.zip": docs - {"proj-doc-system-design"},
        DOCUMENTS / "九个独立技能.zip": docs,
        PACKS / "三个开发技能.zip": {"proj-dev-feature", "proj-dev-fix", "proj-test-release"},
        PACKS / "完整项目27项.zip": group("doc", "dev", "test", "sdd"),
        PACKS / "完整项目39项.zip": group("doc", "dev", "test", "sdd", "ai", "release", "ops"),
        PACKS / "完整项目40项.zip": set(trees),
        PACKS / "日常研发13项.zip": group("dev", "test"),
        PACKS / "研发技能18项.zip": group("dev", "test", "sdd"),
        PACKS / "规格驱动5项.zip": group("sdd"),
        PACKS / "AI评测4项.zip": group("ai"),
        PACKS / "生产发布3项.zip": group("release"),
        PACKS / "持续运营5项.zip": group("ops"),
        PACKS / "评测发布运营12项.zip": group("ai", "release", "ops"),
    }
    for path, names in bundles.items():
        count = re.search(r"(\d+)项", path.stem)
        if count:
            require(len(names) == int(count[1]), f"技能数量与包名不符　{path.name}")
        expected = notices(any("ATTRIBUTION.md" in trees[name] for name in names))
        for name in names:
            expected.update(prefixed(name, trees[name]))
        yield path, expected


def archives(trees):
    # 先写内层包，最后才读取磁盘上的新包来生成离线工具箱。
    yield from skill_packages(trees)
    license_files = {**notices(True), "ATTRIBUTION.html": ROOT / "ATTRIBUTION.html"}
    exercise = {**files(PACKS / "双店练习"), **license_files}
    yield PACKS / "双店调拨练习.zip", prefixed("双店练习", exercise)

    omit = {DOCUMENTS / "七个独立技能.zip", DOCUMENTS / "八个独立技能.zip",
            PACKS / "三个开发技能.zip", PACKS / "完整项目27项.zip", PACKS / "完整项目39项.zip"}
    for name in BOOKS:
        path = DOCS / f"{name}与练习.zip"
        # 总览提供两本手册的单独下载入口，离线工具箱也保留这两个 ZIP。
        book = {name + ext: DOCS / (name + ext) for ext in (".md", ".html")}
        assets = name + ".assets"
        book.update(prefixed(assets, files(DOCS / assets)))
        yield path, prefixed(name, {**book, **license_files})

    offline = PACKS / "离线使用包.zip"
    omit.add(offline)
    public = {k: f for k, f in files(DOCS).items() if f not in omit}
    yield offline, prefixed("项目工具箱", {**public, **license_files})


def member_bytes(archive, source):
    data = source.read_bytes()
    # 独立练习包不含上级指南。只在这个包里将跨目录导航指向对应版本的线上原文。
    if archive != PACKS / "双店调拨练习.zip" or source.stem != "练习手册":
        return data
    tag = "v" + (ROOT / "VERSION").read_text().strip()

    def guide(match):
        target = (source.parent / unquote(match[1])).resolve().with_suffix(".md")
        require(target.is_relative_to(DOCS) and target.is_file(), target)
        return f"https://github.com/soniclr/prd-to-prod-skills/blob/{tag}/" + quote(target.relative_to(ROOT).as_posix())

    return re.sub(r'(?<=["(])((?:\.\./)+[^")]+\.(?:md|html))(?=[")])', guide,
                  data.decode("utf-8")).encode("utf-8")


def archive_bytes(contents):
    buffer = BytesIO()
    with ZipFile(buffer, "w") as archive:
        for name, data in sorted(contents.items()):
            info = ZipInfo(name)  # 固定时间、排序与属性，不写入本机元数据。
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, data, compress_type=ZIP_DEFLATED)
    return buffer.getvalue()


def package(build=False):
    trees = skill_trees(build)
    check_gallery(trees, build)
    packages = set()
    for path, expected in archives(trees):
        require(path not in packages and expected, path)
        packages.add(path)
        if build:
            write_if_changed(path, archive_bytes({key: member_bytes(path, src) for key, src in expected.items()}))
        require(path.is_file() and not path.is_symlink(), f"压缩包缺失或为链接　{path}")
        with ZipFile(path) as archive:
            names = archive.namelist()
            diff = set(names) ^ expected.keys()
            require(len(names) == len(expected) and not diff, f"{path.name} 清单差异 {sorted(diff)[:5]}")
            for key, src in expected.items():
                require(archive.read(key) == member_bytes(path, src), f"{path.name} 与原件不同　{key}")
    require(set(DOCS.rglob("*.zip")) == packages, "文档目录有未纳入发布清单的压缩包")
    return len(trees), len(packages)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    skills, total = package(build=not parser.parse_args().check)
    print(f"许可及压缩包核对通过　{skills} 项技能，{total} 个压缩包")
