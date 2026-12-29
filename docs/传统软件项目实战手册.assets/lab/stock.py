"""单张调拨单、一个商品、两家门店。角色由练习程序传入。"""
import sqlite3


class Rejected(Exception):
    """业务拒绝。在事务中抛出，触发回滚。"""


def create_s1(db):
    db.executescript("""
        CREATE TABLE transfer (
            id TEXT PRIMARY KEY, state TEXT NOT NULL,
            east INTEGER NOT NULL, west INTEGER NOT NULL, transit INTEGER NOT NULL
        );
        INSERT INTO transfer VALUES ('TR-017', '待发货', 12, 3, 0);
        CREATE TABLE journal (
            request_key TEXT PRIMARY KEY, action TEXT, actor TEXT,
            qty INTEGER, confirmed INTEGER, reason TEXT
        );
        PRAGMA user_version = 1;
    """)


def schema(db):
    return db.execute("PRAGMA user_version").fetchone()[0]


def upgrade(db, legacy):
    if legacy:
        return "S1 无升级入口"
    with db:
        db.execute("BEGIN IMMEDIATE")
        if schema(db) == 2:
            return "已是 S2"
        if schema(db) != 1:
            raise ValueError("不支持的库版本")
        db.execute("ALTER TABLE transfer ADD COLUMN pending INTEGER NOT NULL DEFAULT 0")
        db.execute("ALTER TABLE transfer ADD COLUMN loss INTEGER NOT NULL DEFAULT 0")
        db.execute("PRAGMA user_version = 2")
    return "升级到 S2"


def apply(db: sqlite3.Connection, key, action, actor, qty, confirmed=False, reason=""):
    """先校验角色和幂等键，再把余额与流水放在同一个事务内。"""
    roles = {"发货": "东店发货员", "签收": "西店收货员",
             "补收": "西店收货员", "核损": "西店主管"}
    if action not in roles or roles[action] != actor:
        raise Rejected("无操作权限")
    if type(qty) is not int or qty <= 0 or type(confirmed) is not bool or not key:
        raise Rejected("参数有误")
    with db:
        db.execute("BEGIN IMMEDIATE")
        payload = (key, action, actor, qty, confirmed, reason)
        prior = db.execute("SELECT * FROM journal WHERE request_key=?", (key,)).fetchone()
        if prior:
            if tuple(prior) != payload:
                raise Rejected("同键载荷冲突")
            return "重放原结果"

        order = db.execute("SELECT * FROM transfer WHERE id='TR-017'").fetchone()
        if action == "发货":
            if order["state"] != "待发货":
                raise Rejected("不可发货")
            if qty > order["east"]:
                raise Rejected("库存不足")
            db.execute("""UPDATE transfer SET east=east-?, transit=?, state='在途'
                          WHERE id='TR-017'""", (qty, qty))
        elif action == "签收":
            if order["state"] != "在途":
                raise Rejected("不可签收")
            missing = order["transit"] - qty
            if missing < 0:
                raise Rejected("超过在途数量")
            if not missing:
                db.execute("""UPDATE transfer SET west=west+?, transit=0, state='已结清'
                              WHERE id='TR-017'""", (qty,))
            else:
                if schema(db) == 1:
                    raise Rejected("S1 仅支持足额签收")
                if not confirmed:
                    raise Rejected("短收需确认")
                db.execute("""UPDATE transfer SET west=west+?, transit=0, pending=?, state='待核'
                              WHERE id='TR-017'""", (qty, missing))
        else:
            if order["state"] != "待核" or qty != order["pending"]:
                raise Rejected("无匹配的待核余量")
            if action == "核损" and not reason.strip():
                raise Rejected("必须填写核损原因")
            column = "west" if action == "补收" else "loss"
            db.execute(f"""UPDATE transfer SET {column}={column}+?, pending=0, state='已结清'
                           WHERE id='TR-017'""", (qty,))
        db.execute("INSERT INTO journal VALUES (?, ?, ?, ?, ?, ?)", payload)
    return "入账"
