#!/usr/bin/env python3
"""将一份 Markdown 需求稿或整套总纲与分册生成同目录的离线 HTML 阅读稿。"""
import argparse
import hashlib
import re
import shutil
import subprocess
import sys
from collections import Counter
from html import escape
from html.parser import HTMLParser
from os.path import relpath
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
    require(len(root) and root[0].find("h1") is not None and text(root[0][0])
            and len(list(root.iter("h1"))) == 1, f"{src.name} 正文应以唯一的非空一级标题开始。")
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


def format_tables(root):
    for tab in root.iter("table"):
        for colgroup in tab.findall("colgroup"):
            tab.remove(colgroup)
        labels = [text(th) for th in tab.findall("./thead/tr/th")]
        require(labels and all(labels), "表格需要完整的单行表头。")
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


def check_source_tables(src):
    """Pandoc silently truncates extra pipe cells. Check raw AC tables first."""
    active, fence = False, None
    for n, line in enumerate(src.read_text(encoding="utf-8-sig").splitlines(), 1):
        line = line.strip()
        if fence:
            if re.fullmatch(re.escape(fence[0]) + "{%d,}" % len(fence), line):
                fence = None
            continue
        block = re.match(r"(\x60{3,}|~{3,})", line)
        if block:
            fence, active = block[1], False
            continue
        if not line or "|" not in line:
            active = False
            continue
        if re.match(r"^\|?\s*验收编号\s*\|", line):
            active = True
        if not active:
            continue
        # Pandoc recognizes literal pipes inside matched code spans or after a backslash.
        clean = re.sub(r"\\.|(?<!\x60)(\x60+)(?!\x60).*?(?<!\x60)\1(?!\x60)", "x", line)
        cells = re.sub(r"^\||\|$", "", clean).split("|")
        require(len(cells) == 5, f"{src.name} 第 {n} 行验收表应有 5 列，实际 {len(cells)} 列。正文竖线请写成 \\|。")


def reader_path(src, dest):
    if src == dest:
        return ""
    return quote(Path(relpath(dest.with_suffix(".html"), src.parent)).as_posix())


def book_links(src, titles):
    overview = next(iter(titles))
    if src != overview:
        return f'<a href="{reader_path(src, overview)}">返回总纲</a>'
    return "".join(f'<a href="{reader_path(src, dest)}">{escape(title)}</a>'
                   for dest, title in titles.items() if dest != src)


def trace_links(element, src, keys, locations):
    for i, key in enumerate(keys):
        href = reader_path(src, locations[key]) + "#" + key.lower()
        a = ET.SubElement(element, "a", href=href)
        a.text = key
        if i < len(keys) - 1:
            a.tail = "、"


def acceptance_rows(root, src):
    headers = ["验收编号", "关联需求", "前置条件", "操作", "预期结果"]
    for table in root.iter("table"):
        labels = [text(th) for th in table.findall("./thead/tr/th")]
        if not labels or labels[0] != headers[0]:
            continue
        require(labels == headers, f"{src.name} 验收表头应为 " + " | ".join(headers))
        table.set("data-trace", "true")
        for row in table.findall("./tbody/tr"):
            values = [text(cell) for cell in row]
            require(len(values) == 5 and all(values), f"{src.name} 验收表存在空值或列数错误　{values}")
            ac = values[0]
            require(re.fullmatch(r"AC-\d{3,}", ac), f"{src.name} 验收编号不符合格式　{ac}")
            keys = re.split(r"\s*[、，,]\s*", values[1])
            require(len(keys) == len(set(keys)), f"{ac} 重复关联了同一需求。")
            yield row, ac, keys


def trace_requirements(roots):
    # Index every requirement before resolving any AC, including those in the overview.
    features, feature_sources, test_sources = {}, {}, {}
    for src, root in roots.items():
        require(not re.search(r"〔[^〕]*〕", text(root)), f"{src.name} 请替换模板中的〔填写提示〕。")
        for section in root.iter("section"):
            heading = text(section[0])
            if not re.match(r"(?i)^fr[-－\s\d]", heading):
                continue
            match = re.match(r"^(FR-\d{3,})\s+\S", heading)
            require(section[0].tag in ("h3", "h4") and match,
                    f"{src.name} 请使用三级或四级需求标题和编号　{heading}")
            key = match[1]
            require(key not in features, f"{src.name} 需求编号重复　{key}")
            require(section.get("id") == key.lower(), f"{key} 的标题锚点应为 #{key.lower()}")
            features[key] = section
            feature_sources[key] = src
    require(features, "未找到 FR 需求标题。")

    coverage = {key: [] for key in features}
    for src, root in roots.items():
        for row, ac, keys in acceptance_rows(root, src):
            require(ac not in test_sources, f"{src.name} 验收编号重复　{ac}")
            test_sources[ac] = src
            for key in keys:
                require(key in features, f"{ac} 关联了未知需求　{key}")
                coverage[key].append(ac)
            row.set("id", ac.lower())
            row[1].clear()
            trace_links(row[1], src, keys, feature_sources)
    require(test_sources, "未找到符合格式的验收表和用例。")
    missing = [key for key, cases in coverage.items() if not cases]
    require(not missing, "缺少验收用例　" + "、".join(missing))
    for key, section in features.items():
        p = ET.SubElement(section, "p", {"class": "trace"})
        p.text = "关联验收　"
        trace_links(p, feature_sources[key], coverage[key], test_sources)
    return len(features), len(test_sources)


