import contextlib
import io
import os
import time
import unittest
from unittest.mock import patch

import weekly


@unittest.skipUnless(hasattr(time, "tzset"), "requires time.tzset")
class WeeklyReportTests(unittest.TestCase):
    def setUp(self):
        env = patch.dict(os.environ, TZ="EST5EDT,M3.2.0,M11.1.0")
        env.start()
        time.tzset()
        self.addCleanup(time.tzset)
        self.addCleanup(env.stop)

    def report(self, *intervals):
        output = io.StringIO()
        data = [dict(start=start, end=end) for start, end in intervals]
        with patch.object(weekly, "read_json", return_value=data):
            with contextlib.redirect_stdout(output):
                weekly.main()
        return output.getvalue().splitlines()

    def test_summer_midnight_and_winter_midnight(self):
        for start, end, friday, next_friday in [
            ("20240706T033000Z", "20240706T043000Z", "2024-07-05", "2024-07-12"),
            ("20240106T043000Z", "20240106T053000Z", "2024-01-05", "2024-01-12"),
        ]:
            with self.subTest(start=start):
                self.assertEqual(self.report((start, end)), [
                    f"Week ending {friday}: 0.5 hours",
                    f"Week ending {next_friday}: 0.5 hours",
                ])

    def test_elapsed_time_across_clock_changes(self):
        self.assertEqual(self.report(("20240309T050000Z", "20240323T040000Z")), [
            "Week ending 2024-03-15: 167.0 hours",
            "Week ending 2024-03-22: 168.0 hours",
        ])
        self.assertEqual(self.report(("20241102T040000Z", "20241116T050000Z")), [
            "Week ending 2024-11-08: 169.0 hours",
            "Week ending 2024-11-15: 168.0 hours",
        ])

    def test_gap_over_clock_change(self):
        self.assertEqual(self.report(
            ("20240308T120000Z", "20240308T130000Z"),
            ("20240316T041500Z", "20240316T044500Z"),
        ), [
            "Week ending 2024-03-08: 1.0 hours",
            "Week ending 2024-03-15: 0.0 hours",
            "Week ending 2024-03-22: 0.5 hours",
        ])
