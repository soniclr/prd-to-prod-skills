#!/usr/bin/env python3
"""Turn an authored Markdown document into a same-directory, offline reading copy."""
import argparse
import hashlib
import re
import shutil
import subprocess
import sys
from collections import Counter
from html import escape
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit
from xml.etree import ElementTree as ET

ASSETS = Path(__file__).resolve().parents[1] / "assets"


def text(element):
    return "".join(element.itertext()).strip()


def serialize(element):
    # HTML serialization in ElementTree adds an end tag to HTML5 source elements.
    return ET.tostring(element, encoding="unicode", method="html").replace("</source>", "")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def heading_attributes(markdown):
    """只把模板标题末尾的锚点和阅读选项还原成 Pandoc 属性，保留代码示例和旧稿。"""
    heading = re.compile(
        r'^(#{1,6} .+?) <a id="([A-Za-z0-9_-]+)"></a>'
        r'(?:<!--((?: (?:\.(?:quick|fold|cases)|data-(?:nav|group)="[^"<>]*"))+) -->)?[ \t]*$'
    )
    lines = markdown.splitlines(keepends=True)
    fence = None
    for i, line in enumerate(lines):
        if fence:
            if fence.fullmatch(line.rstrip()):
                fence = None
        elif marker := re.match(r"^ {0,3}(`{3,}|~{3,})", line):
            fence = re.compile(r" {0,3}%s{%d,}" % (marker[1][0], len(marker[1])))
        elif line.startswith("#"):
            lines[i] = heading.sub(r"\1 {#\2\3}", line)
    return "".join(lines)


def convert(src):
    require(shutil.which("pandoc"), "需要 Pandoc 3，请检查 PATH。")
    cmd = ["pandoc", "-f", "markdown-smart-raw_html-raw_tex", "-t", "html5",
           "--section-divs", "--wrap=none", "--syntax-highlighting=none"]
    result = subprocess.run(cmd, input=heading_attributes(src.read_text(encoding="utf-8-sig")), capture_output=True,
                            encoding="utf-8")
    require(result.returncode == 0, result.stderr)
    if result.stderr:
        print(result.stderr.strip(), file=sys.stderr)
    root = ET.fromstring("<main>" + result.stdout + "</main>")
    require(len(root) and root[0].find("h1") is not None and len(list(root.iter("h1"))) == 1,
            "正文应以唯一的一级标题开始。")
    return root


def format_figures(root, src):
    for image in root.iter("img"):
        require(image.get("alt", "").strip(), "请为图片补充图注。")
    for fig in root.iter("figure"):
        image = fig.find("img")
        if image is None:
            continue
        url = image.get("src", "")
        local = Path(unquote(urlsplit(url).path))
        fig.remove(image)
        link = ET.Element("a", href=url, target="_blank", rel="noopener", title="查看原图")
        picture = ET.SubElement(link, "picture")
        if local.suffix.lower() == ".svg" and not urlsplit(url).scheme and not local.is_absolute():
            small = local.with_name(local.stem + "-small.svg")
            if (src.parent / small).is_file():
                ET.SubElement(picture, "source", media="screen and (max-width: 720px)",
                              srcset=quote(small.as_posix(), safe="/-._"))
        picture.append(image)
        fig.insert(0, link)


def review_test_ids(tab, labels):
    # Scenario links and repeat runs can legitimately reuse a case ID.
    if not labels or not re.search(r"编号|用例|^ID$", labels[0], re.I):
        return
    if not any(re.search(r"预期|应观察|期望|期望结果", name) for name in labels):
        return
    if any(re.search(r"执行批次|实测|实际结果|复测结果", name) for name in labels):
        return
    keys = []
    for row in tab.findall("./tbody/tr"):
        if len(row):
            key = re.match(r"^(TC[-_]\d+)(?![\w-])", text(row[0]), re.I)
            if key:
                keys.append(key[1].upper())
    dup = [key for key, count in Counter(keys).items() if count > 1]
    if dup:
        print("请复核同一用例表中的重复编号　" + "、".join(dup), file=sys.stderr)


def format_tables(root):
    for tab in root.iter("table"):
        for colgroup in tab.findall("colgroup"):
            tab.remove(colgroup)
        labels = [text(th) for th in tab.findall("./thead/tr/th")]
        require(labels and all(labels), "表格需要完整的单行表头。")
        review_test_ids(tab, labels)
        tab.set("class", "cols" + str(len(labels)))
        for row in tab.findall("./tbody/tr"):
            require(len(row) == len(labels), "正文与表头列数不一致，请检查合并单元格。")
            for cell, label in zip(row, labels):
                cell.set("data-label", label)


def sections(body):
    nav, quick = [], []
    for sec in list(body.iter("section")):
        classes = sec.get("class", "").split()
        major = "level2" in classes
        if not major and "level3" not in classes:
            continue
        h = sec[0]
        key = escape(quote(sec.get("id", ""), safe="-_:."))
        name = re.sub(r"^\d+(?:\.\d+)*[.、]?\s+", "", text(h))
        label = escape(sec.get("data-nav", name))
        require(key and label, "章节缺少有效的锚点或标题。")
        if "quick" in classes:
            quick.append(f'<a href="#{key}">{label} ↓</a>')
        if major:
            if sec.get("data-group"):
                nav.append(f'<div class="group">{escape(sec.get("data-group"))}</div>')
            n = sum(line.startswith("<a ") for line in nav) + 1
            match = re.match(r"^\s*(\d+)[.、]\s*", h.text or "")
            num = f"{int(match.group(1)) if match else n:02d}"
            nav.append(f'<a href="#{key}"><span>{num}</span>{label}</a>')
            badge = ET.Element("span", {"class": "num"})
            badge.text, badge.tail = num, re.sub(r"^\s*\d+[.、]\s*", "", h.text or "")
            h.text = None
            h.insert(0, badge)
        if "cases" in classes:
            tables = sec.findall("table")
            require(len(tables) == 1, f"{name} 需在该标题下放一张场景表。")
            tab = tables[0]
            names = [text(r[0]) for r in tab.findall("./tbody/tr")]
            require(len(names) >= 2 and all(names) and len(set(names)) == len(names)
                    and len(tab.findall("./thead/tr/th")) >= 2,
                    f"{name} 应有至少两个不同的场景及对应结果。")
            tab.set("data-cases", "true")
        if not major and "fold" in classes:
            children = list(sec)
            sec.tag = "details"
            sec.set("class", "fold")
            sec[:] = []
            ET.SubElement(sec, "summary").append(h)
            ET.SubElement(sec, "div", {"class": "inside"}).extend(children[1:])
    require(nav, "至少需要一个二级章节，用于生成导航。")
    return "\n".join(nav), "".join(quick)


