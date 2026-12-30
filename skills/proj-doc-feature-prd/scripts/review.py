#!/usr/bin/env python3
"""将单篇 Markdown PRD 转为可单文件传阅的标准稿、交互稿或两者。"""
import argparse
from collections import Counter
from copy import deepcopy
from html import escape
from pathlib import Path
import re
import sys
from urllib.parse import unquote
from xml.etree import ElementTree as ET

import render as base
from render import ASSETS, require, serialize, text

SYSTEM = False
SCOPE = "系统" if SYSTEM else "功能"
MODES = {"standard": "标准评审版", "interactive": "交互评审版"}
FIELDS = ("用户原话", "场景示例", "原来", "现在", "本次请决定")
HEADERS = {
    "scene": "场景 角色 起点 操作 结果状态 用户看到 不得发生 关联验收",
    "process": "步骤 角色 动作 结果",
    "field": "场景名 原型字段 操作前 操作后",
    "path": "当前场景 接着演示 衔接条件",
    "decision": "待决事项 建议与理由 决策角色 影响范围 确认后验证",
    "roi": "月业务量 单笔节省分钟 每小时成本 兑现比例 一次投入 每月维护",
}
# 改变阅读顺序，不重写需求。没有对应内容的章节不显示。
PATH = (
    ("为什么要改", ("goals",)),
    ("走一遍业务", ("flow", "interaction")),
    ("谁能做什么", ("users", "scope", "requirements")),
    ("边界与例外", ("rules", "quality")),
    ("投入与收益", ("value",)),
    ("验收与决定", ("acceptance", "review")),
)


def safe_input(root):
    """仅保留内文与文内链接，丢弃扩展语法生成的任意属性。"""
    allowed = set(("section h1 h2 h3 h4 h5 h6 div span br p strong em a ul ol li "
                   "table thead tbody tr th td colgroup col caption dl dt dd "
                   "code pre blockquote sup sub hr del s u").split())
    for el in root.iter():
        if el is root:
            continue
        require(el.tag in allowed, f"独立评审稿不支持 {el.tag}。请改为文字或表格，图文旧稿可用原生成器。")
        attrs = {}
        if el.tag == "section":
            for key in ("id", "data-nav"):
                if el.get(key):
                    attrs[key] = el.get(key)
        if el.tag == "a":
            url = el.get("href", "")
            require(url.startswith("#") and len(url) > 1, "独立评审稿只支持指向本文的锚点。")
            attrs["href"] = url
        el.attrib.clear()
        el.attrib.update(attrs)


def raw_tables(src):
    # Pandoc 对多余的单元格会静默截断，结构化表必须先查原文。
    width = None
    for n, line in enumerate(src.read_text(encoding="utf-8-sig").splitlines(), 1):
        s = line.strip()
        if not s or "|" not in s:
            width = None
            continue
        cells = re.sub(r"^\||\|$", "", s.replace(r"\|", "")).split("|")
        if not width:
            for labels in HEADERS.values():
                if [c.strip() for c in cells] == labels.split():
                    width = len(cells)
        if width:
            require(len(cells) == width, f"第 {n} 行应有 {width} 列。正文竖线请转义。")


