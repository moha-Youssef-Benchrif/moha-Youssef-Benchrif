"""Définitions statistiques du profil. Chaque test fixe une règle affichée."""

import sys
import unittest
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import metrics  # noqa: E402


def days(**counts):
    """days(d2026_12_24=3) -> {"2026-12-24": 3}"""
    return {k[1:].replace("_", "-"): v for k, v in counts.items()}


class Window(unittest.TestCase):
    def test_window_is_twelve_calendar_months_including_current(self):
        self.assertEqual(metrics.window_start(date(2026, 12, 24)), date(2026, 1, 1))
        self.assertEqual(metrics.window_start(date(2027, 1, 5)), date(2026, 2, 1))

    def test_leap_day_window_has_366_days(self):
        end = date(2024, 2, 29)
        series = metrics.series({}, metrics.window_start(end), end)
        self.assertEqual(series[0][0], date(2023, 3, 1))
        self.assertEqual(len(series), 366)

    def test_series_fills_missing_days_and_ignores_days_outside(self):
        data = days(d2026_01_02=4, d2025_12_31=9, d2026_01_05=9)
        series = metrics.series(data, date(2026, 1, 1), date(2026, 1, 3))
        self.assertEqual([c for _, c in series], [0, 4, 0])


def run(*counts, end=date(2026, 12, 24)):
    start = end - timedelta(days=len(counts) - 1)
    return [(start + timedelta(days=i), c) for i, c in enumerate(counts)]


class Streaks(unittest.TestCase):
    def test_today_without_contribution_does_not_break_the_streak(self):
        s = metrics.streaks(run(1, 2, 3, 0))
        self.assertEqual(s["current"], (3, date(2026, 12, 21), date(2026, 12, 23)))

    def test_two_empty_days_end_the_streak_but_keep_last_active_day(self):
        s = metrics.streaks(run(1, 1, 0, 0))
        self.assertEqual(s["current"], (0, None, None))
        self.assertEqual(s["last_active"], date(2026, 12, 22))

    def test_longest_streak_keeps_the_first_of_equal_runs(self):
        s = metrics.streaks(run(1, 1, 0, 1, 1, 0, 1))
        self.assertEqual(s["longest"], (2, date(2026, 12, 18), date(2026, 12, 19)))

    def test_no_contribution_at_all(self):
        s = metrics.streaks(run(0, 0))
        self.assertEqual(s["longest"], (0, None, None))
        self.assertIsNone(s["last_active"])


class Trend(unittest.TestCase):
    def test_compares_last_30_days_with_the_30_before(self):
        t = metrics.trend(run(*([1] * 30 + [2] * 30)))
        self.assertEqual((t["recent"], t["previous"], t["delta"], t["pct"]), (60, 30, 30, 100.0))

    def test_no_percentage_when_previous_period_is_empty(self):
        t = metrics.trend(run(*([0] * 30 + [2] * 30)))
        self.assertEqual(t["delta"], 60)
        self.assertIsNone(t["pct"])


class Aggregates(unittest.TestCase):
    def test_twelve_monthly_buckets_add_up_to_the_window_total(self):
        end = date(2026, 12, 24)
        data = days(d2026_01_10=2, d2026_07_01=5, d2026_12_24=1)
        series = metrics.series(data, metrics.window_start(end), end)
        months = metrics.monthly(series)
        self.assertEqual(len(months), 12)
        self.assertEqual(sum(m[2] for m in months), 8)
        self.assertEqual(months[6], (2026, 7, 5))

    def test_activity_rate_and_average_per_active_day(self):
        a = metrics.activity(run(0, 4, 0, 2))
        self.assertEqual((a["active"], a["span"], a["rate"], a["average"]), (2, 4, 0.5, 3.0))

    def test_activity_without_data_does_not_divide_by_zero(self):
        self.assertEqual(metrics.activity([])["rate"], 0.0)
        self.assertEqual(metrics.activity(run(0))["average"], 0.0)

    def test_best_day_and_month_prefer_the_most_recent_on_ties(self):
        self.assertEqual(metrics.best_day(run(5, 1, 5))[0], date(2026, 12, 24))
        self.assertEqual(metrics.best_month([(2026, 1, 3), (2026, 2, 3)]), (2026, 2, 3))

    def test_no_best_day_or_month_without_contributions(self):
        self.assertIsNone(metrics.best_day(run(0, 0)))
        self.assertIsNone(metrics.best_month([(2026, 1, 0)]))


