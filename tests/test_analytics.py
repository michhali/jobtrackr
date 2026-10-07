import unittest

import analytics
import main


class TestNormalize(unittest.TestCase):
    def test_recognised_values(self):
        self.assertEqual(analytics.normalize_status(" interview "), "Interview")
        self.assertEqual(analytics.normalize_status("OFFER"), "Offer")

    def test_unrecognised_values(self):
        for bad in (None, "", "ghosted", "Interviewing"):
            self.assertIsNone(analytics.normalize_status(bad))


class TestSummary(unittest.TestCase):
    def test_counts_and_rates(self):
        s = analytics.build_summary([("applied", 4), ("interview", 3), ("offer", 1), ("rejected", 2)])
        self.assertEqual(s["total"], 10)
        self.assertEqual(s["response_rate"], 60.0)    # (3+1+2)/10
        self.assertEqual(s["interview_rate"], 40.0)   # (3+1)/10
        self.assertEqual(s["offer_rate"], 10.0)
        self.assertEqual(s["rejection_rate"], 20.0)

    def test_unrecognised_statuses_excluded_from_rates(self):
        s = analytics.build_summary([("applied", 2), ("interview", 2), ("ghosted", 6), ("", 2)])
        self.assertEqual(s["total"], 12)
        self.assertEqual(s["other"], 8)
        self.assertEqual(s["recognized"], 4)
        self.assertEqual(s["response_rate"], 50.0)    # 2/4, not 2/12

    def test_no_data_does_not_divide_by_zero(self):
        s = analytics.build_summary([])
        self.assertEqual((s["total"], s["response_rate"], s["interview_rate"]), (0, 0.0, 0.0))

    def test_only_unrecognised(self):
        s = analytics.build_summary([("???", 3)])
        self.assertEqual((s["total"], s["response_rate"]), (3, 0.0))

    def test_mixed_case_rows_merge(self):
        s = analytics.build_summary([("Offer", 1), ("offer", 1)])
        self.assertEqual(s["offer"], 2)

    def test_format_mentions_estimate(self):
        text = analytics.format_summary(analytics.build_summary([("applied", 1)]))
        self.assertIn("estimate", text)


class TestPercent(unittest.TestCase):
    def test_rounding(self):
        self.assertEqual(analytics.percent(1, 3), 33.3)
        self.assertEqual(analytics.percent(1, 0), 0.0)


class TestDateValidation(unittest.TestCase):
    def test_valid_and_invalid(self):
        self.assertEqual(main.parse_date(" 2026-03-10 "), "2026-03-10")
        for bad in ("2026-13-01", "2026-02-30", "03/10/2026", "", "abc"):
            self.assertIsNone(main.parse_date(bad))


if __name__ == "__main__":
    unittest.main()