def render(src):
    root = convert(src)
    hints = re.findall(r"〔[^〔〕\n]{1,100}〕", text(root))
    if hints:
        print("请复核疑似未替换的模板提示　" + "、".join(hints[:3]), file=sys.stderr)
    body, title = root[0], root[0][0]
    name = escape(text(title))
    if body.get("id"):
        title.set("id", body.get("id"))
    body.remove(title)
    version = ""
    if len(body) and body[0].tag == "p" and re.match(r"^(?:[vV]\d|版本\s*\d)", text(body[0])):
        version = escape(text(body[0]))
        body.remove(body[0])
    format_tables(root)
    format_figures(root, src)
    nav, quick = sections(body)
    lead = ""
    if len(body) and body[0].tag == "p":
        lead = serialize(body[0])
        body.remove(body[0])
    content = "".join(serialize(child) for child in [*body, *root[1:]])
    template = (ASSETS / "reader.html").read_text(encoding="utf-8")
    values = {
        "title": name, "source": quote(src.name), "version": version,
        "nav": nav, "quick": quick, "heading": serialize(title), "lead": lead,
        "content": content, "css": (ASSETS / "reader.css").read_text(encoding="utf-8"),
        "js": (ASSETS / "reader.js").read_text(encoding="utf-8")
    }
    page = re.sub(r"@@(\w+)@@", lambda m: values[m[1]], template)
    return page + signature(page)


def signature(page):
    digest = hashlib.sha256(page.encode("utf-8")).hexdigest()
    return f"<!-- proj-doc-test-plan {digest} -->\n"

class Page(HTMLParser):
    def __init__(self, raw):
        super().__init__()
        self.ids, self.links = [], []
        self.feed(raw)
        self.close()

    def handle_starttag(self, tag, attrs):
        for attr, val in attrs:
            if attr == "id":
                self.ids.append(val)
            if attr in ("href", "src", "srcset"):
                self.links.append((attr, val))


def validate(page, target):
    result = Page(page)
    duplicates = [k for k, n in Counter(result.ids).items() if n > 1]
    require(not duplicates, f"存在重复锚点 {duplicates}")
    known = {target: set(result.ids)}
    for attr, url in set(result.links):
        require(url, "链接地址为空。")
        part = urlsplit(url)
        if attr == "href" and part.scheme in ("http", "https", "mailto", "tel"):
            continue
        path = unquote(part.path)
        require(not part.scheme and not part.netloc and not path.startswith(("/", "~", "\\"))
                and "\\" not in path, f"请使用相对本地路径 {url}")
        file = (target.parent / path).resolve() if path else target
        require(file == target or file.exists(), f"缺少链接目标 {url}")
        if file.suffix.lower() == ".svg" and file not in known:
            svg = ET.parse(file).getroot()
            require(svg.tag.split("}")[-1] == "svg", f"无效 SVG {file.name}")
            known[file] = {node.get("id") for node in svg.iter() if node.get("id")}
        if part.fragment and file.suffix.lower() in (".html", ".htm", ".svg"):
            if file not in known:
                known[file] = set(Page(file.read_text(encoding="utf-8")).ids)
            require(unquote(part.fragment) in known[file], f"找不到锚点 {url}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Markdown 正文源")
    parser.add_argument("--check", action="store_true", help="只读检查同版和资源")
    args = parser.parse_args()
    src = args.source.resolve()
    require(src.suffix.lower() in (".md", ".markdown"), "请输入 Markdown 文件。")
    target = src.with_suffix(".html")
    require(not target.is_symlink(), "输出路径为符号链接，请另选目录。")
    page = render(src)
    validate(page, target)
    previous = target.read_text(encoding="utf-8") if target.is_file() else None
    # 早期阅读稿使用旧标记。仅在原正文摘要完整匹配时认可。
    if previous is not None:
        marker = "<!-- visual-test-plan "
        old_body, _, old_tail = previous.rpartition(marker)
        if old_body and old_tail == hashlib.sha256(old_body.encode("utf-8")).hexdigest() + " -->\n":
            previous = old_body + signature(old_body)
    if args.check:
        require(previous == page, f"阅读稿缺失或不同步，请检查 {target.name}")
        print(f"同版与资源检查通过　{target}")
    elif previous == page:
        print(f"阅读稿已是最新　{target}")
    else:
        if previous is not None:
            body, _, tail = previous.rpartition("<!-- proj-doc-test-plan ")
            require(body and signature(body) == "<!-- proj-doc-test-plan " + tail,
                    "已有其他模板或人工改动的 HTML。保留原稿，在新目录生成预览并核对差异。")
        target.write_text(page, encoding="utf-8")
        print(f"已生成　{target}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, ET.ParseError) as exc:
        sys.exit(f"未完成　{exc}")
