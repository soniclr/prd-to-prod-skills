"""在独立副本对比三个练习版本，再通过提前提交的反例验证测试是否有效。"""
from pathlib import Path
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent


def check(ok, message):
    if not ok:
        raise SystemExit("核对失败　" + message)


def run(folder, *args, expected=0):
    p = subprocess.run([sys.executable, "-B", *args], cwd=folder,
                       capture_output=True, timeout=45, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONUTF8": "1"})
    check(p.returncode == expected, f"{folder.name} {args[0]} 的退出码为 {p.returncode}")
    return p


def run_tests(folder, count, failures=0):
    p = run(folder, "-m", "unittest", "discover", "-v", expected=int(bool(failures)))
    log = p.stderr.decode("utf8")
    check(f"Ran {count} test" in log and "skipped" not in log.lower(), "测试数量或跳过不符")
    check(log.rstrip().endswith(f"FAILED (failures={failures})" if failures else "OK"), "测试状态不符")
    print(folder.name, "共", count, "通过", count - failures, "失败", failures)
    return log


def snapshot(folder):
    return hashlib.sha256(b"".join((folder / f).read_bytes() for f in ("transfer.py", "test_transfer.py"))).hexdigest()


def compare(work):
    for name, count in (("start", 13), ("daily", 14), ("sdd", 16)):
        folder = work / name
        folder.mkdir()
        for file in ("transfer.py", "test_transfer.py"):
            shutil.copyfile(ROOT / name / file, folder / file)
        print(name, snapshot(folder))
        run_tests(folder, count)
    old = work / "start"
    cli = ("transfer.py", "--db", str(work / "ledger.db"))
    run(old, *cli, "init")
    run(old, *cli, "receive", "--version", "2", "--qty", "2", "--confirm-short", "--as", "west", "--key", "r1")
    run(old, *cli, "loss", "--version", "3", "--as", "manager", "--key", "r3", "--reason", "破损")
    before = (work / "ledger.db").read_bytes()
    baseline = run(old, *cli, "show").stdout
    print("旧版实际输出", baseline.decode("utf8").strip())
    old_error = run(old, *cli, "show", "--after-version", "0", expected=2)
    check(b"--after-version" in old_error.stderr, "预期旧版无法识别新参数")
    print("旧版拒绝新增选项", old_error.stderr.decode("utf8").splitlines()[-1])
    for name in ("daily", "sdd"):
        folder = work / name
        now = run(folder, *cli, "show").stdout
        check(now == baseline, "无选项输出发生变化")
        source = json.loads(baseline)
        for number in ("0", "0003", "4", "99", "18446744073709551616"):
            data = json.loads(run(folder, *cli, "show", "--after-version", number).stdout)
            expected = [e for e in source["events"] if e["version"] > int(number)]
            check(data == {**source, "events": expected}, "事件或库存不符")
        for bad in ((), ("-1",), ("1.5",), ("bad",)):
            p = run(folder, *cli, "show", "--after-version", *bad, expected=2)
            check(not p.stdout and p.stderr, "错误参数产生正常输出")
        check((work / "ledger.db").read_bytes() == before, "文件被改写")
        print(name, "默认输出逐字节相同，筛选、错误输入和账本不变均已核实。")

    # 先把新增用例放回旧版，实现缺失应使场景失败。
    red = work / "old-plus-new-test"
    red.mkdir()
    shutil.copyfile(old / "transfer.py", red / "transfer.py")
    shutil.copyfile(work / "sdd" / "test_transfer.py", red / "test_transfer.py")
    result = run(red, "-m", "unittest", "-v", "test_transfer.ShowVersionTests.test_show_after_version", expected=1)
    check(b"failures=1" in result.stderr and b"--after-version" in result.stderr, "新增测试未识别旧行为")
    print("新增用例对旧版按预期失败。")

    trial = work / "atomicity"
    trial.mkdir()
    shutil.copyfile(ROOT / "extra" / "test_transfer_integration.py", trial / "test_transfer_integration.py")
    code = (old / "transfer.py").read_text(encoding="utf8")
    target = '        db.execute("INSERT INTO events VALUES'
    check(code.count(target) == 1, "练习代码发生变化，停止构造反例")
    changed = code.replace(target, "        db.commit()\n" + target)
    (trial / "transfer.py").write_text(changed, encoding="utf8")
    log = run_tests(trial, 7, 2)
    for test in ("test_event_failure_rolls_back_all_tables", "test_retry_after_event_failure_has_one_matching_event"):
        check(f"FAIL: {test} " in log, "失败原因与预期不一致")
        print("如期检出", test)
    shutil.copyfile(old / "transfer.py", trial / "transfer.py")
    run_tests(trial, 7)
    print("恢复练习原实现后，全组通过。")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        compare(Path(folder))
