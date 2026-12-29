"""生成 GitHub Release 的三个离线包与 SHA-256 清单，输出到 dist/v版本号/。"""
import hashlib
import re
from urllib.parse import quote

from check import check_archives
from package import DOCS, ROOT, MIXED, archive_bytes, package, prefixed, require, skill_trees, write_if_changed

REPO = "https://github.com/soniclr/prd-to-prod-skills"


def reading_copy(path, tag):
    # 安装包不带完整的仓库首页和总览。仅将这两类链接定位到同版本源码。
    def link(m):
        target = quote(m[1]) + ".md"
        return f"{REPO}/blob/{tag}/{target}"

    text = path.read_text(encoding="utf-8")
    return re.sub(r'(?<=["(])(README(?:\.en)?|docs/项目技能总览)\.(?:html|md)(?=[")])',
                  link, text).encode("utf-8")


def build():
    version = (ROOT / "VERSION").read_text().strip()
    require(re.fullmatch(r"\d+\.\d+\.\d+", version), "VERSION 应为主版本.次版本.修订号")
    tag = "v" + version
    dest = ROOT / "dist" / tag
    count, _ = package()
    kit = f"prd-to-prod-skills-{tag}"
    contents = {name: (ROOT / name).read_bytes()
                for name in (*MIXED, "ATTRIBUTION.html", "VERSION", "scripts/install.py")}
    for page in ("INSTALL", "INSTALL.en", "CHANGELOG", "CHANGELOG.en"):
        for ext in (".md", ".html"):
            name = page + ext
            contents[name] = reading_copy(ROOT / name, tag)
    for name, tree in skill_trees(False).items():
        contents.update(prefixed(f"skills/{name}", {key: src.read_bytes() for key, src in tree.items()}))
    assets = {kit + ".zip": archive_bytes(prefixed(kit, contents))}
    for name, book in (("ai", "AI项目实战手册"), ("software", "传统软件项目实战手册")):
        assets[f"{name}-handbook-zh-CN-{tag}.zip"] = (DOCS / f"{book}与练习.zip").read_bytes()
    sums = "".join(f"{hashlib.sha256(data).hexdigest()}  {name}\n" for name, data in sorted(assets.items()))
    assets["SHA256SUMS.txt"] = sums.encode("ascii")
    for name, data in assets.items():
        write_if_changed(dest / name, data)
    check_archives(dest)
    print(f"{count} 项技能，{len(assets)} 个发布附件　{dest}")


if __name__ == "__main__":
    build()
