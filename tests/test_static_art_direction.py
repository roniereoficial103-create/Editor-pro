import unittest

from static_art_direction import build_art_direction, get_style_profile


class StaticArtDirectionTests(unittest.TestCase):
    def test_static_profile_disables_animation(self):
        profile = get_style_profile()
        self.assertFalse(profile["motion_enabled"])
        self.assertEqual(profile["animation"], "none")
        self.assertEqual(profile["palette"]["accent"], "#E32636")

    def test_profile_is_returned_as_copy(self):
        first = get_style_profile()
        first["palette"]["accent"] = "#000000"
        self.assertEqual(get_style_profile()["palette"]["accent"], "#E32636")

    def test_builds_one_static_brief_per_cut(self):
        result = build_art_direction({
            "cuts": [
                {"source": 0, "start": 1.0, "end": 3.0},
                {"source": 1, "start": 0.5, "end": 2.5},
            ]
        })
        self.assertEqual(len(result["scenes"]), 2)
        self.assertTrue(all(scene["static_only"] for scene in result["scenes"]))
        self.assertFalse(result["style"]["motion_enabled"])
        self.assertFalse(result["rendered"])

    def test_rejects_empty_cuts(self):
        with self.assertRaises(ValueError):
            build_art_direction({"cuts": []})


if __name__ == "__main__":
    unittest.main()
