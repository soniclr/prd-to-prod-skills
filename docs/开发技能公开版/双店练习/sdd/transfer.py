"""双店调拨教学样例。一个文件只存一张调拨单，--as 模拟身份，不提供真实认证。"""

import argparse
import json
import sqlite3
import sys
from contextlib import closing
from dataclasses import asdict, dataclass, replace
from pathlib import Path


class Rejected(Exception):
    def __init__(self, code, message):
        self.code = code
        self.message = message
        super().__init__(f"{code} {message}")


@dataclass(frozen=True)
class Order:
    id: str = "TR-017"
    sku: str = "C01"
    name: str = "白瓷杯"
    initial: int = 12
    shipped: int = 5
    east: int = 7
    west: int = 0
    in_transit: int = 5
    pending: int = 0
    lost: int = 0
    version: int = 2
    status: str = "IN_TRANSIT"

    def check(self):
        # 已发数是历史记录，不能再加到当前库存里。
        buckets = (self.east, self.west, self.in_transit, self.pending, self.lost)
        if min(buckets) < 0 or sum(buckets) != self.initial or self.east + self.shipped != self.initial:
            raise Rejected("UNBALANCED", "调拨数量不守恒，已停止处理。")


@dataclass(frozen=True)
class Command:
    action: str
    actor: str
    version: int
    key: str
    qty: int | None = None
    confirm_short: bool = False
    reason: str = ""


# 只模拟一张东店发往西店的调拨单。查询公开演示数据，写入按个人所在门店与角色检查。
ACTORS = {
    "west": ("西店", "店员"),
    "east": ("东店", "店员"),
    "manager": ("西店", "主管"),
    "east-manager": ("东店", "主管"),
}
ROLES = {"receive": "店员", "complete": "店员", "loss": "主管"}


def advance(order: Order, command: Command) -> Order:
    """只计算下一版。权限、重复提交和持久化由写入口处理。"""
    order.check()
    if command.version != order.version:
        raise Rejected("VERSION_CONFLICT", "版本已变化，请先查询最新调拨单。")
    if command.action == "receive" and order.status == "IN_TRANSIT":
        qty = command.qty
        if type(qty) is not int or not 0 <= qty <= order.in_transit:
            raise Rejected("INVALID_QTY", f"实收数必须是 0 至 {order.in_transit} 的整数。")
        short = order.in_transit - qty
        if short and not command.confirm_short:
            raise Rejected("CONFIRM_SHORT", f"少收 {short} 件，请复核后加 --confirm-short。")
        updated = replace(order, west=order.west + qty, in_transit=0, pending=short)
    elif command.action == "complete" and order.status == "PENDING":
        updated = replace(order, west=order.west + order.pending, pending=0)
    elif command.action == "loss" and order.status == "PENDING":
        if not command.reason.strip():
            raise Rejected("REASON_REQUIRED", "核损必须填写原因。")
        updated = replace(order, lost=order.lost + order.pending, pending=0)
    else:
        raise Rejected("STATE_CONFLICT", "当前调拨状态不允许此操作。")
    updated.check()
    return replace(updated, version=order.version + 1, status="PENDING" if updated.pending else "DONE")


def encode(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True)


def initialize(db: sqlite3.Connection):
    with db:
        db.execute("BEGIN IMMEDIATE")
        if db.execute("SELECT 1 FROM sqlite_master LIMIT 1").fetchone():
            raise Rejected("NOT_EMPTY", "账本非空，请更换文件或用 show 查询。")
        db.execute("CREATE TABLE ledger (slot INTEGER PRIMARY KEY CHECK(slot = 1), snapshot TEXT NOT NULL)")
        db.execute("CREATE TABLE events (version INTEGER PRIMARY KEY, event TEXT NOT NULL)")
        db.execute("""CREATE TABLE receipts (
            actor TEXT NOT NULL, request_key TEXT NOT NULL, request TEXT NOT NULL,
            response TEXT NOT NULL, PRIMARY KEY(actor, request_key))""")
        db.execute("INSERT INTO ledger VALUES (1, ?)", (encode(asdict(Order())),))


def load_order(db):
    snapshot = db.execute("SELECT snapshot FROM ledger WHERE slot = 1").fetchone()
    if snapshot is None:
        raise Rejected("NOT_INITIALIZED", "未找到账本。")
    return Order(**json.loads(snapshot[0]))


