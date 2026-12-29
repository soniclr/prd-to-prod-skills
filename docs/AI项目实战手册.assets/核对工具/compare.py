#!/usr/bin/env python3
"""对齐两版已评分记录。状态码指记录完整度，不表示质量通过。"""
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path


def require(ok, message):
    if not ok:
        raise ValueError(message)


def unique_object(items):
    result = {}
    for key, value in items:
        require(key not in result, 'JSON 中有重复字段')
        result[key] = value
    return result


def label(s):
    require(isinstance(s, str) and s and s == s.strip(), '标识或证据须为去除首尾空白后的非空文本')
    return s


def read_plan(data):
    require(isinstance(data, dict), '输入应为 JSON 对象')
    for field in ('dataset', 'rubric'):
        label(data[field])
    names = data['versions']
    require(isinstance(names, list) and len(names) == 2 and
            label(names[0]) != label(names[1]), '需要两个不同的版本，旧版在前')
    trials = data['trials']
    require(type(trials) is int and trials > 0, '计划轮数须为正整数')
    require(isinstance(data['cases'], list) and data['cases'], '题目清单为空或格式错误')
    require(isinstance(data['results'], list), '结果应为列表')
    cases = {}
    for item in data['cases']:
        require(isinstance(item, dict), '题目应为对象')
        for field in ('dataset', 'rubric'):
            require(item.get(field, data[field]) == data[field], '题目的样本或评分版本与计划不一致')
        key = label(item['id'])
        require(key not in cases, '题目编号重复')
        cases[key] = label(item['group'])
    return names, trials, cases


def compare(data):
    names, trials, cases = read_plan(data)
    # 只索引有记录的轮次，缺失数从冻结的计划推算。
    rows = defaultdict(lambda: defaultdict(dict))
    for record in data['results']:
        require(isinstance(record, dict), '记录应为对象')
        key = label(record['id'])
        version = label(record['version'])
        trial = record['trial']
        require(key in cases and version in names, '出现未计划的题目或版本')
        for field in ('dataset', 'rubric'):
            require(record.get(field, data[field]) == data[field], '记录的样本或评分版本与计划不一致')
        require(record.get('group', cases[key]) == cases[key], '记录的题组与计划不一致')
        require(type(trial) is int and 1 <= trial <= trials, '轮次无效')
        pair = rows[key][trial]
        require(version not in pair, '同一题目、轮次和版本出现重复记录')
        status = record['status']
        require(status in ('pass', 'fail', 'blocked', 'pending'), '判定状态不支持')
        if status in ('pass', 'fail'):
            label(record['evidence'])
        pair[version] = status

    groups = defaultdict(Counter)
    changed, incomplete, gaps, unstable = [], [], [], []
    for key, group in cases.items():
        counts = groups[group]
        counts.update({'题数': 1, '计划配对': trials})
        graded = Counter()
        observed = [set(), set()]
        previous = 0
        for trial, pair in sorted(rows[key].items()):
            if trial > previous + 1:
                for version in names:
                    gaps.append([key, previous + 1, trial - 1, version, 'missing'])
            previous = trial
            for side, version in enumerate(names):
                status = pair.get(version, 'missing')
                if status != 'missing':
                    counts[('旧版', '新版')[side] + '_' + status] += 1
                if status in ('pass', 'fail'):
                    observed[side].add(status)
                else:
                    gaps.append([key, trial, trial, version, status])
            old, new = (pair.get(v) for v in names)
            if old in ('pass', 'fail') and new in ('pass', 'fail'):
                graded[old, new] += 1
                if old != new:
                    changed.append([key, trial, '退化' if old == 'pass' else '改善'])
        if previous < trials:
            for version in names:
                gaps.append([key, previous + 1, trials, version, 'missing'])
        for i, outcomes in enumerate(observed):
            if len(outcomes) > 1:
                unstable.append([key, names[i]])
        n = sum(graded.values())
        counts['已配对'] += n
        counts['均通过'] += graded['pass', 'pass']
        counts['均失败'] += graded['fail', 'fail']
        counts['改善'] += graded['fail', 'pass']
        counts['退化'] += graded['pass', 'fail']
        if n < trials:
            incomplete.append([key, trials - n])
        else:
            counts['完整题数'] += 1
            for i, side in enumerate(('旧版', '新版')):
                outcomes = {pair[i] for pair in graded}
                counts[side + '每轮通过题数'] += int(outcomes == {'pass'})

    def summary(c):
        output = {k: c[k] for k in ('题数', '计划配对', '已配对', '均通过', '均失败',
                                    '改善', '退化', '完整题数')}
        for side in ('旧版', '新版'):
            flags = {s: c[side + '_' + s] for s in ('pass', 'fail', 'blocked', 'pending')}
            flags['missing'] = c['计划配对'] - sum(flags.values())
            flags['配对内通过'] = c['均通过'] + c['退化' if side == '旧版' else '改善']
            flags['完整题中每轮通过'] = c[side + '每轮通过题数']
            output[side] = flags
        return output

    totals = Counter()
    for counts in groups.values():
        totals.update(counts)
    return {'说明': '仅统计已有判定。完整配对不代表质量达标。', '样本': data['dataset'],
            '判据': data['rubric'], '旧版和新版': names, '每题计划轮数': trials,
            '总计': summary(totals),
            '分组': {k: summary(v) for k, v in groups.items()},
            '变化（题号、轮次、方向）': changed, '配对缺口（题号、缺口数）': incomplete,
            '逐版缺口（题号、首轮、末轮、版本、状态）': gaps,
            '已有判定中存在波动（题号、版本）': unstable}, int(bool(incomplete))


if __name__ == '__main__':
    try:
        require(len(sys.argv) == 2, '用法 python3 scripts/compare.py 记录.json')
        raw = Path(sys.argv[1]).read_text(encoding='utf-8')
        result, code = compare(json.loads(raw, object_pairs_hook=unique_object))
        print(json.dumps(result, ensure_ascii=False, indent=2))
        sys.exit(code)
    except (OSError, KeyError, TypeError, ValueError, RecursionError) as error:
        print('无法配对，检查计划及记录格式。', error, file=sys.stderr)
        sys.exit(2)