def extract(src):
    base.check_source_tables(src)
    raw_tables(src)
    root = base.convert(src)
    safe_input(root)
    require(len(root) == 1, "请从唯一的一级标题开始。")
    base.trace_requirements({src: root} if SYSTEM else root)
    base.format_tables(root)
    doc = root[0]
    title = text(doc[0])
    require(title, "请填写文档标题。")
    doc.remove(doc[0])

    version = ""
    if len(doc) and doc[0].tag == "p" and re.match(r"^(?:[vV]\d|版本\s*\d)", text(doc[0])):
        version = text(doc[0])
        doc.remove(doc[0])
    intro, fields, chapters = [], {}, []
    for node in doc:
        if node.tag == "section":
            require(node[0].tag == "h2", "正文主章请使用二级标题。")
            chapters.append(node)
            continue
        first = node.find("strong") if node.tag == "p" else None
        key = text(first) if first is not None else ""
        if key in FIELDS and list(node)[0] is first and not (node.text or "").strip():
            require(key not in fields, f"开头字段重复　{key}")
            fields[key] = (escape(first.tail or "") + "".join(serialize(child) for child in list(node)[1:])).strip()
            require(fields[key], f"请补充开头字段或删除此行　{key}")
        else:
            intro.append(serialize(node))
    require(chapters, "请至少提供一个二级章节。")
    require(not ({"用户原话","场景示例"} <= fields.keys()), "引语请在用户原话和场景示例中选一个。")
    data = {name: [] for name in HEADERS}
    acs = {}
    for t in doc.iter("table"):
        header = [text(c) for c in t.findall("./thead/tr/th")]
        rows = t.findall("./tbody/tr")
        if t.get("data-trace"):
            for r in rows:
                acs[text(r[0])] = ([text(a) for a in r[1].findall("a")], text(r[-1]))
        for kind, spec in HEADERS.items():
            if header != spec.split():
                # 同一近似表头很可能是误拼或漏列，不要默默取消交互。
                if header[0] == spec.split()[0] and len(set(header) & set(spec.split())) >= 3:
                    raise ValueError("请核对评审表头　" + spec)
                continue
            require(not data[kind] and rows, f"请保留一张非空表　{spec}")
            for row in rows:
                values = [text(c) for c in row]
                require(all(values), f"评审表不能留空　{values[0]}")
                data[kind].append(values)
            t.set("data-kind", kind)
    seen = set()
    for row in data["scene"]:
        name, ac = row[0], row[-1]
        require(name not in seen, f"场景重名　{name}")
        require(ac in acs, f"场景「{name}」应关联一个已有验收编号　{ac}")
        seen.add(name)
    pairs = set()
    for current, following, _ in data["path"]:
        require(current in seen and following in seen, f"场景跳转缺少起点或终点　{current} → {following}")
        require(current != following and (current, following) not in pairs,
                f"重复或无效的场景跳转　{current} → {following}")
        pairs.add((current, following))
    field_names = set()
    for name, label, _, _ in data["field"]:
        require(name in seen, f"原型字段「{label}」找不到场景　{name}")
        require((name, label) not in field_names, f"同一场景原型字段重复　{name} {label}")
        field_names.add((name, label))
    if data["roi"]:
        rows = data["roi"]
        require(len(rows) == 1 and all(re.fullmatch(r"\d{1,10}(?:\.\d{1,4})?", x) for x in rows[0]),
                "试算参数只填一行非负数字，金额和比例不要带单位。")
        volume, minutes, cost, ratio, setup, upkeep = map(float, rows[0])
        require(0 <= ratio <= 100, "兑现比例必须在 0–100 之间。")
    return title, version, "".join(intro), fields, chapters, data, acs


def inject(parent, markup, index=None):
    item = ET.fromstring(markup)
    parent.insert(len(parent) if index is None else index, item)
    return item


def ref(key, name=None):
    return f'<a href="#{escape(key.lower())}">{escape(name or key)}</a>'


