import unittest

from scripts.bot.stats import collect_stats, render_stats_comment


class StatsTests(unittest.TestCase):
    def test_counts_and_medians_without_personal_scores(self):
        issues = [
            {
                "labels": ["type:student-request", "status:accepted"],
                "created_at": "2027-01-01T00:00:00Z",
                "claimed_at": "2027-01-01T02:00:00Z",
                "submitted_at": "2027-01-01T06:00:00Z",
                "accepted_at": "2027-01-01T08:00:00Z",
            },
            {
                "labels": ["type:student-request", "status:claimed"],
                "created_at": "2027-01-01T00:00:00Z",
                "claimed_at": "2027-01-01T04:00:00Z",
            },
        ]
        stats = collect_stats(issues)
        self.assertEqual(stats["opened"], 2)
        self.assertEqual(stats["claimed"], 1)
        self.assertEqual(stats["accepted"], 1)
        self.assertEqual(stats["median_hours_to_claim"], 3.0)
        text = render_stats_comment(stats, "2027-01-02T00:00:00Z")
        self.assertIn("不含个人分数或排名", text)
        self.assertNotIn("leaderboard", text.lower())
        self.assertNotIn("score:", text.lower())


if __name__ == "__main__":
    unittest.main()
