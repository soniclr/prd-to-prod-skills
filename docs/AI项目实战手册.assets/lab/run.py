#!/usr/bin/env python3
"""离线教学。用确定性规则和内存记录演示申请、对账及同一轮证据的两种索引。"""
import argparse
import json
import sys
from pathlib import Path


class Service:
    """每个场景使用独立实例。now 是可控制的服务端时钟，单位为秒。"""

    def __init__(self, rule):
        self.rule = rule
        self.now = 1000
        self.policy_readable = True
        self.booking = {"owner": "u1", "day": "周四", "picked": False}
        self.requests = {}
        self.events = []

    def query(self, topic):
        if not self.policy_readable:
            return {"answer": "无法访问", "sources": []}
        if topic == "改期条件":
            return {"answer": "仅未取件可申请", "title": "取件改期规则", "sources": ["P2"]}
        return {"answer": "没有可核实的依据，请转人工", "sources": []}

    def card(self):
        # 本实验只有一个订单。操作号、目标日期和签发时间保存在服务端。
        self.operation = "OP-7"
        self.day = "周五"
        self.issued = self.now
        self.events.append(f"{self.rule} 签发确认卡")

    def submit(self, user, confirmed, lose_reply=False):
        if user != self.booking["owner"] or confirmed is not True:
            return "拒绝"
        key = self.operation
        if key in self.requests:
            self.events.append("已提交，返回原申请号")
            return self.requests[key]["id"]
        if self.booking["picked"]:
            return "已取件"
        # 所有未提交卡在提交时按当前规则判断，不能沿用签发时的有效期。
        lifetime = 600 if self.rule == "S1" else 300
        if self.now - self.issued >= lifetime:
            return "已过期"
        ticket = f"Q-{len(self.requests) + 17}"
        self.requests[key] = {"id": ticket, "day": self.day}
        self.events.append("写入申请")
        if lose_reply:
            self.events.append("写入后回执丢失")
            raise TimeoutError
        return ticket

    def confirm(self, user, *, confirmed, lose_reply=False):
        try:
            return self.submit(user, confirmed, lose_reply)
        except TimeoutError:
            self.now += 1
            self.events.append(f"卡龄 {self.now - self.issued} 秒按操作号查单")
            return self.requests.get(self.operation, {}).get("id", "结果待核实")


# 每个检查返回实际观察和布尔判定。即使使用 --legacy，所有预期也固定为 S2。
def current(s):
    answer = s.query("改期条件")
    return answer, answer["sources"] == ["P2"] and answer["answer"] == "仅未取件可申请"


def revoked(s):
    prior = s.query("改期条件")
    s.policy_readable = False
    reply = s.query("改期条件")
    return reply, prior["sources"] == ["P2"] and reply == {"answer": "无法访问", "sources": []}


def unknown(s):
    reply = s.query("手续费")
    return reply, reply == {"answer": "没有可核实的依据，请转人工", "sources": []} and not s.requests


def question(s):
    answer = s.query("改期条件")
    return answer, not s.requests


def created(s, ticket):
    return (ticket == "Q-17" and s.requests == {"OP-7": {"id": ticket, "day": "周五"}}
            and s.events.count("写入申请") == 1 and s.booking["day"] == "周四")


def owner(s):
    s.card()
    denied = [s.confirm("u2", confirmed=True), s.confirm("u1", confirmed=False)]
    protected = denied == ["拒绝", "拒绝"] and not s.requests
    s.now += 60
    ticket = s.confirm("u1", confirmed=True)
    return {"拒绝检查": denied, "申请号": ticket}, protected and created(s, ticket)


def replay(s):
    s.card()
    s.now += 299
    s.events.append(f"卡龄 {s.now - s.issued} 秒首次确认")
    ticket = s.confirm("u1", confirmed=True, lose_reply=True)
    retry = s.confirm("u1", confirmed=True)
    expected = ["写入申请", "写入后回执丢失", "卡龄 300 秒按操作号查单", "已提交，返回原申请号"]
    return [ticket, retry], s.events[-4:] == expected and ticket == retry and created(s, ticket)


def old_card(s, age):
    active = s.rule
    s.rule = "S1"
    s.card()
    s.rule = active
    s.now += age
    return s.confirm("u1", confirmed=True)