def demo(rows, acs, fields, paths=(), *, titles=None):
    """每个场景只由一行 Markdown 生成，局部原型与主工作台共用。"""
    compact = titles is None
    tools = "".join(f'<button type="button" aria-pressed="{str(i == 0).lower()}">{escape(r[0])}</button>'
                    for i, r in enumerate(rows))
    scenes = []
    lookup = {r[0]: i for i, r in enumerate(rows)}
    for i, row in enumerate(rows):
        name, role, before, action, state, after, forbidden, ac = map(escape, row)
        refs = "" if compact else " ".join(ref(key, f"{titles[key]} · {key}") for key in acs[ac][0])
        status = "".join(
            f'<div><dt>{escape(k)}</dt><dd><span>{escape(a)}</span><strong hidden="hidden">{escape(b)}</strong></dd></div>'
            for scene, k, a, b in fields if scene == row[0])
        status = f'<dl class="record">{status}</dl>' if status else ""
        test = "" if compact else (
            f'<div class="expect"><b>验收时核对</b><p>{escape(acs[ac][1])}</p></div>')

        choices = "".join(
            f'<button type="button" data-next="{lookup[dest]}">{escape(why)} → {escape(dest)}</button>'
            for start, dest, why in paths if start == row[0])
        if choices:
            choices = f'<div class="choices" hidden="hidden"><b>下一步</b>{choices}</div>'
        # 静态内容保留在 HTML，脚本只操作本地节点，不向外发请求。
        scenes.append(f'''<div class="shot" {'' if not i else 'hidden="hidden"'}>
          <div class="screen">
            <div class="screenbar"><span class="avatar"></span><b>{role}</b><small>本地模拟</small></div>
            <div class="scene-name">{name}</div>
            <div class="screenbody">
              <div class="context">{before}</div>{status}
              <div class="feedback" hidden="hidden"><strong>{state}</strong><p>{after}</p></div>
              <div class="actions"><button type="button" class="do">{action}</button>
              <button type="button" class="reset">↺ 重置</button></div>
            </div>
          </div>
          <div class="guard">{test}<strong>不应发生</strong><p>{forbidden}</p>
            <div class="refs">{ref(ac, "查看验收 · " + ac)} {refs}</div>{choices}
          </div>
        </div>''')
    switch = f'<div class="switch" role="group" aria-label="切换演示场景">{tools}</div>' if len(rows) > 1 else ""
    roles = list(dict.fromkeys(r[1] for r in rows))
    choose = ""
    if not compact and len(roles) > 1:
        options = "".join(f"<option>{escape(x)}</option>" for x in roles)
        choose = f'<label>视角 <select aria-label="按角色筛选"><option value="">全部角色</option>{options}</select></label>'
    label = "操作演示" if compact else "场景工作台"
    identity = "" if compact else ' id="play"'
    return f'''<div class="sim {'mini' if compact else 'lab'}"{identity}>
      <div class="simtop"><b>{label}</b>{choose}</div>
      {switch}<div class="live" aria-live="polite">{"".join(scenes)}</div>
    </div>'''


def calculator(row):
    units = ("笔 / 月", "分钟", "元 / 时", "%", "元", "元 / 月")
    labels = ("月业务量", "单笔节省", "每小时成本", "兑现比例", "一次投入", "每月维护")
    inputs = "".join(
        f'<label>{label}<span><input type="number" min="0" max="{100 if i==3 else 9999999999}" '
        f'step="any" required="required" value="{x}" aria-label="{label}"/><small>{units[i]}</small></span></label>'
        for i, (label, x) in enumerate(zip(labels, row)))
    return f'''<div class="calculator" id="estimate">
      <div class="simtop"><b>首年投入与收益</b><small>按假设试算 · 非实测</small></div>
      <div class="parameters">{inputs}</div>
      <div class="calc-actions"><button type="button" data-scale="0.5">业务量减半</button>
        <button type="button" data-scale="2">业务量翻倍</button><button type="button" data-scale="1">恢复初值</button></div>
      <div class="figures" aria-live="polite">{"".join(f"<div>{key}<output>待计算</output></div>" for key in ("可兑现收益", "总成本", "净收益", "投资回报率"))}</div>
      <details><summary>查看计算口径</summary>
      <p>可兑现收益 = 月业务量 × 单笔节省分钟 ÷ 60 × 每小时成本 × 12 × 兑现比例。总成本 = 一次投入 + 每月维护 × 12。净收益除以总成本得到投资回报率。节省时间不等于实际回款。</p></details>
    </div>'''


def widget_tables(doc, data, acs, titles):
    for parent in list(doc.iter("section")):
        for t in list(parent.findall("table")):
            kind = t.get("data-kind")
            i = list(parent).index(t)
            if kind == "path":
                parent.remove(t)
                fold = inject(parent, '<details class="fallback"><summary>查看演示路径与分支</summary></details>', i)
                fold.append(t)
            elif kind == "field":
                # 原型字段已嵌入工作台与对应的需求，保留一份可检索的完整明细。
                parent.remove(t)
                details = inject(parent, '<details class="fallback"><summary>核对操作前后的字段变化</summary></details>', i)
                details.append(t)
            elif kind == "decision":
                t.set("id", "pending")
            elif kind == "scene":
                inject(parent, demo(data[kind], acs, data["field"], data["path"], titles=titles), i)
                parent.remove(t)
                details = inject(parent, '<details class="fallback"><summary>对照全部场景与预期结果</summary></details>', i + 1)
                for row in t.findall("./tbody/tr"):
                    link = text(row[-1])
                    row[-1].text = ""
                    inject(row[-1], ref(link))
                details.append(t)
            elif kind == "process":
                flow = "".join(f'<li><small>{escape(step)} · {escape(role)}</small><b>{escape(action)}</b><span>{escape(result)}</span></li>'
                               for step, role, action, result in data[kind])
                inject(parent, f'<div class="process"><div class="simtop"><b>业务路径</b><button type="button" class="zoom">放大查看 ↗</button></div><ol>{flow}</ol></div>', i)
                parent.remove(t)
            elif kind == "roi":
                inject(parent, calculator(data["roi"][0]), i)
                parent.remove(t)
            elif t.get("data-trace"):
                for row in t.findall("./tbody/tr"):
                    code = text(row[0])
                    row.set("data-topics", " ".join(titles[key] for key in acs[code][0]))
                    back = [f'<a href="#play" data-replay="{j}">{escape(r[0])} ↗</a>'
                            for j, r in enumerate(data["scene"]) if r[-1] == code]
                    if back:
                        row[0].clear()
                        row[0].set("data-label", "验收编号")
                        inject(row[0], f'<span class="replays">{code}{"".join(back)}</span>')
                inject(parent, '<div class="search"><label>查验收 <input type="search" placeholder="输入场景、需求或验收编号"/></label><output aria-live="polite"></output></div>', i)