class Levels(unittest.TestCase):
    def test_levels_follow_quartiles_of_active_days(self):
        thresholds = metrics.level_thresholds(run(0, 1, 2, 3, 4, 5, 6, 7, 8))
        self.assertEqual([metrics.level(c, thresholds) for c in (0, 1, 3, 5, 8)], [0, 1, 2, 3, 4])

    def test_one_outlier_does_not_flatten_the_other_days(self):
        thresholds = metrics.level_thresholds(run(1, 2, 3, 4, 30))
        self.assertGreater(metrics.level(4, thresholds), metrics.level(1, thresholds))


class Languages(unittest.TestCase):
    def test_counts_hand_written_source(self):
        self.assertEqual(metrics.classify("src/model.py"), "Python")
        self.assertEqual(metrics.classify("app/js/main.js"), "JavaScript")
        self.assertEqual(metrics.classify("Dockerfile"), "Dockerfile")

    def test_excludes_dependencies_builds_and_generated_exports(self):
        for path in ("node_modules/a/index.js", "vendor/x.py", "dist/site.html",
                     "06_Visualisations/HTML/mc_cdf.html", "assets/plotly.min.js", "docs/index.html",
                     "03_Visualisations/HTML/plotly.min.js"):
            self.assertIsNone(metrics.classify(path), path)

    def test_ignores_documents_and_data(self):
        for path in ("README.md", "data/prices.csv", "report.docx", "a.svg", "x.json"):
            self.assertIsNone(metrics.classify(path), path)

    def test_shares_are_sorted_and_group_the_tail(self):
        shares = metrics.shares({"Python": 60, "HTML": 25, "CSS": 10, "R": 3, "Shell": 2}, top=3)
        self.assertEqual([s[0] for s in shares], ["Python", "HTML", "CSS", "Other"])
        self.assertEqual(shares[0][2], 60.0)
        self.assertAlmostEqual(sum(s[2] for s in shares), 100.0)

    def test_shares_under_one_percent_join_other(self):
        shares = metrics.shares({"Python": 900, "HTML": 99, "R": 1})
        self.assertEqual([s[0] for s in shares], ["Python", "HTML", "Other"])

    def test_shares_of_nothing_is_empty(self):
        self.assertEqual(metrics.shares({}), [])


class Summary(unittest.TestCase):
    SNAPSHOT = {
        "as_of": "2026-12-24",
        "days": days(d2025_10_01=1, d2026_07_01=10, d2026_12_23=5, d2026_12_24=1),
        "window_totals": {"commits": 12, "pull_requests": 1, "issues": 0, "reviews": 0,
                          "repositories": 2, "total": 16},
    }

    def test_total_reconciles_with_its_parts(self):
        m = metrics.summarize(self.SNAPSHOT)
        self.assertEqual(m["total"], 16)
        self.assertEqual(m["breakdown"]["other"], 1)  # 16 - 12 - 1 - 2
        self.assertEqual(sum(m["breakdown"].values()), m["total"])

    def test_all_time_total_includes_days_before_the_window(self):
        m = metrics.summarize(self.SNAPSHOT)
        self.assertEqual(m["all_time"], 17)
        self.assertEqual(m["first_day"], date(2025, 10, 1))

    def test_empty_profile_is_summarised_without_errors(self):
        m = metrics.summarize({"as_of": "2026-12-24", "days": {}, "window_totals": {}})
        self.assertEqual((m["total"], m["all_time"], m["streaks"]["current"][0]), (0, 0, 0))
        self.assertIsNone(m["first_day"])


if __name__ == "__main__":
    unittest.main()
