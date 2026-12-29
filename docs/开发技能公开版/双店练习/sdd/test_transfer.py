"""所有用例只使用临时账本。可从本目录运行 python3 -m unittest discover -v。"""

import json
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from dataclasses import replace
from pathlib import Path
from threading import Barrier

from transfer import Command, Order, Rejected, advance, apply, initialize, show


SHORT = Command("receive", "west", 2, "r1", qty=4, confirm_short=True)
COMPLETE = Command("complete", "west", 3, "r2")
LOSS = Command("loss", "manager", 3, "r3", reason="复核外箱，确认破损")


class UnitTests(unittest.TestCase):
    def test_receive_boundaries(self):
        for qty in range(6):
            with self.subTest(qty=qty):
                result = advance(Order(), replace(SHORT, qty=qty, confirm_short=qty < 5))
                self.assertEqual((result.west, result.pending, result.in_transit), (qty, 5 - qty, 0))
                self.assertEqual(result.status, "PENDING" if qty < 5 else "DONE")
        for qty in (-1, 6, 1.5, True, None):
            with self.subTest(qty=qty), self.assertRaisesRegex(Rejected, "INVALID_QTY"):
                advance(Order(), replace(SHORT, qty=qty))

    def test_unbalanced_stock_is_rejected(self):
        with self.assertRaisesRegex(Rejected, "UNBALANCED"):
            advance(Order(east=8), SHORT)

    def test_different_item_and_shipment(self):
        order = Order(id="TR-052", sku="B19", name="茶碟", initial=20, shipped=9, east=11, in_transit=9)
        pending = advance(order, replace(SHORT, qty=6))
        done = advance(pending, LOSS)
        self.assertEqual((done.id, done.east, done.west, done.lost), ("TR-052", 11, 6, 3))
        self.assertEqual(done.east + done.west + done.lost, done.initial)