def make_spec(sec, data, acs, light):
    title = text(sec[0])
    code, title = title.split(maxsplit=1)
    coverage = [ac for ac, (keys, _) in acs.items() if code in keys]
    rows = [r for r in data["scene"] if r[-1] in coverage]
    content = list(sec)[1:]
    sec[:] = []
    sec.set("class", "spec")
    sec.tag = "details" if light else "article"
    header = "summary" if light else "h4" if SYSTEM and sec.get("data-depth") == "h4" else "h3"
    inject(sec, f'<{header}><span>{escape(title)}</span> <small>{code}</small></{header}>')
    layout = ET.SubElement(sec, "div", {"class": "pair" if rows else "plain"})
    if rows:
        inject(layout, demo(rows, acs, data["field"]))
    desc = ET.SubElement(layout, "div", {"class": "desc"})
    for item in content:
        if item.get("class") != "trace":
            desc.append(item)
    proofs = "".join(f"<li>{ref(ac)}<span>{escape(acs[ac][1])}</span></li>" for ac in coverage)
    inject(sec, f'<div class="proof"><b>怎么验收</b><ul>{proofs}</ul></div>')


def chapter(el):
    heading = el[0]
    name = re.sub(r"^\d+(?:[.、](?!\d)|\s+)\s*", "", text(heading))
    heading.text = name
    heading[:] = []
    if len(el) > 1 and el[1].tag == "p" and text(el[1]).endswith(("？", "?")) and len(el[1]) == 1 and el[1][0].tag == "strong":
        el[1].set("class", "question")
    return name


def section_html(chapters, light):
    groups, nav, content = [], [], []
    keys = {c.get("id"): c for c in chapters}
    require(len(keys) == len(chapters), "章节锚点重复。")
    if light:
        for name, scope in PATH:
            items = [keys.pop(k) for k in scope if k in keys]
            if items:
                groups.append((name, items))
    groups.extend((None, [c]) for c in keys.values())
    for n, (name, items) in enumerate(groups, 1):
        number = f"{n:02d}"
        key = items[0].get("id")
        names = [chapter(c) for c in items]
        navtext = name or items[0].get("data-nav") or names[0]
        nav.append(f'<a href="#{escape(key)}"><span>{number}</span>{escape(navtext)}</a>')
        outer = ET.Element("section", {"class": "chapter", "id": key})
        h = ET.SubElement(outer, "h2")
        ET.SubElement(h, "small").text = number
        ET.SubElement(h, "span").text = name or names[0]
        for i, el in enumerate(items):
            if not i:
                parent = outer
                if name and names[i] != name:
                    ET.SubElement(parent, "h3", {"class": "topic"}).text = names[i]
            else:
                parent = ET.SubElement(outer, "section", {"id": el.get("id")})
                ET.SubElement(parent, "h3").text = names[i]
            for child in list(el)[1:]:
                if light and child.tag == "table" and not child.get("data-trace") and not child.get("data-kind"):
                    labels = [text(th) for th in child.findall("./thead/tr/th")]
                    label = " · ".join(labels[:3])
                    fold = inject(parent, f'<details class="extra"><summary>查看{escape(label)}</summary></details>')
                    fold.append(child)
                else:
                    parent.append(child)
        content.append(serialize(outer))
    return "".join(nav), "".join(content)


