#!/usr/bin/env python3
"""Render the monthly plan Markdown dialect to a portable interactive HTML page."""
from datetime import date
from html import escape
from pathlib import Path
from urllib.parse import urlsplit, unquote
import argparse
import os
import re
import tempfile

ASSETS = Path(__file__).resolve().parent.parent / "assets"
ID = r"[a-z][a-z0-9_-]{0,79}"
SECTIONS = ["一句话目标", "工作与预期交付", "推进节奏", "分工与风险", "待办跟踪"]
ROLES = ("我来做", "我跟进", "待决策")
MARKER = '<meta name="monthly-work-plan" content="{}">'
E = escape


def require(ok, hint):
    if not ok:
        raise ValueError(hint)


def parts(text):
    return [s.strip() for s in text.split("｜")]


def list_items(lines, label):
    items = []
    for no, line in lines:
        pair = parts(line[2:])
        require(line.startswith("- ") and len(pair) == 2 and all(pair),
                f"第 {no} 行，{label} 应写成 - 短标签｜说明")
        items.append(pair)
    return items


def reference(value, source, no):
    match = re.fullmatch(r"\[([^\]]+)\]\((.+)\)", value)
    require(match, f"第 {no} 行，参考应使用 [名称](地址)")
    title, url = match.groups()
    url = url.strip()
    link = urlsplit(url)
    require(url and not any(ord(c) < 32 for c in url) and chr(92) not in url,
            f"第 {no} 行，链接无效")
    if link.scheme:
        require(link.scheme in ("http", "https") and link.hostname and not link.username,
                f"第 {no} 行，仅支持网页或本地相对链接")
    else:
        f = Path(unquote(link.path))
        require(not link.netloc and link.path and not f.is_absolute() and (source.parent / f).is_file(),
                f"第 {no} 行，本地参考文件缺失或路径无效 {url}")
    return (title, url)


def parse(source):
    lines = [(n, s.strip()) for n, s in enumerate(source.read_text(encoding="utf-8-sig").splitlines(), 1) if s.strip()]
    require(len(lines) > 3 and lines[0][1].startswith("# "), "首行需要 # 计划标题")
    title = lines[0][1][2:].strip()
    meta = re.fullmatch(rf"<!-- monthly-work-plan project=({ID}) month=(\d{{4}}-\d{{2}}) -->", lines[1][1])
    require(meta, "第二行需要项目和月份标识，参见 assets/example.md")
    project, month = meta.groups()
    period = date.fromisoformat(month + "-01")
    brand, *byline = parts(lines[2][1])
    require(title and brand and byline and all(byline), "标题后请写 项目名｜负责人或状态")
    require(f"{period.year}年{period.month}月" in title.replace(" ", "") or month in title or
            period.strftime("%Y年%m月") in title.replace(" ", ""), "标题年月与 month 不一致")
    sections = {}
    for no, s in lines[3:]:
        if s.startswith("## "):
            key = s[3:].strip()
            require(key not in sections, f"第 {no} 行，重复章节 {key}")
            sections[key] = []
        else:
            require(sections, f"第 {no} 行，尚未设置章节")
            sections[key].append((no, s))
    require(list(sections) == SECTIONS and all(sections.values()), "章节或顺序有误，应依次包含 " + "、".join(SECTIONS))
    goal, overview, cadence, factors, todos = sections.values()
    require(len(goal) == 1, "一句话目标请写在一行")
    summary = []
    for i, (no, line) in enumerate(overview):
        cells = [cell.strip().strip("*") for cell in line.strip("|").split("|")]
        require(len(cells) == 5 and all(cells), f"第 {no} 行，交付表每行需要五列")
        if i == 1:
            require(all(re.fullmatch(r":?-{2,}:?", c) for c in cells), f"第 {no} 行，缺少表头分隔线")
        if i >= 2:
            summary.append(cells)
    groups, tasks, group = [], {}, None
    task = None
    for no, line in todos:
        g = re.fullmatch(rf"### (.+?)\s+<!-- group:({ID}) -->", line)
        t = re.fullmatch(rf"- \[([ xX])\]\s+(.+?)\s+<!-- todo:({ID}) -->", line)
        if g:
            name, gid = g.groups()
            require(not any(x["id"] == gid for x in groups), f"第 {no} 行，板块 ID 重复 {gid}")
            group = dict(id=gid, title=name, rows=[])
            groups.append(group)
            task = None
        elif t:
            done, spec, tid = t.groups()
            require(group is not None, f"第 {no} 行，待办需要放在板块下方")
            require(tid not in tasks, f"第 {no} 行，任务 ID 重复 {tid}")
            fields = parts(spec)
            require(len(fields) in (3, 4) and all(fields) and fields[0] in ROLES,
                    f"第 {no} 行，待办需要 分工｜可选类型｜阶段｜动作")
            role, *kind, stage, action = fields
            task = dict(id=tid, role=role, kind=kind[0] if kind else "", stage=stage, action=action,
                        done=done.lower() == "x", steps=[], refs=[])
            group["rows"].append(task)
            tasks[tid] = task
        else:
            key, sep, value = line[2:].partition("｜")
            key, value = key.strip(), value.strip()
            require(task and line.startswith("- ") and sep and value, f"第 {no} 行，无法识别任务字段 {line}")
            if key == "步骤":
                task["steps"].append(value)
            elif key == "参考":
                task["refs"].append(reference(value, source, no))
            else:
                require(key in ("场景", "验收", "备注", "日期") and key not in task, f"第 {no} 行，未知或重复字段 {key}")
                if key == "日期":
                    require(date.fromisoformat(value).isoformat() == value, f"第 {no} 行，日期应使用 YYYY-MM-DD")
                task[key] = value
    require(groups and [g["title"] for g in groups] == [r[0] for r in summary], "板块名及顺序须与交付表逐行对应")
    for g in groups:
        require(g["rows"], f"板块 {g['title']} 没有待办")
    for tid, t in tasks.items():
        for k in ("场景", "steps", "验收", "备注"):
            require(t.get(k), f"任务 {tid} 缺少 " + ("步骤" if k == "steps" else k))
    return dict(scope=project + ":" + month, period=month.replace("-", "."), title=title, brand=brand,
                byline=" · ".join(byline), goal=goal[0][1], summary=summary, cadence=list_items(cadence, "推进节奏"),
                factors=list_items(factors, "分工与风险"), groups=groups, tasks=tasks)


