# 可选的追溯核对

在技能目录执行以下命令。第一条只检查本地清单结构与覆盖，第二条还核对实测记录。工具只读，使用 Python 3.10 及以上标准库。

```bash
python3 scripts/check_trace.py assets/trace.json --plan
python3 scripts/check_trace.py assets/trace.json
```

示例是虚构的一次演示。两项场景都有对应的任务，但只有“本人改名后重开”有记录。还需由无编辑权的用户尝试改名，确认操作被拒绝且原标题不变（AC-2）。计划检查返回 0，完整核验返回 1。换为实际数据时按每个版本、环境及修订单独维护一份，沿用原项目编号。

- `revision` 表示本轮目标规格，`requirements` 是本轮涉及的需求编号数组。每项要有至少一个场景。
- `cases` 每行有唯一 id、对应的 requirement、可观察的 expected、约定的 mode 和可复查的 test 名称或手工检查入口。每个场景只代表一个能独立判断的检查。可选方式为 live、isolated、mock、offline。
- `tasks` 每行有唯一 id、覆盖的场景数组 cases 和可选的前置任务编号数组 depends。基础任务填其支持的场景。所有场景都须分配，前置必须存在且无循环。
- 完整核验还要求顶层 `build`、`environment` 与数组 `results`。行内 id 使用场景编号，每项当前轮最多一个最终结果。逐行保留实际 revision、build、environment、test、mode、status、observed。状态用 passed、failed、blocked 或 untested。通过行的 evidence 指向记录目录内独立非空的相对文件，其他状态提供观察或原因。
- 退出码 0 表示本次检查范围的记录自洽，1 表示有缺口、未通过或记录批次不匹配，2 表示输入或关联格式有误。工具不会运行测试、推断批准、读懂附件内容或证明清单完整。复核时应另看原始要求、实际代码和真实证据。
