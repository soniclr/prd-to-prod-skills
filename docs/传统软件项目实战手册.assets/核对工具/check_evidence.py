#!/usr/bin/env python3
"""Offline consistency check. No service calls, file writes or evidence uploads."""

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

MODES = ("live", "isolated", "mock", "offline")
STATES = ("passed", "failed", "blocked", "untested")


def unique_object(pairs):
    data = {}
    for key, value in pairs:
        if key in data:
            raise ValueError("同一对象内的字段名重复")
        data[key] = value
    return data


def field(row, key):
    value = row.get(key) if isinstance(row, dict) else None
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"缺少非空文本字段 {key}")
    return value.strip()


def index(data, key):
    rows = data.get(key)
    if not isinstance(rows, list):
        raise ValueError(f"{key} 必须为数组")
    result = {}
    for row in rows:
        name = field(row, "id")
        if name in result:
            raise ValueError(f"{key} 中的用例编号重复")
        result[name] = row
    return result


def valid_file(root, value):
    if not isinstance(value, str) or not value.strip():
        return False
    rel = Path(value)
    if rel.is_absolute() or ".." in rel.parts:
        return False
    try:
        path = (root / rel).resolve(strict=True)
        path.relative_to(root)
        return path.is_file() and path.stat().st_size > 0
    except (ValueError, OSError, RuntimeError):
        return False


def check(path):
    path = path.resolve(strict=True)
    data = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_object)
    target = {key: field(data, key) for key in ("environment", "build")}
    cases = index(data, "cases")
    results = index(data, "results")
    if not cases:
        raise ValueError("必验清单为空")
    if results.keys() - cases.keys():
        raise ValueError("存在清单外的结果，请核对编号与范围")
    counts = Counter()
    for name, case in cases.items():
        field(case, "expected")
        mode = field(case, "mode")
        if mode not in MODES:
            raise ValueError("清单包含未知验证方式")
        row = results.get(name)
        if row is None:
            counts["untested"] += 1
            print(f"{name!r} 未提供结果")
            continue
        state = field(row, "status")
        if state not in STATES:
            raise ValueError("存在未知结果状态")
        errors = []
        for key, expected in {**target, "mode": mode}.items():
            if row.get(key) != expected:
                errors.append(f"{key} 与约定不一致")
        observed = row.get("observed")
        if not isinstance(observed, str) or not observed.strip():
            errors.append("缺实际观察或未测原因")
        if state == "passed" or row.get("evidence"):
            evidence = row.get("evidence")
            if (not valid_file(path.parent, evidence)
                    or path.samefile(path.parent / evidence)):
                errors.append("证据须为本目录内独立的非空文件")
        if errors:
            counts["invalid"] += 1
            print(f"{name!r} " + "，".join(errors))
        else:
            counts[state] += 1
            if state != "passed":
                print(f"{name!r} {state}")
    print(f"必验 {len(cases)} 项，记录一致且标为通过 {counts['passed']} 项，"
          f"失败 {counts['failed']} 项，阻塞 {counts['blocked']} 项，"
          f"未测 {counts['untested']} 项，记录异常 {counts['invalid']} 项。")
    print("只检查记录与文件存在性，请核对原始范围和证据内容。")
    return 0 if counts["passed"] == len(cases) else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path, help="本地 JSON 记录")
    try:
        return check(parser.parse_args().manifest)
    except (ValueError, OSError, RuntimeError) as error:
        print(f"无法核对记录。{error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