def render(src, root, titles):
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
        "nav": nav, "quick": book_links(src, titles) + quick, "heading": serialize(title), "lead": lead,
        "content": content, "css": (ASSETS / "reader.css").read_text(encoding="utf-8"),
        "js": (ASSETS / "reader.js").read_text(encoding="utf-8")
    }
    page = re.sub(r"@@(\w+)@@", lambda m: values[m[1]], template)
    return page + signature(page)


def signature(page):
    digest = hashlib.sha256(page.encode("utf-8")).hexdigest()
    return f"<!-- proj-doc-system-prd {digest} -->\n"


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


def validate_links(target, links, known):
    for attr, url in dict.fromkeys(links):
        require(url, "链接地址为空。")
        part = urlsplit(url)
        if attr == "href" and part.scheme in ("http", "https", "mailto", "tel"):
            continue
        path = unquote(part.path)
        require(not part.scheme and not part.netloc and not path.startswith(("/", "~", "\\"))
                and "\\" not in path, f"请使用相对本地路径 {url}")
        file = (target.parent / path).resolve() if path else target
        require(file in known or file.exists(), f"{target.name} 缺少链接目标 {url}")
        if file.suffix.lower() == ".svg" and file not in known:
            svg = ET.parse(file).getroot()
            require(svg.tag.split("}")[-1] == "svg", f"无效 SVG {file.name}")
            known[file] = {node.get("id") for node in svg.iter() if node.get("id")}
        if part.fragment and file.suffix.lower() in (".html", ".htm", ".svg"):
            if file not in known:
                known[file] = set(Page(file.read_text(encoding="utf-8")).ids)
            require(unquote(part.fragment) in known[file], f"{target.name} 找不到锚点 {url}")


def validate(pages):
    # In-scope links must resolve against this render, even when older HTML exists.
    known, links = {}, {}
    for target, page in pages.items():
        parsed = Page(page)
        duplicates = [k for k, n in Counter(parsed.ids).items() if n > 1]
        require(not duplicates, f"{target.name} 存在重复锚点 {duplicates}")
        known[target] = set(parsed.ids)
        links[target] = parsed.links
    for target, urls in links.items():
        validate_links(target, urls, known)


def preflight(pages, check):
    """Check all outputs before writing the first one."""
    changed = set()
    for target, page in pages.items():
        previous = target.read_bytes().decode("utf-8") if target.is_file() else None
        # 早期阅读稿使用旧标记。仅在原正文摘要完整匹配时认可。
        if previous is not None:
            marker = "<!-- visual-system-prd "
            old_body, _, old_tail = previous.rpartition(marker)
            if old_body and old_tail == hashlib.sha256(old_body.encode("utf-8")).hexdigest() + " -->\n":
                previous = old_body + signature(old_body)
        if previous == page:
            continue
        require(not check, f"阅读稿缺失或不同步，请检查 {target.name}")
        if previous is not None:
            body, _, tail = previous.rpartition("<!-- proj-doc-system-prd ")
            require(body and signature(body) == "<!-- proj-doc-system-prd " + tail,
                    f"{target.name} 已有其他模板或人工改动的 HTML。保留原稿，在新目录生成预览并核对差异。")
        changed.add(target)
    return changed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, nargs="+", help="单篇 Markdown，或依次传入总纲和所有分册")
    parser.add_argument("--check", action="store_true", help="只读检查同版和资源")
    parser.add_argument("--trace", action="store_true", help="校验需求与验收编号，生成双向链接")
    args = parser.parse_args()
    sources = [path.resolve() for path in args.source]
    targets = [src.with_suffix(".html") for src in sources]
    require(len(set(targets)) == len(sources), "正文源重复或多份正文指向同一 HTML。")
    for target in targets:
        require(not target.is_symlink(), f"输出路径为符号链接，请另选目录　{target}")
        require(not target.exists() or target.is_file(), f"输出路径不是普通文件　{target}")
    roots = {}
    for src in sources:
        require(src.suffix.lower() in (".md", ".markdown"), f"请输入 Markdown 文件　{src}")
        if args.trace:
            check_source_tables(src)
        roots[src] = convert(src)
    if args.trace:
        features, tests = trace_requirements(roots)
    titles = {src: text(root[0][0]) for src, root in roots.items()}
    pages = {target: render(src, roots[src], titles) for src, target in zip(sources, targets)}
    validate(pages)
    changed = preflight(pages, args.check)
    if args.trace:
        print(f"追溯检查通过　{features} 项需求，{tests} 条验收用例")
    for target, page in pages.items():
        if args.check:
            print(f"同版与资源检查通过　{target}")
        elif target not in changed:
            print(f"阅读稿已是最新　{target}")
        else:
            target.write_bytes(page.encode("utf-8"))
            print(f"已生成　{target}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, ET.ParseError) as exc:
        sys.exit(f"未完成　{exc}")
