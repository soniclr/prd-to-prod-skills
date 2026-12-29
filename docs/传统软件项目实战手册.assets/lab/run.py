"""在独立临时库运行 S2 验收。退出码 0 全通过，1 有缺口，2 参数或输出错误。"""
import argparse
from collections import Counter
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import sqlite3
import sys
from tempfile import TemporaryDirectory

sys.dont_write_bytecode = True
import stock

EAST, WEST, BOSS = "东店发货员", "西店收货员", "西店主管"
# 判定值独立于业务计算。顺序为单据状态、东店、西店、在途、待核、累计损耗。
START = ("待发货", 12, 3, 0, 0, 0)
SENT = ("在途", 7, 3, 5, 0, 0)
SHORT = ("待核", 7, 7, 0, 1, 0)
FULL = ("已结清", 7, 8, 0, 0, 0)
LOSS = ("已结清", 7, 7, 0, 0, 1)


class Blocked(Exception):
    pass


def equal(actual, expected):
    # 即使 python3 -O 也要执行检查。
    if actual != expected:
        raise AssertionError(f"预期 {expected}，实际 {actual}")


def balances(snapshot):
    row = snapshot["order"]
    # 仅在比较合计时将旧表缺失的两列视为 0，证据保留真实列。
    return (row["state"], row["east"], row["west"], row["transit"],
            row.get("pending", 0), row.get("loss", 0))


class Trial:
    def __init__(self, path, legacy):
        self.path = path
        self.legacy = legacy
        self.steps = []
        self.db = self.connect()

    def connect(self):
        db = sqlite3.connect(self.path)
        db.row_factory = sqlite3.Row
        return db

    def read(self):
        result = {
            "schema": stock.schema(self.db),
            "order": dict(self.db.execute("SELECT * FROM transfer").fetchone()),
            "journal": [dict(r) for r in self.db.execute("SELECT * FROM journal ORDER BY rowid")],
        }
        result["total"] = sum(balances(result)[1:])
        return result

    def start(self, historical=False):
        stock.create_s1(self.db)
        if not historical and not self.legacy:
            stock.upgrade(self.db, False)
        before = self.read()
        self.steps.append({"step": "建库", "after": before})
        equal(before["schema"], 1 if historical or self.legacy else 2)
        equal(balances(before), START)
        equal(before["journal"], [])

    def request(self, key, action, actor, qty, target=None, *, confirmed=False,
                reason="", expect="入账", prerequisite=False):
        before = self.read()
        args = dict(key=key, action=action, actor=actor, qty=qty, confirmed=confirmed, reason=reason)
        step = {"step": action, "input": args, "before": before, "expected": expect,
                "expected_balance": target or balances(before)}
        self.steps.append(step)
        try:
            actual = stock.apply(self.db, **args)
        except (stock.Rejected, sqlite3.IntegrityError) as error:
            actual = str(error)
        after = self.read()
        step.update(actual=actual, after=after)
        equal(after["total"], 15)
        if actual != "入账":
            equal(after, before)
        if prerequisite and actual == "S1 仅支持足额签收":
            raise Blocked(f"{actual}，无法生成待核单，未执行后续结清检查")
        if isinstance(expect, tuple):
            if actual not in expect:
                raise AssertionError(f"预期 {expect} 之一，实际 {actual}")
        else:
            equal(actual, expect)
        if target:
            equal(balances(after), target)
            row = {"request_key": key, "action": action, "actor": actor,
                   "qty": qty, "confirmed": int(confirmed), "reason": reason}
            equal(after["journal"], before["journal"] + [row])
        else:
            equal(after, before)

    def ship(self):
        self.request("S", "发货", EAST, 5, SENT)

    def short(self, prerequisite=False):
        self.ship()
        self.request("R", "签收", WEST, 4, SHORT, confirmed=True, prerequisite=prerequisite)

    def migrate(self):
        original = self.read()
        equal(original["schema"], 1)
        self.db.close()
        self.db = self.connect()
        for label in ("首次升级", "重复升级", "重开数据库"):
            if label == "重开数据库":
                self.db.close()
                self.db = self.connect()
                result = "已重开"
            else:
                result = stock.upgrade(self.db, self.legacy)
            after = self.read()
            self.steps.append({"step": label, "actual": result, "after": after})
            if after["schema"] != 2:
                raise AssertionError(f"{result}，预期库版本 2，实际 {after['schema']}，后续步骤未执行")
            expected = {**original, "schema": 2, "order": {**original["order"], "pending": 0, "loss": 0}}
            equal(after, expected)


def ship_five(t):
    t.ship()


def insufficient(t):
    t.request("S", "发货", EAST, 13, expect="库存不足")


def receive_all(t):
    t.ship()
    t.request("R", "签收", WEST, 5, FULL)


def wrong_receiver(t):
    t.ship()
    for actor in ("东店收货员", "西店访客"):
        t.request("R", "签收", actor, 5, expect="无操作权限")


def unconfirmed(t):
    t.ship()
    t.request("R", "签收", WEST, 4, expect=("短收需确认", "S1 仅支持足额签收"))


def short_receipt(t):
    t.short()


def replay(t):
    receive_all(t)
    t.request("R", "签收", WEST, 5, expect="重放原结果")
    t.request("R", "签收", WEST, 4, expect="同键载荷冲突")


def rollback(t):
    t.ship()
    t.db.execute("""CREATE TEMP TRIGGER reject_journal BEFORE INSERT ON journal
                    BEGIN SELECT RAISE(ABORT, '模拟流水写入失败'); END""")
    t.request("R", "签收", WEST, 5, expect="模拟流水写入失败")
    t.db.execute("DROP TRIGGER reject_journal")
    t.request("R", "签收", WEST, 5, FULL)


