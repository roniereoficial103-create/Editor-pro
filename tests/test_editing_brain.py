import unittest

from editing_brain import build_editing_strategy, director_goal, strategy_snapshot


class EditingBrainTests(unittest.TestCase):
    def make_strategy(self, **overrides):
        values = {
            "sources": ["source.mp4"],
            "durations": [12.5],
            "speech": {"words": []},
            "visual": [{"source": 0}],
            "references": {"references": []},
        }
        values.update(overrides)
        return build_editing_strategy(**values)

    def test_static_is_the_default_and_motion_is_disabled(self):
        strategy = self.make_strategy()
        self.assertEqual(strategy["style"], "static")
        self.assertFalse(strategy["motion_policy"]["enabled"])
        self.assertEqual(strategy["style_profile"]["animation"], "none")
        self.assertIn("Motion is disabled", director_goal(strategy))

    def test_motion_requires_an_explicit_job_flag(self):
        strategy = self.make_strategy(motion_requested=True)
        self.assertTrue(strategy["motion_policy"]["enabled"])
        self.assertIn("explicitly enabled", director_goal(strategy))

    def test_source_durations_are_recorded(self):
        strategy = self.make_strategy(
            sources=["a.mp4", "b.mp4"], durations=[10, 20])
        self.assertEqual(strategy["source_inventory"], [
            {"index": 0, "duration": 10.0},
            {"index": 1, "duration": 20.0},
        ])

    def test_rejects_missing_sources_and_mismatched_durations(self):
        with self.assertRaises(ValueError):
            self.make_strategy(sources=[], durations=[])
        with self.assertRaises(ValueError):
            self.make_strategy(durations=[1, 2])

    def test_rejects_unknown_style(self):
        with self.assertRaises(ValueError):
            self.make_strategy(style="unknown")

    def test_snapshot_is_a_defensive_copy(self):
        strategy = self.make_strategy()
        snapshot = strategy_snapshot(strategy)
        snapshot["motion_policy"]["enabled"] = True
        self.assertFalse(strategy["motion_policy"]["enabled"])


if __name__ == "__main__":
    unittest.main()
