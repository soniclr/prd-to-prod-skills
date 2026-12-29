"""Run with python3 -B -m unittest -v test_transfer_integration."""
import json
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from pathlib import Path
from threading import Barrier

import transfer


ROOT = Path(__file__).resolve().parent
RECEIVE = ("receive", "--as", "west", "--key", "r1", "--version", "2", "--qty", "3", "--confirm-short")
COMPLETE = ("complete", "--as", "west", "--key", "r2", "--version", "3")


class TransferIntegration(unittest.TestCase):
    def setUp(self):
        workspace = tempfile.TemporaryDirectory(dir=ROOT)
        self.addCleanup(workspace.cleanup)
        self.path = Path(workspace.name) / "ledger.db"
        self.initial = self.cli("init")

    def cli(self, *args, code=0):
        process = subprocess.run(
            [sys.executable, "-B", ROOT / "transfer.py", "--db", self.path, *args],
            capture_output=True, text=True, encoding="utf-8", timeout=10,
        )
        self.assertEqual(process.returncode, code, process.stderr or process.stdout)
        self.assertEqual(process.stdout if code else process.stderr, "")
        return json.loads(process.stderr if code else process.stdout)

    def read_tables(self):
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("BEGIN")
            ledger = db.execute("SELECT slot, snapshot FROM ledger").fetchall()
            events = db.execute("SELECT version, event FROM events ORDER BY version").fetchall()
            receipts = db.execute(
                "SELECT actor, request_key, request, response FROM receipts ORDER BY actor, request_key"
            ).fetchall()
            return ledger, events, receipts

    def test_committed_order_event_and_receipt(self):
        receipt = self.cli(*RECEIVE)
        ledger, events, receipts = self.read_tables()
        self.assertEqual([slot for slot, _ in ledger], [1])
        order = json.loads(ledger[0][1])
        self.assertEqual(order, {
            **{k: v for k, v in self.initial.items() if k != "events"},
            "west": 3, "in_transit": 0, "pending": 2, "status": "PENDING", "version": 3,
        })
        event = dict(version=3, action="receive", actor="west", key="r1", qty=3, reason="")
        self.assertEqual([(v, json.loads(e)) for v, e in events], [(3, event)])
        self.assertEqual(receipt, {**order, "event": event})
        self.assertEqual([(a, k) for a, k, _, _ in receipts], [("west", "r1")])
        self.assertEqual(json.loads(receipts[0][2]), dict(
            action="receive", actor="west", version=2, key="r1", qty=3, confirm_short=True, reason="",
        ))
        self.assertEqual(json.loads(receipts[0][3]), receipt)
        self.assertEqual(self.cli("show"), {**order, "events": [event]})

    def test_replay_after_another_write_returns_original_receipt(self):
        first = self.cli(*RECEIVE)
        last = self.cli(*COMPLETE)
        self.assertEqual((last["version"], last["west"], last["pending"], last["status"]), (4, 5, 0, "DONE"))
        saved = self.read_tables()
        self.assertEqual(self.cli(*RECEIVE), first)
        self.assertEqual(self.read_tables(), saved)
        self.assertEqual(self.cli("show")["events"], [first["event"], last["event"]])

    def test_conflicting_requests_leave_all_tables_unchanged(self):
        self.cli(*RECEIVE)
        saved = self.read_tables()
        for flag, value, error in [("--qty", "4", "KEY_CONFLICT"), ("--key", "r3", "VERSION_CONFLICT")]:
            with self.subTest(error=error):
                args = list(RECEIVE)
                args[args.index(flag) + 1] = value
                self.assertEqual(self.cli(*args, code=2)["error"], error)
                self.assertEqual(self.read_tables(), saved)

    def test_simultaneous_identical_requests_apply_once(self):
        ready = Barrier(2, timeout=5)
        request = transfer.Command("receive", "west", 2, "same", qty=5)

        def write():
            with closing(sqlite3.connect(self.path, timeout=5)) as db:
                ready.wait()
                return transfer.apply(db, request)

        with ThreadPoolExecutor(max_workers=2) as pool:
            a, b = [pool.submit(write) for _ in range(2)]
            first, retry = a.result(timeout=10), b.result(timeout=10)
        self.assertEqual(first, retry)
        self.assertEqual((first["version"], first["west"], first["status"]), (3, 5, "DONE"))
        self.assertEqual([len(rows) for rows in self.read_tables()], [1, 1, 1])
        self.assertEqual(self.cli("show")["events"], [first["event"]])

    def fail_insert(self, table):
        # Trigger is confined to the single test's database and affects the real CLI connection.
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute(f"""CREATE TRIGGER reject_write BEFORE INSERT ON {table}
                           BEGIN SELECT RAISE(ABORT, 'injected failure'); END""")
        self.assertEqual(self.cli(*RECEIVE, code=1)["error"], "DB_ERROR")
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("DROP TRIGGER reject_write")

    def test_receipt_failure_rolls_back_and_allows_retry(self):
        before = self.read_tables()
        self.fail_insert("receipts")
        self.assertEqual(self.read_tables(), before)
        self.assertEqual(self.cli("show"), self.initial)
        receipt = self.cli(*RECEIVE)
        self.assertEqual(self.cli("show")["events"], [receipt["event"]])

    def test_event_failure_rolls_back_all_tables(self):
        before = self.read_tables()
        self.fail_insert("events")
        after = self.read_tables()
        changed = [name for name, old, new in zip(("ledger", "events", "receipts"), before, after)
                   if old != new]
        self.assertEqual(changed, [], f"Unexpected changes after DB_ERROR: {self.cli('show')}")

    def test_retry_after_event_failure_has_one_matching_event(self):
        self.fail_insert("events")
        receipt = self.cli(*RECEIVE)
        current = self.cli("show")
        self.assertEqual((current["version"], current["west"], current["pending"]), (3, 3, 2))
        self.assertEqual(current["events"], [receipt["event"]])
        self.assertEqual([len(rows) for rows in self.read_tables()], [1, 1, 1])


if __name__ == "__main__":
    unittest.main()
