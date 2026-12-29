"""拓展练习。两线程各持一条连接，等双方就绪后一起请求同一张调拨单。"""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from threading import Barrier

sys.dont_write_bytecode = True
import stock
from run import BOSS, FULL, LOSS, WEST, Trial, balances, equal


def race(trial, first, second):
    gate = Barrier(2, timeout=10)

    def submit(args):
        db = trial.connect()  # 每个线程自行建立、使用和关闭连接。
        try:
            gate.wait()
            return stock.apply(db, *args)
        except stock.Rejected as error:
            return str(error)
        finally:
            db.close()

    with ThreadPoolExecutor(max_workers=2) as pool:
        return list(pool.map(submit, [first, second]))  # 按请求顺序收集，胜者由实际结果确定。


def check(trial, settle):
    trial.start()
    if settle:
        trial.short()
        calls = [("P", "补收", WEST, 1, False, ""), ("L", "核损", BOSS, 1, False, "破损")]
        allowed = [FULL, LOSS]
        other = "无匹配的待核余量"
        title = "补收与核损竞争"
    else:
        trial.ship()
        calls = [("R", "签收", WEST, 5, False, "")] * 2
        allowed = [FULL, FULL]
        other = "重放原结果"
        title = "同键足额签收"

    before = trial.read()
    outcomes = race(trial, *calls)
    after = trial.read()
    equal(sorted(outcomes), sorted(["入账", other]))
    winner = outcomes.index("入账")
    equal(balances(after), allowed[winner])
    equal(after["total"], 15)
    key, action, actor, qty, confirmed, reason = calls[winner]
    entry = dict(request_key=key, action=action, actor=actor, qty=qty,
                 confirmed=int(confirmed), reason=reason)
    equal(after["journal"], before["journal"] + [entry])
    state, east, west, transit, pending, loss = balances(after)
    print(f"{title}。甲{calls[0][1]}（{outcomes[0]}），乙{calls[1][1]}（{outcomes[1]}）。")
    print(f"  {state}，东 {east} 西 {west} 在途 {transit} 待核 {pending} 累计损耗 {loss}，"
          f"合计 {after['total']}，新增流水 {len(after['journal']) - len(before['journal'])} 条。")


if __name__ == "__main__":
    with TemporaryDirectory() as directory:
        for settle in (False, True):
            trial = Trial(Path(directory) / f"race-{int(settle)}.sqlite", legacy=False)
            try:
                check(trial, settle)
            finally:
                trial.db.close()