def opening(fields):
    speaker = next((k for k in ("用户原话", "场景示例") if k in fields), None)
    head = (f'<div class="quote"><small>{speaker}</small><strong>{fields[speaker]}</strong></div>'
            if speaker else "")
    steps = "".join(f'<div><small>{k}</small><p>{fields[k]}</p></div>' for k in ("原来", "现在") if k in fields)
    decision = fields.get("本次请决定", "")
    ask = f'<div class="ask"><b>本次请决定</b><span>{decision}</span></div>' if decision else ""
    if steps:
        head += f'<div class="compare">{steps}</div>'
    return f'<div class="intro">{head}{ask}</div>' if head or ask else ""


def page(source, mode):
    title, version, lead, fields, chapters, data, acs = deepcopy(source)
    light = mode == "interactive"
    if light:
        require(len(data["scene"]) >= 2, "交互评审版至少需要两个不同场景。")
    specs = [sec for ch in chapters for sec in ch.iter("section")
             if re.match(r"^FR-\d{3,}\s", text(sec[0]))]
    titles = dict(text(sec[0]).split(maxsplit=1) for sec in specs)
    for ch in chapters:
        widget_tables(ch, data, acs, titles)
    for sec in specs:
        sec.set("data-depth", sec[0].tag)
        make_spec(sec, data, acs, light)
    nav, main = section_html(chapters, light)
    first = specs[0].get("id")
    links = [(first, f"{len(specs)} 项需求"), (next(iter(acs)).lower(), f"{len(acs)} 条验收")]
    if data["scene"]:
        links.insert(0, ("play", f'{len(data["scene"])} 种场景'))
    if data["roi"]:
        links.append(("estimate", "收益试算"))
    if data["decision"]:
        links.append(("pending", f'{len(data["decision"])} 项待决'))
    shortcuts = "".join(ref(key, name) for key, name in links)
    context = dict(title=escape(title), version=escape(version), label=MODES[mode],
                   scope=SCOPE, mode=mode, shortcuts=shortcuts, nav=nav, lead=lead,
                   intro=opening(fields), main=main)
    for ext in ("css", "js"):
        context[ext] = (ASSETS / ("review." + ext)).read_text(encoding="utf-8")
    shell = (ASSETS / "review.html").read_text(encoding="utf-8")
    result = re.sub(r"@@(\w+)@@", lambda m: context[m[1]], shell)
    parsed = base.Page(result)
    ids = Counter(parsed.ids)
    require(all(ids) and all(n == 1 for n in ids.values()), "请检查重复、空白或与组件冲突的锚点。")
    for _, url in parsed.links:
        require(url.startswith("#") and unquote(url[1:]) in ids, f"无效的文内链接　{url}")
    return result + base.signature(result)


def build(src, mode, check):
    require(src.suffix.lower() in (".md", ".markdown"), "请输入 Markdown 正文。")
    source = extract(src)
    updates = {}
    for m in (MODES if mode == "both" else [mode]):
        path = src.with_name(src.stem + "-" + MODES[m] + ".html")
        require(not path.is_symlink() and (not path.exists() or path.is_file()), f"输出目录或链接冲突　{path.name}")
        html = page(source, m)
        old = path.read_bytes().decode("utf-8") if path.exists() else None
        if old == html:
            print(f"同版校验通过　{path.name}")
            continue
        require(not check, f"缺少或需同步　{path.name}")
        if old is not None:
            body, _, _ = old.rpartition("<!-- ")
            require(body and body + base.signature(body) == old, f"保留手工编辑的文件，请换目录生成　{path.name}")
        updates[path] = html
    # 双稿先全部预检，避免第二份冲突时第一份已被更新。
    for path, html in updates.items():
        path.write_bytes(html.encode("utf-8"))
        print(f"生成　{path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--mode", choices=(*MODES, "both"), default="standard")
    parser.add_argument("--check", action="store_true", help="只核对源稿、生成结果和内部链接")
    args = parser.parse_args()
    try:
        build(args.source.resolve(), args.mode, args.check)
    except (OSError, ValueError, ET.ParseError) as error:
        sys.exit(f"未完成　{error}")
