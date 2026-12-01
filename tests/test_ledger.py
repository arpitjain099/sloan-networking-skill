import io
import json
import os
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stdout

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "sloan-networking", "scripts"))
import ledger  # noqa: E402


class LedgerTest(unittest.TestCase):
    def setUp(self):
        self.home = tempfile.mkdtemp(prefix="sloan-ledger-test-")
        self._env = dict(os.environ)
        os.environ["SLOAN_NETWORKING_HOME"] = self.home
        os.environ["SLOAN_NETWORKING_NOW"] = "2026-12-01T10:00:00"
        os.environ.pop("SLOAN_DAILY_LIMIT", None)

    def tearDown(self):
        os.environ.clear()
        os.environ.update(self._env)
        shutil.rmtree(self.home, ignore_errors=True)

    def run_cli(self, *argv):
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = ledger.main(list(argv))
        out = buf.getvalue()
        try:
            return code, json.loads(out)
        except ValueError:
            return code, out

    def claim(self, i, **kw):
        args = ["claim", "--name", "Person %d" % i, "--url", "https://www.linkedin.com/in/person-%d/" % i]
        if "linkedin_today" in kw:
            args += ["--linkedin-today", str(kw["linkedin_today"])]
        return self.run_cli(*args)

    def test_fresh_status(self):
        code, out = self.run_cli("status")
        self.assertEqual(code, 0)
        self.assertEqual(out["daily_limit"], 25)
        self.assertEqual(out["remaining_today"], 25)
        self.assertEqual(out["can_send"], 25)

    def test_hard_cap_of_25(self):
        for i in range(25):
            code, out = self.claim(i)
            self.assertEqual(code, 0, out)
        self.assertEqual(out["remaining_today"], 0)
        code, out = self.claim(25)
        self.assertEqual(code, ledger.EXIT_LIMIT)
        self.assertFalse(out["ok"])
        code, out = self.run_cli("status")
        self.assertEqual(out["ledger_today"], 25)

    def test_linkedin_count_is_respected(self):
        code, out = self.run_cli("status", "--linkedin-today", "20")
        self.assertEqual(out["remaining_today"], 5)
        for i in range(5):
            code, _ = self.claim(i, linkedin_today=20)
            self.assertEqual(code, 0)
        # LinkedIn already showed 20 sent today, the ledger now holds 5 of its own.
        # The higher number wins, so 5 more are allowed only until the ledger itself hits 25.
        code, out = self.claim(99, linkedin_today=25)
        self.assertEqual(code, ledger.EXIT_LIMIT)

    def test_linkedin_count_above_limit_blocks(self):
        code, out = self.claim(1, linkedin_today=31)
        self.assertEqual(code, ledger.EXIT_LIMIT)

    def test_duplicate_is_refused(self):
        self.assertEqual(self.claim(1)[0], 0)
        code, out = self.run_cli("claim", "--name", "Same", "--url", "linkedin.com/in/PERSON-1?trk=abc")
        self.assertEqual(code, ledger.EXIT_DUPLICATE)
        self.assertIn("Already invited", out["error"])

    def test_new_day_resets(self):
        for i in range(25):
            self.claim(i)
        os.environ["SLOAN_NETWORKING_NOW"] = "2026-12-02T08:00:00"
        code, out = self.run_cli("status")
        self.assertEqual(out["remaining_today"], 25)
        self.assertEqual(out["last_7_days"], 25)
        self.assertEqual(self.claim(100)[0], 0)

    def test_weekly_ceiling(self):
        n = 0
        for day in range(1, 5):
            os.environ["SLOAN_NETWORKING_NOW"] = "2026-12-0%dT09:00:00" % day
            for _ in range(25):
                self.assertEqual(self.claim(n)[0], 0)
                n += 1
        os.environ["SLOAN_NETWORKING_NOW"] = "2026-12-05T09:00:00"
        code, out = self.run_cli("status")
        self.assertEqual(out["remaining_today"], 25)
        self.assertEqual(out["remaining_week"], 0)
        self.assertEqual(out["can_send"], 0)
        self.assertEqual(self.claim(n)[0], ledger.EXIT_LIMIT)
        # Eight days after the first batch, it has rolled out of the window.
        os.environ["SLOAN_NETWORKING_NOW"] = "2026-12-08T09:30:00"
        self.assertEqual(self.claim(n)[0], 0)

    def test_unclaim_returns_slot(self):
        for i in range(25):
            self.claim(i)
        code, out = self.run_cli("unclaim", "--url", "https://www.linkedin.com/in/person-24")
        self.assertEqual(code, 0)
        self.assertEqual(out["remaining_today"], 1)
        self.assertEqual(self.claim(24)[0], 0)

    def test_env_can_lower_but_not_raise(self):
        os.environ["SLOAN_DAILY_LIMIT"] = "100"
        self.assertEqual(self.run_cli("status")[1]["daily_limit"], 25)
        os.environ["SLOAN_DAILY_LIMIT"] = "10"
        self.assertEqual(self.run_cli("status")[1]["daily_limit"], 10)
        os.environ["SLOAN_DAILY_LIMIT"] = "-3"
        self.assertEqual(self.run_cli("status")[1]["daily_limit"], 0)

    def test_corrupt_ledger_fails_closed(self):
        with open(os.path.join(self.home, "linkedin-ledger.json"), "w") as fh:
            fh.write("{not json")
        code, out = self.claim(1)
        self.assertEqual(code, ledger.EXIT_CORRUPT)
        with open(os.path.join(self.home, "linkedin-ledger.json")) as fh:
            self.assertEqual(fh.read(), "{not json")

    def test_missing_url_is_usage_error(self):
        code, _ = self.run_cli("claim", "--name", "X", "--url", "  ")
        self.assertEqual(code, ledger.EXIT_USAGE)
        code, _ = self.run_cli("claim", "--name", "X")
        self.assertEqual(code, ledger.EXIT_USAGE)

    def test_log(self):
        self.claim(1)
        code, out = self.run_cli("log", "--days", "7")
        self.assertEqual(code, 0)
        self.assertEqual(out["count"], 1)
        self.assertEqual(out["entries"][0]["name"], "Person 1")


if __name__ == "__main__":
    unittest.main()