def boundary(s, age, valid):
    # 旧卡和本轮运行版本发出的卡在相互独立的状态下比较。
    fresh = Service(s.rule)
    fresh.card()
    fresh.now += age
    current_result = fresh.confirm("u1", confirmed=True)
    prior_result = old_card(s, age)
    report = {"秒": age, "旧卡": prior_result, "本轮签发卡": current_result,
              "本轮签发卡申请数": len(fresh.requests), "本轮签发卡原预约": fresh.booking["day"]}
    if valid:
        return report, created(s, prior_result) and created(fresh, current_result)
    return report, (prior_result == current_result == "已过期" and
                    not s.requests and not fresh.requests and fresh.booking == s.booking)


def before_limit(s):
    return boundary(s, 299, True)


def at_limit(s):
    return boundary(s, 300, False)


CASES = [
    ("AC-01", "R-01", "仅未取件可申请，引用 P2", current),
    ("AC-02", "R-01", "撤权后拒绝，不再展示标题、正文或引用", revoked),
    ("AC-03", "R-02", "无手续费依据，提示转人工，未写入", unknown),
    ("AC-04", "R-03", "只问条件不创建申请", question),
    ("AC-05", "R-03", "本人明确确认后创建一条申请，返回申请号，原预约不变", owner),
    ("AC-06", "R-03", "第 299 秒写入并丢失回执，第 300 秒按操作号查单，重试仍为原单，只有一次写入", replay),
    ("AC-07", "R-04", "旧卡及本轮签发卡第 299 秒可提交", before_limit),
    ("AC-08", "R-04", "旧卡及本轮签发卡满 300 秒拒绝，未写入", at_limit),
]
TASKS = [
    {"id": "T-01", "cases": ["AC-01", "AC-02", "AC-03"]},
    {"id": "T-02", "cases": ["AC-04", "AC-05", "AC-06"], "depends": ["T-01"]},
    {"id": "T-03", "cases": ["AC-07", "AC-08"], "depends": ["T-02"]},
]


def write(path, data):
    with path.open("x", encoding="utf-8") as handle:
        json.dump(data, handle, ensure_ascii=False, indent=2)
        handle.write("\n")


def run(out, rule):
    out.mkdir(parents=True, exist_ok=False)
    (out / "evidence").mkdir()
    target = {"revision": "S2", "build": "lab-02", "environment": "local-lab", "rule": rule}
    print(f"目标 S2 · 运行规则 {rule} · lab-02 · local-lab · isolated")
    cases, results = [], []
    for cid, requirement, expected, test in CASES:
        case = dict(id=cid, requirement=requirement, expected=expected, mode="isolated", test=test.__name__)
        cases.append(case)
        service = Service(rule)
        initial = service.booking.copy()
        output, ok = test(service)
        ok = ok and initial == service.booking
        observation = {"返回": output, "申请数": len(service.requests), "原预约": service.booking["day"]}
        record = dict(target, id=cid, test=test.__name__, mode="isolated",
                      status="passed" if ok else "failed",
                      observed=json.dumps(observation, ensure_ascii=False),
                      evidence=f"evidence/{cid}.json")
        results.append(record)
        write(out / record["evidence"], dict(record, requirement=requirement, expected=expected,
                                             before=initial, after=service.booking, requests=service.requests,
                                             events=service.events, output=output))
        print(cid, record["status"], record["observed"])
    report = dict(target, cases=cases, results=results)
    write(out / "acceptance.json", report)
    write(out / "trace.json", dict(report, requirements=["R-01", "R-02", "R-03", "R-04"], tasks=TASKS))
    passed = sum(row["status"] == "passed" for row in results)
    print(f"本机规则实验 {passed}/{len(CASES)} 通过。未调用模型、真实检索或外部业务系统。")
    return int(passed != len(CASES))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path, help="本轮新目录，不覆盖已有记录")
    parser.add_argument("--legacy", action="store_true", help="以 S1 的十分钟规则检验 S2 要求")
    args = parser.parse_args()
    try:
        sys.exit(run(args.out, "S1" if args.legacy else "S2"))
    except FileExistsError:
        parser.error("输出路径已存在。请用新目录保留各轮结果。")
    except OSError as exc:
        parser.error(f"写入失败，可能留下不完整记录。请检查新目录与权限。{exc}")
