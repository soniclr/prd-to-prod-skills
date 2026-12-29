#!/usr/bin/env python3
"""只读检查一个目标修订下的场景、工作项与证据索引。"""
import argparse
from collections import Counter
from graphlib import TopologicalSorter, CycleError
import json
from pathlib import Path
import sys


def require(ok, message):
    if not ok:
        raise ValueError(message)


def pairs(values):
    data = {}
    for k, v in values:
        require(k not in data, f"重复字段 {k!r}")
        data[k] = v
    return data


def field(row, name):
    value = row.get(name) if isinstance(row, dict) else None
    require(isinstance(value, str) and value.strip(), f"{name} 应为非空字符串")
    require(value == value.strip(), f"{name} 包含多余首尾空白")
    return value


def unique(values, label, allow_empty=False):
    require(isinstance(values, list) and (allow_empty or values), f"{label} 需要编号列表")
    require(all(isinstance(s, str) and s.strip() and s.strip() == s for s in values),
            f"{label} 含无效编号")
    require(len(values) == len(set(values)), f"{label} 中有重复编号")
    return set(values)


def rows(data, key):
    items = data.get(key)
    require(isinstance(items, list), f"{key} 需要数组")
    ids = [field(item, "id") for item in items]
    unique(ids, key, key in ("tasks", "results"))
    return dict(zip(ids, items))


def evidence(path, rel):
    if not isinstance(rel, str) or not rel.strip():
        return False
    name = Path(rel)
    if name.is_absolute() or ".." in name.parts:
        return False
    try:
        file = (path.parent / name).resolve(strict=True)
        return (file.is_relative_to(path.parent) and file.is_file() and
                not path.samefile(file) and file.stat().st_size > 0)
    except (ValueError, OSError, RuntimeError):
        return False


def check(path, plan):
    path = path.resolve(strict=True)
    data = json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=pairs)
    revision = field(data, "revision")
    req = unique(data.get("requirements"), "requirements")
    cases = rows(data, "cases")
    tasks = rows(data, "tasks")
    covered, assigned, graph = set(), set(), {}
    for key, case in cases.items():
        target = field(case, "requirement")
        require(target in req, f"{key} 引用了未知需求 {target}")
        covered.add(target)
        field(case, "expected")
        field(case, "test")
        require(field(case, "mode") in ("live", "isolated", "mock", "offline"),
                f"{key} 测试方式无效")
    for key, task in tasks.items():
        links = unique(task.get("cases"), key)
        require(links <= cases.keys(), f"{key} 引用了未知场景 {sorted(links - cases.keys())}")
        assigned.update(links)
        parents = unique(task.get("depends", []), key, True)
        require(parents <= tasks.keys(), f"{key} 引用了未知前置任务 {sorted(parents - tasks.keys())}")
        graph[key] = parents
    try:
        tuple(TopologicalSorter(graph).static_order())
    except CycleError as exc:
        raise ValueError("任务存在依赖环 " + " → ".join(exc.args[1])) from exc
    print(f"目标 {revision}，需求 {len(req)}，场景 {len(cases)}，任务 {len(tasks)}。")
    gaps = req - covered
    unassigned = cases.keys() - assigned
    if gaps:
        print("需求缺场景", sorted(gaps))
    if unassigned:
        print("场景缺任务", sorted(unassigned))
    if plan:
        print("仅检查计划关联，未检查实测。")
        return int(bool(gaps or unassigned))
    target = {k: field(data, k) for k in ("build", "environment", "revision")}
    results = rows(data, "results")
    require(results.keys() <= cases.keys(), f"结果未列入范围 {sorted(results.keys() - cases.keys())}")
    counts = Counter()
    for key, case in cases.items():
        row = results.get(key)
        if row is None:
            counts["untested"] += 1
            print(key, "缺实测记录")
            continue
        state = field(row, "status")
        require(state in ("passed", "failed", "blocked", "untested"), f"{key} 状态无效")
        expected = {**target, "test": case["test"], "mode": case["mode"]}
        errors = [k + " 不匹配" for k, v in expected.items() if row.get(k) != v]
        if not isinstance(row.get("observed"), str) or not row["observed"].strip():
            errors.append("缺少实测观察或未测原因")
        if (state == "passed" or row.get("evidence")) and not evidence(path, row.get("evidence")):
            errors.append("缺少同目录范围内独立的非空证据文件")
        if errors:
            print(key, "，".join(errors))
            counts["invalid"] += 1
        else:
            counts[state] += 1
            if state != "passed":
                print(key, state)
    print(f"记录相符且标为通过 {counts['passed']}，失败 {counts['failed']}，"
          f"阻塞 {counts['blocked']}，未测 {counts['untested']}，记录不符 {counts['invalid']}。")
    print("只检查记录关联，请另行核实原始要求、实际代码和证据内容。")
    return int(bool(gaps or unassigned or counts["passed"] != len(cases)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--plan", action="store_true", help="仅检查场景、任务与依赖")
    args = parser.parse_args()
    try:
        sys.exit(check(args.manifest, args.plan))
    except (OSError, RuntimeError, ValueError) as error:
        print(f"无法核对记录。{error}", file=sys.stderr)
        sys.exit(2)