def task_html(t, number, group_title):
    tid, action, role, stage = t["id"], E(t["action"]), t["role"], E(t["stage"])
    kind = t["kind"]
    kind_class = "bug" if kind.lower() == "bug" else "request"
    tag = f'<span class="tag {kind_class}">{E(kind)}</span>' if kind else ""
    options = "".join(f'<option{" selected" if r == role else ""}>{r}</option>' for r in ROLES)
    row = f"""<li class="item" id="task-{tid}" data-id="{tid}">
<div class="top"><input type="checkbox" id="check-{tid}"{" checked" if t["done"] else ""}>
<label for="check-{tid}">{tag}<span class="tag stage">{stage}</span><span class="action">{action}</span></label>
<button class="help" aria-controls="guide-{tid}" aria-haspopup="dialog">查看说明</button>
<select aria-label="{action}的分工">{options}</select></div>
<div class="fields"><input type="text" aria-label="{action}的备注" placeholder="{E(t['备注'])}">
<label>日期 <input type="date" value="{E(t.get('日期',''))}"></label></div></li>"""
    steps = "".join(f"<li>{E(step)}</li>" for step in t["steps"])
    refs = "".join(f'<a href="{E(url)}" target="_blank" rel="noopener noreferrer">{E(name)} ↗</a>' for name,url in t["refs"])
    dialog = f"""<dialog id="guide-{tid}" aria-labelledby="title-{tid}">
<header><div><small>{number}　{group_title} · {stage}</small><h2 id="title-{tid}">{action}</h2></div>
<form method="dialog"><button>关闭</button></form></header>
<div class="guide"><p>{E(t['场景'])}</p><h3>操作步骤</h3><ol>{steps}</ol>
<section><h3>何时勾选</h3><p>{E(t['验收'])}</p></section><nav>{refs}</nav>
<footer><div><b>备注建议</b><br>{E(t['备注'])}</div><button class="write">去写备注</button></footer></div></dialog>"""
    return row, dialog


def render(data):
    report, cards, guides = [], [], []
    for i, (g, summary) in enumerate(zip(data["groups"], data["summary"]), 1):
        num, gid, title = f"{i:02d}", g["id"], E(g["title"])
        cells = "".join(f"<td>{E(x)}</td>" for x in summary[1:])
        report.append(f'<tr><th scope="row"><a href="#group-{gid}"><small>{num}</small>{title}</a></th>{cells}</tr>')
        rows = []
        for j, t in enumerate(g["rows"], 1):
            row, guide = task_html(t, f"{num}.{j:02d}", title)
            rows.append(row)
            guides.append(guide)
        cards.append(f"""<section class="group" id="group-{gid}" data-key="{gid}">
<h3><button class="toggle" aria-expanded="true" aria-controls="list-{gid}"><span class="number">{num}</span>
<span>{title}</span><span class="count"></span><span class="hint">收起</span></button></h3>
<ul id="list-{gid}">{''.join(rows)}</ul></section>""")
    slots = {k:E(data[k]) for k in ("title", "brand", "byline", "period", "goal")}
    slots.update(marker=MARKER.format(data["scope"]), report="\n".join(report), cards="\n".join(cards),
                 guides="\n".join(guides), total=str(len(data["tasks"])))
    for key in ("cadence","factors"):
        slots[key] = "".join(f"<div><b>{E(k)}</b><span>{E(v)}</span></div>" for k,v in data[key])
    template = (ASSETS / "plan.html").read_text(encoding="utf-8")
    return re.sub(r"@@([a-z]+)@@",lambda match: slots[match[1]],template)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("source", type=Path)
    cli.add_argument("--check", action="store_true", help="检查源文件和生成结果是否同步，不写文件")
    args = cli.parse_args()
    try:
        src = args.source
        require(src.suffix.lower() == ".md" and src.name.lower() not in ("agents.md","skill.md"), "请选择计划 Markdown")
        out = src.with_suffix(".html")
        require(not out.is_symlink(), "输出路径不能是符号链接")
        data = parse(src)
        page = render(data)
        current = out.read_text(encoding="utf-8") if out.exists() else None
        if args.check:
            require(current == page, "HTML 未生成或与正文不同步")
        elif current != page:
            require(current is None or MARKER.format(data["scope"]) in current.split("</head>",1)[0],
                    "同名 HTML 非本模板或项目月份不同，已保留原稿")
            with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=out.parent, delete=False) as f:
                scratch = Path(f.name)
                f.write(page)
            try:
                if out.exists():
                    scratch.chmod(out.stat().st_mode & 0o777)
                os.replace(scratch, out)
            finally:
                if scratch.exists():
                    scratch.unlink()
        print(f"{out} · {len(data['groups'])} 个板块 · {len(data['tasks'])} 项待办 · {data['scope']}")
    except (ValueError, OSError, KeyError) as exc:
        cli.error(str(exc))


if __name__ == "__main__":
    main()