def supplement(t):
    t.short(prerequisite=True)
    t.request("P", "补收", WEST, 1, FULL)
    t.request("P2", "补收", WEST, 1, expect="无匹配的待核余量")
    t.request("L", "核损", BOSS, 1, reason="破损", expect="无匹配的待核余量")


def write_off(t):
    t.short(prerequisite=True)
    t.request("L", "核损", WEST, 1, reason="破损", expect="无操作权限")
    t.request("L", "核损", BOSS, 1, reason="  ", expect="必须填写核损原因")
    t.request("L", "核损", BOSS, 1, LOSS, reason="破损")
    t.request("P", "补收", WEST, 1, expect="无匹配的待核余量")


def migrate_open(t):
    t.ship()
    t.migrate()
    t.request("R", "签收", WEST, 4, SHORT, confirmed=True)


def migrate_closed(t):
    receive_all(t)
    t.migrate()
    t.request("R2", "签收", WEST, 5, expect="不可签收")


# 每个验收场景单独建库。任务依赖只用于追溯，不用上一条场景的测试数据。
PLAN = [
    ("AC-01", "R-01", ship_five, "东店发 5，东 7 西 3 在途 5"),
    ("AC-02", "R-01", insufficient, "超库存发 13 被拒，余额与流水不变"),
    ("AC-03", "R-02", receive_all, "西店足额收 5，东 7 西 8，单据结清"),
    ("AC-04", "R-02", wrong_receiver, "错店和无权签收均被拒，账不变"),
    ("AC-05", "R-03", unconfirmed, "未确认收 4 被拒，仍在途 5，账不变"),
    ("AC-06", "R-03", short_receipt, "确认收 4，东 7 西 7 在途 0 待核 1"),
    ("AC-07", "R-03", replay, "足额收 5 同键重试仅入账一次，改量复用同键被拒"),
    ("AC-08", "R-03", rollback, "足额收 5 流水失败整体回滚，解除故障后原键重试成功"),
    ("AC-09", "R-04", supplement, "补收 1 结清，东 7 西 8，不能重复结清"),
    ("AC-10", "R-04", write_off, "非主管或空原因核损被拒，主管填原因核损 1 后不可补收"),
    ("AC-11", "R-05", migrate_open, "S1 在途单升级两次并重开，原账不变，可确认短收"),
    ("AC-12", "R-05", migrate_closed, "S1 已结清单升级两次并重开，原账不变，不可再签收"),
]


def write(path, data):
    with path.open("x", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)
        file.write("\n")


def execute(out, target, case, test, legacy):
    with TemporaryDirectory() as directory:
        t = Trial(Path(directory) / "isolated.sqlite", legacy)
        try:
            t.start(historical=case["requirement"] == "R-05")
            test(t)
            status = "passed"
            observed = "，".join(s["actual"] for s in t.steps[1:])
        except Blocked as error:
            status, observed = "blocked", str(error)
        except Exception as error:
            status, observed = "failed", f"{type(error).__name__} {error}"
        finally:
            t.db.close()
    last = t.steps[-1].get("after") if t.steps else None
    if last:
        state, east, west, transit, pending, loss = balances(last)
        observed += f"。{state}，东 {east} 西 {west} 在途 {transit}"
        if last["schema"] == 2:
            observed += f" 待核 {pending} 累计损耗 {loss}"
        observed += f"，合计 {last['total']}，流水 {len(last['journal'])} 条"
    rel = f"evidence/{case['id']}.json"
    row = {**target, **case, "status": status, "observed": observed, "evidence": rel}
    write(out / rel, {**row, "steps": t.steps})
    print(case["id"], status, observed)
    return row


def run(out, legacy):
    out.mkdir(parents=True)
    (out / "evidence").mkdir()
    target = {"environment": "local-lab", "build": "stock-s1" if legacy else "stock-s2",
              "revision": "S2", "run_at": datetime.now(timezone.utc).isoformat(),
              "source_sha256": {p.name: sha256(p.read_bytes()).hexdigest()
                                for p in (Path(__file__), Path(stock.__file__))}}
    cases = [dict(id=cid, requirement=req, test=fn.__name__, expected=expected, mode="isolated")
             for cid, req, fn, expected in PLAN]
    reqs = ["R-01", "R-02", "R-03", "R-04", "R-05"]
    tasks = [{"id": f"T-0{i}", "depends": deps,
              "cases": [c["id"] for c in cases if c["requirement"] == reqs[i-1]]}
             for i, deps in enumerate([[], ["T-01"], ["T-02"], ["T-03"], ["T-02"]], 1)]
    results = [execute(out, target, case, item[2], legacy) for case, item in zip(cases, PLAN)]
    report = {**target, "cases": cases, "results": results}
    write(out / "acceptance.json", report)
    write(out / "trace.json", {**report, "requirements": reqs, "tasks": tasks})
    counts = Counter(row["status"] for row in results)
    print(f"{target['build']} 对照 S2，必验 {len(cases)} 项，通过 {counts['passed']}，"
          f"失败 {counts['failed']}，阻塞 {counts['blocked']}，未测 {counts['untested']}。")
    return int(counts["passed"] != len(cases))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path, help="新的输出目录，已存在则退出")
    parser.add_argument("--legacy", action="store_true", help="以 S1 实现接受同一组 S2 检查")
    args = parser.parse_args()
    try:
        sys.exit(run(args.out, args.legacy))
    except FileExistsError:
        parser.error("输出路径已存在，请选择新目录。原文件未覆盖。")
    except OSError as error:
        parser.error(str(error))