class LedgerCase(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "ledger.db"
        self.db = sqlite3.connect(self.path)
        self.addCleanup(self.db.close)
        initialize(self.db)

    def receipts(self):
        return self.db.execute("SELECT count(*) FROM receipts").fetchone()[0]

    def rejected(self, command, code):
        before = show(self.db), self.receipts()
        with self.assertRaisesRegex(Rejected, code):
            apply(self.db, command)
        self.assertEqual((show(self.db), self.receipts()), before)


class FeatureTests(LedgerCase):
    def test_confirm_short_then_complete(self):
        self.rejected(replace(SHORT, confirm_short=False), "CONFIRM_SHORT")
        receipt = apply(self.db, SHORT)
        self.assertEqual((receipt["status"], receipt["version"]), ("PENDING", 3))
        self.assertEqual((receipt["west"], receipt["pending"]), (4, 1))
        apply(self.db, COMPLETE)
        current = show(self.db)
        self.assertEqual((current["status"], current["version"]), ("DONE", 4))
        self.assertEqual((current["east"], current["west"], current["pending"]), (7, 5, 0))
        self.assertEqual([event["qty"] for event in current["events"]], [4, 1])
        self.rejected(replace(LOSS, version=4), "STATE_CONFLICT")

    def test_loss_requires_reason(self):
        apply(self.db, replace(SHORT, qty=2))
        self.rejected(replace(LOSS, reason="  "), "REASON_REQUIRED")
        receipt = apply(self.db, LOSS)
        self.assertEqual((receipt["west"], receipt["pending"], receipt["lost"]), (2, 0, 3))
        self.assertEqual(receipt["event"]["reason"], LOSS.reason)
        self.rejected(replace(COMPLETE, version=4), "STATE_CONFLICT")

    def test_wrong_role_or_store_cannot_write(self):
        for actor in ("east", "manager", "visitor"):
            self.rejected(replace(SHORT, actor=actor), "FORBIDDEN")
        apply(self.db, SHORT)
        self.rejected(replace(COMPLETE, actor="manager"), "FORBIDDEN")
        self.rejected(replace(LOSS, actor="west"), "FORBIDDEN")
        self.rejected(replace(LOSS, actor="east-manager"), "FORBIDDEN")


class IntegrationTests(LedgerCase):
    def test_event_failure_rolls_back(self):
        before = show(self.db)
        self.db.execute("""CREATE TRIGGER block_event BEFORE INSERT ON events
                           BEGIN SELECT RAISE(ABORT, 'event blocked'); END""")
        with self.assertRaisesRegex(sqlite3.IntegrityError, "event blocked"):
            apply(self.db, SHORT)
        self.assertEqual((show(self.db), self.receipts()), (before, 0))
        self.db.execute("DROP TRIGGER block_event")
        self.assertEqual(apply(self.db, SHORT)["version"], 3)

    def race(self, first, second):
        gate = Barrier(2, timeout=5)

        def submit(command):
            with closing(sqlite3.connect(self.path)) as db:
                gate.wait()
                try:
                    return apply(db, command)
                except Rejected as exc:
                    return exc.code

        with ThreadPoolExecutor(max_workers=2) as pool:
            return list(pool.map(submit, [first, second]))

    def test_same_request_race(self):
        first, second = self.race(SHORT, SHORT)
        self.assertEqual(first, second)
        self.assertEqual(first["version"], 3)
        self.assertEqual((self.receipts(), show(self.db)["events"]), (1, [first["event"]]))

    def test_complete_and_loss_race(self):
        apply(self.db, replace(SHORT, qty=0))
        results = self.race(COMPLETE, LOSS)
        outcomes = [r["status"] if isinstance(r, dict) else r for r in results]
        self.assertCountEqual(outcomes, ["DONE", "VERSION_CONFLICT"])
        current = show(self.db)
        self.assertEqual((current["version"], current["pending"], self.receipts()), (4, 0, 2))
        self.assertEqual([event["version"] for event in current["events"]], [3, 4])
        expected = (5, 0) if outcomes[0] == "DONE" else (0, 5)
        self.assertEqual((current["west"], current["lost"]), expected)
        self.assertEqual(current["events"][-1]["action"], "complete" if expected[0] else "loss")


class ShowVersionTests(LedgerCase):
    def cli(self, *args, status=0):
        script = Path(__file__).with_name("transfer.py")
        result = subprocess.run(
            [sys.executable, script, "--db", self.path, *args],
            capture_output=True, text=True, timeout=10,
        )
        self.assertEqual(result.returncode, status, result.stderr)
        return result

    def test_show_after_version(self):
        self.assertEqual(json.loads(self.cli("show", "--after-version", "0").stdout), show(self.db))
        first = apply(self.db, SHORT)["event"]
        second = apply(self.db, COMPLETE)["event"]
        snapshot = show(self.db)
        self.assertEqual(snapshot.pop("events"), [first, second])
        before = self.path.read_bytes()
        for version, expected in [
            (None, [first, second]), ("0", [first, second]), ("3", [second]),
            ("4", []), ("5", []), (str(2**63), []), ("9" * 5000, []),
        ]:
            with self.subTest(version=version and version[:20]):
                args = [] if version is None else ["--after-version", version]
                result = self.cli("show", *args)
                self.assertEqual(result.stderr, "")
                self.assertEqual(json.loads(result.stdout), {**snapshot, "events": expected})
        self.assertEqual(self.path.read_bytes(), before)

    def test_invalid_cursor_rejected_by_reader(self):
        apply(self.db, SHORT)
        before = self.path.read_bytes()
        for value in (-1, 1.5, True, "3"):
            with self.subTest(value=value), self.assertRaisesRegex(Rejected, "INVALID_VERSION"):
                show(self.db, after_version=value)
        self.assertEqual(self.path.read_bytes(), before)

    def test_invalid_after_version(self):
        apply(self.db, SHORT)
        before = self.path.read_bytes()
        for value in (None, "-1", "3.5", "bad", ""):
            with self.subTest(value=value):
                args = [] if value is None else [value]
                result = self.cli("show", "--after-version", *args, status=2)
                self.assertEqual(result.stdout, "")
                self.assertIn("--after-version", result.stderr)
                if value is not None:
                    self.assertIn("非负整数", result.stderr)
        self.assertEqual(self.path.read_bytes(), before)


class SystemTests(unittest.TestCase):
    def test_cli_reopen_and_replay(self):
        with tempfile.TemporaryDirectory() as folder:
            script = Path(__file__).with_name("transfer.py")
            command = [sys.executable, str(script), "--db", str(Path(folder) / "test.db")]

            def run(*args, status=0):
                proc = subprocess.run([*command, *args], capture_output=True, text=True, timeout=10)
                self.assertEqual(proc.returncode, status, proc.stderr)
                return json.loads(proc.stderr if status else proc.stdout)

            self.assertEqual(run("show", status=2)["error"], "NOT_INITIALIZED")
            self.assertFalse((Path(folder) / "test.db").exists())
            initial = run("init")
            self.assertEqual((initial["id"], initial["version"], initial["in_transit"]), ("TR-017", 2, 5))
            receive = ["receive", "--as", "west", "--key", "a", "--version", "2", "--qty", "4"]
            self.assertEqual(run(*receive, status=2)["error"], "CONFIRM_SHORT")
            self.assertEqual(run("show"), initial)
            receipt = run(*receive, "--confirm-short")
            run("loss", "--as", "manager", "--key", "b", "--version", "3", "--reason", "杯口破裂")
            self.assertEqual(run(*receive, "--confirm-short"), receipt)
            current = run("show")
            self.assertEqual((current["status"], current["west"], current["lost"]), ("DONE", 4, 1))
            self.assertEqual(current["events"][-1]["reason"], "杯口破裂")
            self.assertEqual(len(current["events"]), 2)
            self.assertEqual(run("init", status=2)["error"], "NOT_EMPTY")
            self.assertEqual(run("show"), current)


class RegressionTests(LedgerCase):
    def test_changed_request_or_stale_version(self):
        self.rejected(replace(SHORT, key=" "), "KEY_REQUIRED")
        original = apply(self.db, SHORT)
        self.rejected(replace(SHORT, qty=3), "KEY_CONFLICT")
        self.rejected(replace(SHORT, version=3), "KEY_CONFLICT")
        self.rejected(replace(SHORT, key="new"), "VERSION_CONFLICT")
        self.rejected(replace(SHORT, key="new", version=3), "STATE_CONFLICT")
        self.assertEqual(apply(self.db, SHORT), original)
        self.assertEqual(self.receipts(), 1)

    def test_full_receipt_still_finishes(self):
        receipt = apply(self.db, replace(SHORT, qty=5, confirm_short=False))
        self.assertEqual((receipt["status"], receipt["version"], receipt["west"]), ("DONE", 3, 5))
        self.rejected(COMPLETE, "STATE_CONFLICT")
        self.rejected(LOSS, "STATE_CONFLICT")

    def test_same_key_different_people(self):
        apply(self.db, SHORT)
        apply(self.db, replace(LOSS, key=SHORT.key))
        self.assertEqual(self.receipts(), 2)
