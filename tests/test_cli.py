import json
from pathlib import Path
import subprocess
import sys
import unittest

ENTRY = Path(__file__).resolve().parents[1] / "rrule_delta.py"


def run(before, after):
    return subprocess.run([sys.executable, str(ENTRY), before, after],
                          text=True, capture_output=True)


class RoundTrip(unittest.TestCase):
    def test_flags_dropped_days_and_count(self):
        p = run("FREQ=WEEKLY;BYDAY=MO,WE,FR;COUNT=30", "FREQ=WEEKLY;INTERVAL=1")
        self.assertEqual(p.returncode, 1, p.stderr)
        self.assertEqual(json.loads(p.stdout), {
            "BYDAY": {"before": "FR,MO,WE", "after": None},
            "COUNT": {"before": "30", "after": None},
        })

    def test_defaults_and_reordering_are_not_changes(self):
        p = run("FREQ=WEEKLY;BYDAY=MO,WE,FR;COUNT=30",
                "rrule:count=030;byday=fr,mo,we;wkst=mo;interval=1;freq=weekly")
        self.assertEqual((p.returncode, json.loads(p.stdout)), (0, {}))

    def test_interval_and_until(self):
        p = run("FREQ=DAILY;INTERVAL=2", "FREQ=DAILY;UNTIL=20270101T000000Z")
        self.assertEqual(p.returncode, 1, p.stderr)
        self.assertEqual(json.loads(p.stdout), {
            "INTERVAL": {"before": "2", "after": "1"},
            "UNTIL": {"before": None, "after": "20270101T000000Z"},
        })

    def test_keeps_nondefault_week_start(self):
        p = run("FREQ=WEEKLY;WKST=SU", "FREQ=WEEKLY")
        self.assertEqual((p.returncode, json.loads(p.stdout)),
                         (1, {"WKST": {"before": "SU", "after": "MO"}}))

    def test_rejects_unhandled_or_conflicting_input(self):
        for value in ("FREQ=DAILY;COUNT=1;COUNT=2", "BYDAY=MO", "FREQ=DAILY;COUNT=0",
                      "FREQ=DAILY;X-FOO=1", "FREQ=DAILY\nDTSTART:20261219",
                      "FREQ=DAILY;COUNT=5;UNTIL=20270101"):
            with self.subTest(value=value):
                p = run("FREQ=DAILY", value)
                self.assertEqual((p.returncode, p.stdout), (2, ""))