def show(db, after_version: int | None = None):
    if after_version is not None and (type(after_version) is not int or after_version < 0):
        raise Rejected("INVALID_VERSION", "版本必须是非负整数。")
    with db:
        db.execute("BEGIN")
        order = load_order(db)
        if after_version is None:
            events = db.execute("SELECT event FROM events ORDER BY version")
        elif after_version >= order.version:
            events = []
        else:
            events = db.execute("SELECT event FROM events WHERE version > ? ORDER BY version", (after_version,))
        return {**asdict(order), "events": [json.loads(row[0]) for row in events]}


def apply(db: sqlite3.Connection, command: Command):
    if ACTORS.get(command.actor) != ("西店", ROLES.get(command.action)):
        raise Rejected("FORBIDDEN", "当前门店或角色无权执行此操作。")
    if not command.key.strip():
        raise Rejected("KEY_REQUIRED", "请求键不能为空。")

    request = encode(asdict(command))
    identity = (command.actor, command.key)
    with db:
        # 先取得写锁，再查回执和版本。另一个连接只能等这一笔提交或回滚后再判断。
        db.execute("BEGIN IMMEDIATE")
        prior = db.execute(
            "SELECT request, response FROM receipts WHERE actor = ? AND request_key = ?", identity
        ).fetchone()
        if prior:
            if prior[0] != request:
                raise Rejected("KEY_CONFLICT", "同一请求键已用于不同内容。")
            return json.loads(prior[1])

        order = load_order(db)
        updated = advance(order, command)
        event = {
            "version": updated.version, "action": command.action, "actor": command.actor,
            "key": command.key, "qty": command.qty if command.action == "receive" else order.pending,
            "reason": command.reason.strip(),
        }
        receipt = {**asdict(updated), "event": event}
        db.execute("UPDATE ledger SET snapshot = ? WHERE slot = 1", (encode(asdict(updated)),))
        db.execute("INSERT INTO receipts VALUES (?, ?, ?, ?)", (*identity, request, encode(receipt)))
        db.execute("INSERT INTO events VALUES (?, ?)", (updated.version, encode(event)))
        return receipt


def parse_after_version(value):
    if not value.isascii() or not value.isdecimal():
        raise argparse.ArgumentTypeError("版本必须是非负整数")
    digits = value.lstrip("0") or "0"
    # SQLite 整数主键最多 19 位。更长的版本必然超前，无需转换超长整数字符串。
    return int(digits) if len(digits) <= 19 else 1 << 63


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, required=True, help="练习账本文件")
    actions = parser.add_subparsers(dest="action", required=True)
    actions.add_parser("init", help="初始化空账本")
    query = actions.add_parser("show", help="查询当前数量、版本与练习期间的事件")
    query.add_argument(
        "--after-version", metavar="N", type=parse_after_version,
        help="仅返回版本大于非负整数 N 的事件，库存仍为当前快照",
    )
    for action, description in [("receive", "登记实收"), ("complete", "全部补收"), ("loss", "全部核损")]:
        sub = actions.add_parser(action, help=description, description=description)
        sub.add_argument("--as", dest="actor", required=True, help="模拟身份，可选 " + "、".join(ACTORS))
        sub.add_argument("--version", type=int, required=True, help="操作前看到的版本")
        sub.add_argument("--key", required=True, help="同一人的同一笔请求重试时保持不变")
        if action == "receive":
            sub.add_argument("--qty", type=int, required=True, help="实收件数")
            sub.add_argument("--confirm-short", action="store_true", help="已确认少收")
        elif action == "loss":
            sub.add_argument("--reason", required=True, help="核损原因")
    return vars(parser.parse_args())


def main():
    args = parse_args()
    path = args.pop("db")
    try:
        if args["action"] != "init" and not path.is_file():
            raise Rejected("NOT_INITIALIZED", "未找到账本，请先执行 init。")
        with closing(sqlite3.connect(path)) as db:
            if args["action"] == "init":
                initialize(db)
            if args["action"] in ("init", "show"):
                result = show(db, args.get("after_version"))
            else:
                result = apply(db, Command(**args))
    except Rejected as exc:
        print(encode({"error": exc.code, "message": exc.message}), file=sys.stderr)
        return 2
    except sqlite3.Error:
        print(encode({"error": "DB_ERROR", "message": "账本读写失败，请核对文件和占用情况。"}), file=sys.stderr)
        return 1
    print(encode(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
